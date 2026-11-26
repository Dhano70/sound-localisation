import serial
import time
import sys
import numpy as np
import os

NODES = {
    "base" : "/dev/cu.usbmodem5CE51435351",
    "node1" : "/dev/cu.usbmodem5CE51450281"
}
BAUD_RATE = 921600

def fetch_recording(ser):
    ser.write(b"s")

    #read garbage data until we get the start signal
    while True:
        line = ser.readline().rstrip()
        if line == b"START" or line == b"":
            break

    if line == b"":
        print("no START received")
        sys.exit(1)

    samples = []
    
    while True:
        line = ser.readline().rstrip()
        if line == b"END" or line == b"":
            break
        if len(samples) == 0:
            print("receiving...")
        samples.append(int(line))

    return np.array(samples, dtype=np.int32)

connections = {}
for name, port in NODES.items():
    connections[name] = serial.Serial(port, BAUD_RATE, timeout=5, exclusive=True)

try:
    time.sleep(2) 

    for ser in connections.values():
        ser.reset_input_buffer()

    for ser in connections.values():
        ser.write(b"r")
    print("Recording started on all nodes")

    for name, ser in connections.items():
        while True:
            line = ser.readline().rstrip()
            if line == b"RECORDED":
                break
            if line == b"":
                print(f"no RECORDED from {name}")
                sys.exit(1)

    timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
    os.makedirs("recordings", exist_ok=True)
    for name, ser in connections.items():
        recording = fetch_recording(ser)
        filename = f"recordings/{timestamp}_{name}.npy"
        np.save(filename, recording)
        print(f"saved {filename} ({len(recording)} samples)")
finally:
    for ser in connections.values():
        ser.close()
