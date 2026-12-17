import sys
import math
import numpy as np

from tdoa import measure_delays
from config import (
    NODES, BASE_NODE, SPEED_OF_SOUND, SAMPLE_RATE,
    SEARCH_AREA_MIN, SEARCH_AREA_MAX, COARSE_GRID_STEP, FINE_GRID_STEP
)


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


def delay_error(point: tuple, measured_delays: dict) -> float:
    """Return how badly point fits the measured delays (0 is a perfect fit)."""
    predicted = predicted_delays(point)

    total_error = 0
    for name, measured in measured_delays.items():
        total_error += (measured - predicted[name]) ** 2
    return total_error


def grid_axes(low_corner: tuple, high_corner: tuple, step: float) -> tuple:
    """Return the x, y and z values of a grid with this step inside the box."""
    x_values = np.arange(low_corner[0], high_corner[0] + step, step)
    y_values = np.arange(low_corner[1], high_corner[1] + step, step)
    z_values = np.arange(low_corner[2], high_corner[2] + step, step)
    return x_values, y_values, z_values


def best_grid_point(x_values, y_values, z_values, measured_delays: dict) -> tuple:
    """Return the point of this grid with the smallest delay error."""
    best_point = None
    best_error = float("inf")
    for x in x_values:
        for y in y_values:
            for z in z_values:
                error = delay_error((x, y, z), measured_delays)
                if error < best_error:
                    best_error = error
                    best_point = (x, y, z)
    return best_point


def locate(measured_delays: dict) -> tuple:
    """Return the sound's position: coarse grid first, then a fine grid around the best point."""
    x_values, y_values, z_values = grid_axes(SEARCH_AREA_MIN, SEARCH_AREA_MAX, COARSE_GRID_STEP)
    coarse_point = best_grid_point(x_values, y_values, z_values, measured_delays)
    
    fine_low = []
    fine_high = []
    for axis in range(3):
        fine_low.append(max(coarse_point[axis] - COARSE_GRID_STEP, SEARCH_AREA_MIN[axis]))
        fine_high.append(min(coarse_point[axis] + COARSE_GRID_STEP, SEARCH_AREA_MAX[axis]))
    
    x_values, y_values, z_values = grid_axes(fine_low, fine_high, FINE_GRID_STEP)
    fine_point = best_grid_point(x_values, y_values, z_values, measured_delays)
    return fine_point


if __name__ == "__main__":
    timestamp = sys.argv[1]
    delays = measure_delays(timestamp)
    x, y, z = locate(delays)
    print(f"Sound at x = {x:.3f} m, y = {y:.3f} m, z = {z:.3f} m")