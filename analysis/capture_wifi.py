import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from config import NODES, RECORDINGS_FOLDER


def start_recording(name: str) -> str:
    """Ask one node to record, and wait until it's done."""
    url = f"http://{NODES[name]['ip']}/record"
    response = requests.get(url, timeout=10)
    return response.text


def fetch_recording(name: str) -> np.ndarray:
    """Download one node's last recording and turn the bytes into samples."""
    url = f"http://{NODES[name]['ip']}/samples"
    response = requests.get(url, timeout=30)
    return np.frombuffer(response.content, dtype="<i4") >> 8 # Remove the 8 empty bits


# Start recording on all nodes at the same time
for seconds_left in range(3, 0, -1):
    print(f"Recording in {seconds_left}...")
    time.sleep(1)
print("Recording...")
with ThreadPoolExecutor() as pool:
    answers = list(pool.map(start_recording, NODES))
print("Recording done")

# Check that every node recorded
for name, answer in zip(NODES, answers):
    if answer != "RECORDED":
        print(f"{name} did not record: {answer}")
        sys.exit(1)

# Fetch and save each recording
timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
os.makedirs(RECORDINGS_FOLDER, exist_ok=True)
for name in NODES:
    recording = fetch_recording(name)
    filename = f"{RECORDINGS_FOLDER}/{timestamp}_{name}.npy"
    np.save(filename, recording)
    print(f"saved {filename} ({len(recording)} samples)")