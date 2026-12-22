import numpy as np
from scipy.signal import butter, sosfiltfilt, hilbert
from config import (
    SAMPLE_RATE,
    CHIRP_FREQUENCY_START, CHIRP_FREQUENCY_END,
    CHIRP_SAMPLES, CHIRP_DURATION_S, CHIRP_FADE_SAMPLES,
    CHIRP_SEARCH_MARGIN_S
)


def fade_volume() -> np.ndarray:
    """Return a factor (0 to 1) per sample that fades the chirp in and out."""
    sample_numbers = np.arange(CHIRP_SAMPLES)
    samples_from_edge = np.minimum(sample_numbers, CHIRP_SAMPLES - 1 - sample_numbers)
    return np.minimum(samples_from_edge / CHIRP_FADE_SAMPLES, 1.0)


def make_reference_chirp() -> np.ndarray:
    """Return a clean copy of the chirp the speaker plays."""
    reference_times = np.arange(CHIRP_SAMPLES) / SAMPLE_RATE
    frequency_slope = (CHIRP_FREQUENCY_END - CHIRP_FREQUENCY_START) / CHIRP_DURATION_S  # Hz per second
    waves_passed = CHIRP_FREQUENCY_START * reference_times + frequency_slope / 2 * reference_times ** 2
    reference = np.sin(2 * np.pi * waves_passed) * fade_volume()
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


def keep_chirp_band(recording: np.ndarray) -> np.ndarray:
    """Return the recording with only the chirp's frequencies left."""
    filter_settings = butter(4, [CHIRP_FREQUENCY_START - 1000, CHIRP_FREQUENCY_END + 1000],
                             btype="bandpass", fs=SAMPLE_RATE, output="sos")
    return sosfiltfilt(filter_settings, recording)


def find_chirp_start(recording: np.ndarray) -> int:
    """Return the sample where the chirp starts in the recording."""
    recording = keep_chirp_band(recording)
    ncc_scores = compute_ncc_scores(recording, make_reference_chirp())
    envelope = np.abs(hilbert(ncc_scores))

    # only look near the moment the chirp is played
    middle = len(recording) // 2
    margin = int(CHIRP_SEARCH_MARGIN_S * SAMPLE_RATE)
    search_start = middle - margin
    search_end = middle + margin

     # echoes arrive later than the direct chirp, so take first strong peak instead of the highest
    search_envelope = envelope[search_start:search_end]
    strong_enough = search_envelope > 0.5 * search_envelope.max()
    first_strong = np.argmax(strong_enough)
    peak_top = first_strong + np.argmax(search_envelope[first_strong : first_strong + 48]) # 48 samples = 1 ms

    chirp_start_sample = search_start + peak_top
    return int(chirp_start_sample)
