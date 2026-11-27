# Must match firmware
SAMPLE_RATE = 16000
CHIRP_FREQUENCY_START = 2000
CHIRP_FREQUENCY_END = 6000
CHIRP_DURATION_MS = 50
CHIRP_DURATION_S = CHIRP_DURATION_MS / 1000
CHIRP_SAMPLES = SAMPLE_RATE * CHIRP_DURATION_MS // 1000

# Serial
BAUD_RATE = 921600

SPEED_OF_SOUND = 343  # m/s, at 20 °C

# Setup: positions in metres (x, y), measured from one fixed point (origin)
SPEAKER_POSITION = (0.0, 0.0)
BASE_NODE = "base"
NODES = {
    "base":  {"port": "/dev/cu.usbmodem5CE51435351", "position": (0.0, 0.0)},
    "node1": {"port": "/dev/cu.usbmodem5CE51450281", "position": (0.0, 0.0)},
}