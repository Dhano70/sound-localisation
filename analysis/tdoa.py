import math
import numpy as np
from scipy.signal import butter, sosfiltfilt

from config import (
    NODES, BASE_NODE, SPEAKER_POSITION, RECORDINGS_FOLDER,
    SAMPLE_RATE, SPEED_OF_SOUND, SOUND_FREQUENCY_LOW, SOUND_FREQUENCY_HIGH,
    SOUND_START_FACTOR, PRECISE_START_THRESHOLD, CHIRP_DURATION_S
)
from chirp import find_chirp_start
from gcc import gcc_phat


def remove_slow_drift(recording: np.ndarray) -> np.ndarray:
    """Return the recording without the slow waves below 100 Hz."""
    high_pass = butter(4, SOUND_FREQUENCY_LOW, btype="highpass", fs=SAMPLE_RATE, output="sos")
    return sosfiltfilt(high_pass, recording)


def recording_loudness(recording: np.ndarray) -> np.ndarray:
    """Return how loud the recording is in the sound band, sample by sample."""
    band_pass = butter(4, [SOUND_FREQUENCY_LOW, SOUND_FREQUENCY_HIGH], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    return np.abs(sosfiltfilt(band_pass, recording))


def smoothed_recording_loudness(recording: np.ndarray) -> np.ndarray:
    """Return how loud the recording is in the sound band, smoothed over 1 ms."""
    loudness = recording_loudness(recording)
    smoothing_width = SAMPLE_RATE // 1000
    return np.convolve(loudness, np.ones(smoothing_width) / smoothing_width, mode="same")


def find_precise_start(recording: np.ndarray, rough_start: int) -> int:
    """Return the first sample near the rough start where the direct sound clearly begins."""
    loudness = recording_loudness(recording)
    search_width = int(0.002 * SAMPLE_RATE)
    search_start = rough_start - search_width
    loudness_in_search_area = loudness[search_start : rough_start + search_width]
    loud_samples = np.flatnonzero(loudness_in_search_area > PRECISE_START_THRESHOLD * np.max(loudness_in_search_area))
    return search_start + int(loud_samples[0])


def find_sound_starts(aligned_recordings: dict) -> dict:
    """Return per node the first sample where the sound that starts most suddenly rises above the noise."""
    envelopes = {name: smoothed_recording_loudness(recording) for name, recording in aligned_recordings.items()}
    combined_loudness = sum(envelopes.values())

    rise_width = int(0.01 * SAMPLE_RATE)
    loudness_rise = np.zeros_like(combined_loudness)
    for sample in range(rise_width, len(combined_loudness)):
        loudness_rise[sample] = combined_loudness[sample] - combined_loudness[sample - rise_width]

    skip_edge = int(0.1 * SAMPLE_RATE)  # a sound cut off by the start or end of the recording can't be used
    loudness_rise[:skip_edge] = 0
    loudness_rise[-skip_edge:] = 0
    fastest_rise = int(np.argmax(loudness_rise))

    search_start = fastest_rise - int(0.05 * SAMPLE_RATE)
    search_end = fastest_rise + int(0.01 * SAMPLE_RATE)
    starts = {}
    for name, envelope in envelopes.items():
        noise_level = np.median(envelope)
        peak = search_start + int(np.argmax(envelope[search_start:search_end]))
        quiet_samples = np.flatnonzero(envelope[search_start:peak] < SOUND_START_FACTOR * noise_level)
        if len(quiet_samples) > 0:
            starts[name] = search_start + int(quiet_samples[-1]) + 1
        else:
            starts[name] = search_start
    return starts


def measure_delays(timestamp: str, folder: str = RECORDINGS_FOLDER) -> dict:
    """Return how many samples later each node heard the sound than the base, for one recording."""
    recordings = {}
    for name in NODES:
        recording = np.load(f"{folder}/{timestamp}_{name}.npy")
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

    chirp_part_start = samples_before
    chirp_part_end = samples_before + int((CHIRP_DURATION_S + 0.1) * SAMPLE_RATE)
    recordings_without_chirp = {}
    for name, recording in aligned_recordings.items():
        recording_without_chirp = recording.copy()
        recording_without_chirp[chirp_part_start:chirp_part_end] = 0
        recordings_without_chirp[name] = recording_without_chirp

    sound_starts = find_sound_starts(aligned_recordings)
    for name in NODES:  #remove print later
        print(f"{name}: sound starts {sound_starts[name] - sound_starts[BASE_NODE]} samples after {BASE_NODE}")

    precise_starts = {}
    for name in NODES:
        precise_starts[name] = find_precise_start(aligned_recordings[name], sound_starts[name])

    sound_delays = {}
    for name in NODES:
        if name == BASE_NODE:
            continue
        base_to_node = math.dist(NODES[BASE_NODE]["position"], NODES[name]["position"])
        max_delay = math.ceil(base_to_node / SPEED_OF_SOUND * SAMPLE_RATE) + 5  # +5 for measuring errors
        rough_delay = precise_starts[name] - precise_starts[BASE_NODE]
        delay_samples = gcc_phat(recordings_without_chirp[BASE_NODE], recordings_without_chirp[name], max_delay, rough_delay)
        sound_delays[name] = delay_samples

        delay_ms = delay_samples / SAMPLE_RATE * 1000
        delay_m = delay_samples / SAMPLE_RATE * SPEED_OF_SOUND
        print(f"{name}: heard the clap {delay_samples} samples ({delay_ms:.2f} ms, {delay_m:.2f} m) after {BASE_NODE}") #remove print later
    return sound_delays

