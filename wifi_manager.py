import network
import time
from config import *
def start_wifi():
    sta = network.WLAN(network.STA_IF)
    ap = network.WLAN(network.AP_IF)
    
    sta.active(True)
    ap.active(True)
    sta.connect(WIFI_SSID, WIFI_PASSWORD)

    ap.config(
        essid=AP_SSID,
    password=AP_PASSWORD
    )
    start = time.time()
    while not sta.isconnected():
        if time.time() - start > 15:
            break
        time.sleep(1)
    print("STA:", sta.ifconfig())
    print("AP:", ap.ifconfig())
    return sta, ap