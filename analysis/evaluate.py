import os
import csv
import sys
import glob
import math
import io
import numpy as np

from contextlib import redirect_stdout
from config import BASE_NODE, GROUND_TRUTH_FILE
from tdoa import measure_delays
from localize import find_position


def read_ground_truth() -> dict:
    """Return the real position of every test spot, from the ground truth file."""
    spots = {}
    with open(GROUND_TRUTH_FILE) as file:
        for row in csv.DictReader(file):
            spots[row["spot"]] = (float(row["x"]), float(row["y"]), float(row["z"]))
    return spots


def recording_timestamps(folder: str) -> list:
    """Return the timestamps of all recordings in the folder."""
    timestamps = []
    for path in sorted(glob.glob(f"{folder}/*_{BASE_NODE}.npy")):
        file_name = os.path.basename(path)
        timestamps.append(file_name.replace(f"_{BASE_NODE}.npy", ""))
    return timestamps


folder = sys.argv[1]
folder_name = os.path.basename(folder)
spot = folder_name.split("_")[0]
real_position = read_ground_truth()[spot]

print(folder_name)
errors = []
for timestamp in recording_timestamps(folder):
    with redirect_stdout(io.StringIO()):  # hide the debug prints of tdoa.py
        delays = measure_delays(timestamp, folder)
        point, left_out_node = find_position(delays)

    error_cm = math.dist(point, real_position) * 100
    errors.append(error_cm)

    line = f"  {timestamp}   {error_cm:.1f} cm"
    if left_out_node is not None:
        line += f"   (left out {left_out_node})"
    print(line)

print(f"  median {np.median(errors):.1f} cm, worst {max(errors):.1f} cm")


