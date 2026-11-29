import numpy as np
from config import SAMPLE_RATE, CHIRP_FREQUENCY_START, CHIRP_FREQUENCY_END, CHIRP_DURATION_S, CHIRP_SAMPLES


def make_reference_chirp() -> np.ndarray:
    """Return a clean copy of the chirp the speaker plays"""
    reference_times = np.arange(CHIRP_SAMPLES) / SAMPLE_RATE
    frequency_slope = (CHIRP_FREQUENCY_END - CHIRP_FREQUENCY_START) / CHIRP_DURATION_S  # Hz per second
    waves_passed = CHIRP_FREQUENCY_START * reference_times + frequency_slope / 2 * reference_times ** 2
    reference = np.sin(2 * np.pi * waves_passed)
    return reference


def compute_ncc_scores(recording: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """Return for every start position how well the recording matches the reference's shape."""
    match_scores = np.correlate(recording, reference, mode="valid")
    reference_norm = np.linalg.norm(reference)
    window_norms = np.array([
        np.linalg.norm(recording[k : k + CHIRP_SAMPLES])
        for k in range(len(match_scores))
    ])
    ncc_scores = match_scores / (window_norms * reference_norm + 1e-12)  # add small value to avoid division by zero
    return ncc_scores


def find_chirp_start(recording: np.ndarray) -> int:
    """Return the sample where the chirp starts in the recording."""
    recording = recording - recording.mean()  # remove DC offset
    ncc_scores = compute_ncc_scores(recording, make_reference_chirp())
    chirp_start_sample = np.argmax(np.abs(ncc_scores))
    return int(chirp_start_sample)
