import sys
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import hilbert
from config import SAMPLE_RATE
from chirp import make_reference_chirp, compute_ncc_scores, find_chirp_start, keep_chirp_band

recording = np.load(sys.argv[1])
recording = recording - recording.mean()
filtered_recording = keep_chirp_band(recording)

reference = make_reference_chirp()
ncc_scores = compute_ncc_scores(filtered_recording, reference)
ncc_envelope = np.abs(hilbert(ncc_scores))

chirp_start_sample = find_chirp_start(recording)
chirp_start_time = chirp_start_sample / SAMPLE_RATE
print(f"Chirp starts at sample number: {chirp_start_sample} ({chirp_start_time:.4f} s), "
      f"match score: {ncc_envelope[chirp_start_sample]:.4f}"
)

recording_times = np.arange(len(recording)) / SAMPLE_RATE
score_times = np.arange(len(ncc_scores)) / SAMPLE_RATE

plt.subplot(2, 1, 1)
plt.plot(recording_times, recording)
plt.axvline(chirp_start_time, color="red", alpha=0.4)
plt.title("Recording with detected chirp start")
plt.ylabel("Amplitude")
plt.grid()

plt.subplot(2, 1, 2, sharex=plt.gca())
plt.plot(score_times, ncc_scores, label="NCC score")
plt.plot(score_times, ncc_envelope, label="envelope")
plt.legend()
plt.axvline(chirp_start_time, color="red", alpha=0.4)
plt.title("NCC scores")
plt.xlabel("Time (s)")
plt.grid()

plt.tight_layout()
plt.show()