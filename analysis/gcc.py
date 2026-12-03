import numpy as np


def gcc_phat(first: np.ndarray, second: np.ndarray) -> int:
    n = len(first) + len(second)
    first_spectrum = np.fft.rfft(first, n)
    second_spectrum = np.fft.rfft(second, n)
    cross_spectrum = np.conj(first_spectrum) * second_spectrum
    clock_difference = cross_spectrum / (np.abs(cross_spectrum) + 1e-12)  # PHAT
    votes = np.fft.irfft(clock_difference, n)
    votes = np.fft.fftshift(votes)
    return int(np.argmax(votes)) - n // 2