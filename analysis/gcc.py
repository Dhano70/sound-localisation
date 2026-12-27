import numpy as np
from config import SAMPLE_RATE, SOUND_FREQUENCY_LOW, SOUND_FREQUENCY_HIGH, SEARCH_AROUND_ROUGH_DELAY


def keep_sound_band(clock_difference: np.ndarray, fft_length: int) -> np.ndarray:
    """Give only the frequencies where everyday sounds live a vote."""
    frequencies = np.fft.rfftfreq(fft_length, 1 / SAMPLE_RATE)  # frequency for each spectrum value
    outside_sound_band = (frequencies < SOUND_FREQUENCY_LOW) | (frequencies > SOUND_FREQUENCY_HIGH)
    clock_difference[outside_sound_band] = 0
    return clock_difference


def gcc_phat(base_recording: np.ndarray, node_recording: np.ndarray, max_delay: int, rough_delay: int) -> int:
    """Return how many samples later the sound arrives in node_recording than in base_recording."""
    fft_length = len(base_recording) + len(node_recording) # long enough to avoid wrap-around
    base_spectrum = np.fft.rfft(base_recording, fft_length)
    node_spectrum = np.fft.rfft(node_recording, fft_length)
    cross_spectrum = np.conj(base_spectrum) * node_spectrum
    clock_difference = cross_spectrum / (np.abs(cross_spectrum) + 1e-12)  # PHAT
    clock_difference = keep_sound_band(clock_difference, fft_length)
    votes = np.fft.irfft(clock_difference, fft_length)
    votes = np.fft.fftshift(votes)
    zero_delay = fft_length // 2
    rough_delay = max(-max_delay, min(rough_delay, max_delay))
    smallest_allowed_delay = max(rough_delay - SEARCH_AROUND_ROUGH_DELAY, -max_delay)
    biggest_allowed_delay = min(rough_delay + SEARCH_AROUND_ROUGH_DELAY, max_delay)
    allowed_votes = votes[zero_delay + smallest_allowed_delay : zero_delay + biggest_allowed_delay + 1]
    return int(np.argmax(allowed_votes)) + smallest_allowed_delay