# Must match firmware
SAMPLE_RATE = 48000
CHIRP_FREQUENCY_START = 16000
CHIRP_FREQUENCY_END = 20000
CHIRP_DURATION_MS = 200
CHIRP_DURATION_S = CHIRP_DURATION_MS / 1000
CHIRP_SAMPLES = SAMPLE_RATE * CHIRP_DURATION_MS // 1000
CHIRP_FADE_MS = 10
CHIRP_FADE_SAMPLES = SAMPLE_RATE * CHIRP_FADE_MS // 1000

# Serial
BAUD_RATE = 921600

# Recordings: capture.py saves here, tdoa.py reads from here
RECORDINGS_FOLDER = "recordings/room/p1_handclap"

# Chirp detection: only search this close to the middle of the recording
CHIRP_SEARCH_MARGIN_S = 0.3

# GCC-PHAT only uses these frequencies
SOUND_FREQUENCY_LOW = 100
SOUND_FREQUENCY_HIGH = 8000

SPEED_OF_SOUND = 343  # m/s, at 20 °C

# Localisation: search box (corners in metres) and grid step
SEARCH_AREA_MIN = (0.0, 0.0, 0.0)
SEARCH_AREA_MAX = (4.34, 3.83, 2.40)
COARSE_GRID_STEP = 0.05
FINE_GRID_STEP = 0.005

# Setup: positions in metres (x, y, z), measured from one fixed point (origin)
SPEAKER_POSITION = (3.38, 2.98, 0.77)
BASE_NODE = "base"
NODES = {
    "base":  {"port": "/dev/cu.usbmodem5CE51435351", "ip": "172.20.10.5", "position": (3.38, 3.08, 0.77)},
    "node1": {"port": "/dev/cu.usbmodem5CE51450281", "ip": "172.20.10.7", "position": (3.46, 0.60, 0.02)},
    "node2": {"port": "/dev/cu.usbmodem5B3E0924431", "ip": "172.20.10.6", "position": (1.14, 3.33, 2.37)},
    "node3": {"port": "/dev/cu.usbmodem5CE60442861", "ip": "172.20.10.2", "position": (0.55, 0.34, 1.40)}
}