# Must match firmware
SAMPLE_RATE = 48000
CHIRP_FREQUENCY_START = 10000
CHIRP_FREQUENCY_END = 14000
CHIRP_DURATION_MS = 200
CHIRP_DURATION_S = CHIRP_DURATION_MS / 1000
CHIRP_SAMPLES = SAMPLE_RATE * CHIRP_DURATION_MS // 1000
CHIRP_FADE_MS = 10
CHIRP_FADE_SAMPLES = SAMPLE_RATE * CHIRP_FADE_MS // 1000

# Serial
BAUD_RATE = 921600

# Recordings: capture_wifi.py saves here, localize.py reads from here
RECORDINGS_FOLDER = "recordings/room3/6nodes/P2_clapPhone_newpos"

# Real positions of the test spots, used by evaluate.py
GROUND_TRUTH_FILE = "recordings/room3/ground_truth.csv"

# Chirp detection: only search this close to the middle of the recording
CHIRP_SEARCH_MARGIN_S = 0.8

# GCC-PHAT only uses these frequencies
SOUND_FREQUENCY_LOW = 100
SOUND_FREQUENCY_HIGH = 6000

SPEED_OF_SOUND = 343  # m/s, at 20 °C

# Finding the direct sound
SOUND_START_FACTOR = 3  # times louder than the noise
SEARCH_AROUND_ROUGH_DELAY = 30  # samples
PRECISE_START_THRESHOLD = 0.3  # part of the loudest value near the rough start
MAX_DELAY_MISMATCH = 15  # samples, more than this and the node is left out

# Localisation: search box (corners in metres) and grid step
SEARCH_AREA_MIN = (0.0, 0.0, 0.0)
SEARCH_AREA_MAX = (4.21, 3.85, 2.40)
COARSE_GRID_STEP = 0.05
FINE_GRID_STEP = 0.005

# Setup: positions in metres (x, y, z), measured from one fixed point (origin)
SPEAKER_POSITION = (2.80, 0.34, 0.82)
BASE_NODE = "base"
NODES = {
    "base":  {"port": "/dev/cu.usbmodem5CE51435351", "ip": "192.168.2.27", "position": (2.80, 0.24, 0.82)},
    "node1": {"port": "/dev/cu.usbmodem5CE51450281", "ip": "192.168.2.29", "position": (3.25, 2.94, 0.77)},
    "node2": {"port": "/dev/cu.usbmodem5B3E0924431", "ip": "192.168.2.37", "position": (0.39, 0.68, 1.2)},
    "node3": {"port": "/dev/cu.usbmodem5CE60442861", "ip": "192.168.2.38", "position": (1.32, 3.20, 2.37)},
    "node4": {"port": "/dev/cu.usbmodem5CF91759881", "ip": "192.168.2.39", "position": (2.13, 1.50, 1.97)},
    "node5": {"port": "/dev/cu.usbmodem5CE51449471", "ip": "192.168.2.41", "position": (3.52, 1.55, 0.59)}
}