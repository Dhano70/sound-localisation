import numpy as np


def gcc_phat(base_recording: np.ndarray, node_recording: np.ndarray) -> int:
    """Return how many samples later the sound arrives in node_recording than in base_recording."""
    n = len(base_recording) + len(node_recording)
    base_spectrum = np.fft.rfft(base_recording, n)
    node_spectrum = np.fft.rfft(node_recording, n)
    cross_spectrum = np.conj(base_spectrum) * node_spectrum
    clock_difference = cross_spectrum / (np.abs(cross_spectrum) + 1e-12)  # PHAT
    votes = np.fft.irfft(clock_difference, n)
    votes = np.fft.fftshift(votes)
    return int(np.argmax(votes)) - n // 2