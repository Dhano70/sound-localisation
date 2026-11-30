import sys
import numpy as np

from config import NODES

timestamp = sys.argv[1]

recordings = {}
for name in NODES:
    recording = np.load(f"recordings/{timestamp}_{name}.npy")
    recordings[name] = recording - recording.mean()  # remove DC offset

for name, recording in recordings.items():
    print(name, len(recording))