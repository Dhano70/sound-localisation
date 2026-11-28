import numpy as np
from config import SAMPLE_RATE, CHIRP_FREQUENCY_START, CHIRP_FREQUENCY_END, CHIRP_DURATION_S, CHIRP_SAMPLES

def make_reference_chirp() -> np.ndarray:
    reference_times = np.arange(CHIRP_SAMPLES) / SAMPLE_RATE
    frequency_slope = (CHIRP_FREQUENCY_END - CHIRP_FREQUENCY_START) / CHIRP_DURATION_S  # Hz per second
    waves_passed = CHIRP_FREQUENCY_START * reference_times + frequency_slope / 2 * reference_times ** 2
    reference = np.sin(2 * np.pi * waves_passed)
    return reference


def find_chirp_start(recording: np.ndarray) -> int:
    recording = recording - recording.mean()  # remove DC offset
    reference = make_reference_chirp()
    match_scores = np.correlate(recording, reference, mode="valid")
    reference_norm = np.linalg.norm(reference)
    window_norms = np.array([
        np.linalg.norm(recording[k : k + CHIRP_SAMPLES])
        for k in range(len(match_scores))
    ])
    ncc_scores = match_scores / (window_norms * reference_norm + 1e-12)  # add small value to avoid division by zero

    chirp_start_sample = np.argmax(np.abs(ncc_scores))
    return int(chirp_start_sample)