import sys
import numpy as np

from config import NODES
from chirp import find_chirp_start

timestamp = sys.argv[1]

recordings = {}
for name in NODES:
    recording = np.load(f"recordings/{timestamp}_{name}.npy")
    recordings[name] = recording - recording.mean()  # remove DC offset

chirp_starts = {}
for name, recording in recordings.items():
    start_sample = find_chirp_start(recording)
    chirp_starts[name] = start_sample
    print(f"name: {name} has start sample: {chirp_starts[name]}")


