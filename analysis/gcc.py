import numpy as np

def gcc_phat(first: np.ndarray, second: np.ndarray) -> int:
    n = len(first) + len(second)
    first_spectrum = np.fft.rfft(first, n)
    second_spectrum = np.fft.rfft(second, n)
    cross_spectrum = np.conj(first_spectrum) * second_spectrum











if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True) 

    first = np.array([0, 0, 1, 0, 0, 0, 0, 0], dtype=float)
    second = np.array([0, 0, 0, 0, 1, 0, 0, 0], dtype=float)

    n = len(first) + len(second)
    first_spectrum = np.fft.rfft(first, n)
    second_spectrum = np.fft.rfft(second, n)

    print("size first: ", np.abs(first_spectrum))
    print("size second:", np.abs(second_spectrum))
    print("clock first: ", np.angle(first_spectrum))
    print("clock second:", np.angle(second_spectrum))

    cross = np.conj(first_spectrum) * second_spectrum
    print("size cross: ", np.abs(cross))
    print("clock cross:", np.angle(cross))