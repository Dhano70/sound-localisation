import math
import numpy as np
from scipy.signal import butter, sosfiltfilt

from config import (
    NODES, BASE_NODE, SPEAKER_POSITION, RECORDINGS_FOLDER,
    SAMPLE_RATE, SPEED_OF_SOUND, SOUND_FREQUENCY_LOW
)
from chirp import find_chirp_start
from gcc import gcc_phat


def remove_slow_drift(recording: np.ndarray) -> np.ndarray:
    """Return the recording without the slow waves below 100 Hz."""
    high_pass = butter(4, SOUND_FREQUENCY_LOW, btype="highpass", fs=SAMPLE_RATE, output="sos")
    return sosfiltfilt(high_pass, recording)


def measure_delays(timestamp: str) -> dict:
    """Return how many samples later each node heard the sound than the base, for one recording."""
    recordings = {}
    for name in NODES:
        recording = np.load(f"{RECORDINGS_FOLDER}/{timestamp}_{name}.npy")
        recordings[name] = remove_slow_drift(recording)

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

    sound_delays = {}
    for name in NODES:
        if name == BASE_NODE:
            continue
        base_to_node = math.dist(NODES[BASE_NODE]["position"], NODES[name]["position"])
        max_delay = math.ceil(base_to_node / SPEED_OF_SOUND * SAMPLE_RATE) + 5  # +5 for measuring errors
        delay_samples = gcc_phat(aligned_recordings[BASE_NODE], aligned_recordings[name], max_delay)
        sound_delays[name] = delay_samples

        delay_ms = delay_samples / SAMPLE_RATE * 1000
        delay_m = delay_samples / SAMPLE_RATE * SPEED_OF_SOUND
        print(f"{name}: heard the clap {delay_samples} samples ({delay_ms:.2f} ms, {delay_m:.2f} m) after {BASE_NODE}") #remove print later
    return sound_delays

