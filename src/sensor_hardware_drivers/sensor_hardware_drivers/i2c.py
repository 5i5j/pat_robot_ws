import smbus2
import time

class I2C:
    def __init__(self, bus_id=7):
        """
        Low-level I2C helper using smbus2.
        (使用 smbus2 的底层 I2C 辅助类)
        """
        self.bus = smbus2.SMBus(bus_id)

    def write_block(self, address, data):
        """
        Write a block of data to the I2C device.
        (向 I2C 设备写入数据块)
        """
        msg = smbus2.i2c_msg.write(address, data)
        self.bus.i2c_rdwr(msg)

    def read_block(self, address, length):
        """
        Read a block of data from the I2C device.
        (从 I2C 设备读取数据块)
        """
        msg = smbus2.i2c_msg.read(address, length)
        self.bus.i2c_rdwr(msg)
        return list(msg)

    def close(self):
        self.bus.close()