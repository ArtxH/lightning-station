rom machine import I2C
import time
AS3935_ADDR = 0x03

class AS3935:
    def __init__(self, i2c):
        self.i2c = i2c

    def read(self, reg):
        return self.i2c.readfrom_mem(AS3935_ADDR, reg, 1)[0]

    def write(self, reg, value):
        self.i2c.writeto_mem(AS3935_ADDR, reg, bytes([value]))

    def configure(self):
        # Outdoor mode
        reg0 = self.read(0x00)
        reg0 &= 0xC1
        reg0 |= 0x1C
        self.write(0x00, reg0)
        # Noise floor
        self.write(0x01, 0x1F)
        # Spike rejection
        self.write(0x02, 0x20)
        # Disturber rejection
        self.write(0x03, 0x24)
        time.sleep_ms(10)

    def calibrate(self):
        self.write(0x3D, 0x96)

    def get_irq(self):
        return self.read(0x03) & 0x0F

    def get_distance(self):
        return self.read(0x07) & 0x3F

    def get_energy(self):
        msb = self.read(0x06)
        middle = self.read(0x05)
        lsb = self.read(0x04)
        return (msb << 16) | (middle << 8) | lsb