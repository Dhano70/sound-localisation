import sys
import numpy as np
import math

from config import NODES, SAMPLE_RATE, SPEED_OF_SOUND, SPEAKER_POSITION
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

travel_samples = {}
for name, info in NODES.items():
    distance = math.dist(SPEAKER_POSITION, info["position"])
    travel_samples[name] = distance / SPEED_OF_SOUND * SAMPLE_RATE
    print(f"{name}: {distance} m from speaker, chirp travel {travel_samples[name]} samples") #remove print later

emission_samples = {}
for name in NODES:
    emission_samples[name] = round(chirp_starts[name] - travel_samples[name])
    print(f"{name}: chirp left the speaker at sample {emission_samples[name]}") #remove print later

samples_before = min(emission_samples.values())
samples_after = min(len(recordings[name]) - emission_samples[name] for name in NODES)
aligned_recordings = {}
for name, recording in recordings.items():
    emission = emission_samples[name]
    aligned_recordings[name] = recording[emission - samples_before : emission + samples_after]
for name, piece in aligned_recordings.items(): #remove print later
    print(f"{name}: aligned length {len(piece)}")

