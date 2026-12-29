"""Follow every spot frame by frame through the source recording and see which candidate it reaches.

Usage: python verify_spots.py <checkout of fruits-360-original-size>
Needs numpy and opencv-python-headless. The recordings used are listed in source_map.json.
"""
import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np

here = Path(__file__).resolve().parent
marks = json.loads((here.parent / "environment/assets/marks.json").read_text())
source = json.loads((here / "source_map.json").read_text())
data = Path(sys.argv[1])


def recording(name):
    fruit, turn = name.split(" / ")
    frames = {}
    for split in ("Training", "Validation", "Test"):
        for path in (data / split / fruit).glob(turn + "_*.jpg"):
            frames[int(re.search(r"_(\d+)\.jpg$", path.name)[1])] = path
    return frames


def follow(frames, first, last, points, window):
    step = 1 if last > first else -1
    pictures = [cv2.imread(str(frames[i])) for i in range(first, last + step, step)]
    scale = max(1.0, 500 / pictures[0].shape[1])
    pictures = [cv2.resize(cv2.cvtColor(p, cv2.COLOR_BGR2GRAY), None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC) for p in pictures]
    height = max(p.shape[0] for p in pictures) + 120
    width = max(p.shape[1] for p in pictures) + 120
    padded = []
    for p in pictures:
        canvas = np.full((height, width), 255, np.uint8)
        canvas[60:60 + p.shape[0], 60:60 + p.shape[1]] = p
        padded.append(canvas)
    spots = np.float32(points)[:, None] * scale + 60
    for a, b in zip(padded, padded[1:]):
        spots, _, _ = cv2.calcOpticalFlowPyrLK(a, b, spots, None, winSize=(window, window), maxLevel=4)
    return (spots[:, 0] - 60) / scale, pictures[0].shape[1] / scale


good = 0
for name, entry in source.items():
    frames = recording(entry["recording"])
    letters = sorted(marks[name]["candidates"])
    places = np.array([marks[name]["candidates"][x] for x in letters])
    start = np.array(marks[name]["point"])
    ends = [follow(frames, entry["before_frame"], entry["after_frame"], [start], w) for w in (21, 31, 41)]
    ahead = np.median([np.hypot(*(places - e[0]).T) / e[1] for e in ends], axis=0) * 100
    ends = [follow(frames, entry["after_frame"], entry["before_frame"], places, w) for w in (21, 31, 41)]
    back = np.median([np.hypot(*(e[0] - start).T) / e[1] for e in ends], axis=0) * 100
    found = letters[int(ahead.argmin())], letters[int(back.argmin())]
    good += found == (entry["answer"],) * 2
    a = letters.index(entry["answer"])
    print(name, entry["answer"], "forward", found[0], f"{ahead[a]:.1f}", "backward", found[1], f"{back[a]:.1f}", "next best", f"{np.delete(back, a).min():.1f}")
print(good, "of", len(source), "confirmed in both directions")
