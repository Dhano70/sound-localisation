import math
from config import NODES, BASE_NODE, SPEED_OF_SOUND, SAMPLE_RATE

def predicted_delays(point: tuple) -> dict:
    """Return how many samples later each node would hear a sound from point than the base."""
    base_distance = math.dist(point, NODES[BASE_NODE]["position"])

    delays = {}
    for name, info in NODES.items():
        if name == BASE_NODE:
            continue
        distance_difference = math.dist(point, info["position"]) - base_distance
        delays[name] = distance_difference / SPEED_OF_SOUND * SAMPLE_RATE
    return delays