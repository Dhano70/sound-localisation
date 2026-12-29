import os
import csv
import glob

from config import BASE_NODE, GROUND_TRUTH_FILE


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


