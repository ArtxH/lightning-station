from machine import Pin, I2C, ADC, WDT
import machine
import uasyncio as asyncio
import time
import ujson
from as3935 import AS3935
from storage import save_event
from wifi_manager import start_wifi
from websocket_manager import broadcast
from webserver import start
from config import *

wdt = WDT(timeout=10000)


def read_battery():
    adc = ADC(Pin(BATTERY_ADC_PIN))
    adc.atten(ADC.ATTN_11DB)
    raw = adc.read()
    voltage = (raw / 4095.0) * 3.3 * 2
    return round(voltage, 2)


i2c = I2C(
    0,
    scl=Pin(I2C_SCL),
    sda=Pin(I2C_SDA),
    freq=100000
)

sensor = AS3935(i2c)
sensor.configure()
sensor.calibrate()

sta, ap = start_wifi()
irq_pin = Pin(IRQ_PIN, Pin.IN)


async def lightning_task():
    while True:
        wdt.feed()
        if irq_pin.value():
            irq = sensor.get_irq()
            event = {
                "timestamp": time.time(),
                "battery": read_battery(),
                "latitude": DEVICE_LAT,
                "longitude": DEVICE_LON
            }

            if irq == 0x08:
                event["type"] = "lightning"
                event["distance_km"] = sensor.get_distance()
                event["energy"] = sensor.get_energy()
            elif irq == 0x04:
                event["type"] = "disturber"
            elif irq == 0x01:
                event["type"] = "noise"

            save_event(event)
            await broadcast(ujson.dumps(event))
            print(event)

        await asyncio.sleep_ms(500)
        await asyncio.sleep_ms(50)


async def power_manager():
    while True:
        machine.lightsleep(LIGHT_SLEEP_MS)
        await asyncio.sleep(1)


loop = asyncio.get_event_loop()
loop.create_task(lightning_task())
loop.create_task(power_manager())
start()