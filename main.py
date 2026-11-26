from time import sleep

import numpy as np
import serial

def write(arduino, x):
    msg = x + "\n"
    arduino.write(bytes(msg, "utf-8"))
    print(x)

arduino = serial.Serial(port="COM5", baudrate=115200, timeout=30)
sleep(2)
