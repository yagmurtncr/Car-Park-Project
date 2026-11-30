"""Render README visuals from the real pipeline: an animated GIF, a still frame and a chart of free spaces.

    pip install -r requirements.txt imageio matplotlib
    python scripts/make_demo.py

Writes docs/images/demo.gif, docs/images/demo.png and docs/images/free_spaces_{en,tr}.png.
Uses exactly the same image processing as CarParkProject/main.py, without opening a window.
"""
from __future__ import annotations

import pickle
from pathlib import Path

import cv2
import cvzone
import imageio.v2 as imageio
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "CarParkProject"
OUT = ROOT / "docs" / "images"
WIDTH, HEIGHT = 107, 48


def process(img, positions):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3, 3), 1)
    thresh = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 25, 16)
    median = cv2.medianBlur(thresh, 5)
    dilate = cv2.dilate(median, np.ones((3, 3), np.uint8), iterations=1)
    free = 0
    for x, y in positions:
        count = cv2.countNonZero(dilate[y:y + HEIGHT, x:x + WIDTH])
        if count < 900:
            color, thickness = (0, 255, 0), 5
            free += 1
        else:
            color, thickness = (0, 0, 255), 2
        cv2.rectangle(img, (x, y), (x + WIDTH, y + HEIGHT), color, thickness)
    cvzone.putTextRect(img, f"Free: {free}/{len(positions)}", (100, 50), scale=3, thickness=5, offset=20,
                       colorR=(0, 200, 0) if free else (0, 0, 255))
    return img, free


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(SRC / "CarParkPos", "rb") as f:
        positions = pickle.load(f)
    cap = cv2.VideoCapture(str(SRC / "carPark.mp4"))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    frames, counts, times = [], [], []
    i = 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        img, free = process(img, positions)
        counts.append(free)
        times.append(i / fps)
        if i % 24 == 0:
            small = cv2.resize(img, (400, int(img.shape[0] * 400 / img.shape[1])), interpolation=cv2.INTER_AREA)
            frames.append(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))
        if i == 60:
            cv2.imwrite(str(OUT / "demo.png"), cv2.resize(img, (960, int(img.shape[0] * 960 / img.shape[1])), interpolation=cv2.INTER_AREA))
        i += 1
    imageio.mimsave(OUT / "demo.gif", frames, duration=0.2, loop=0)

    for lang, title, xl, yl in (
        ("en", f"Free spaces over the video ({len(positions)} spaces)", "Seconds", "Free spaces"),
        ("tr", f"Video boyunca boş park yeri ({len(positions)} yer)", "Saniye", "Boş park yeri"),
    ):
        fig, ax = plt.subplots(figsize=(9, 3.4))
        ax.plot(times, counts, color="#257de0", linewidth=2.2)
        ax.fill_between(times, counts, color="#257de0", alpha=0.12)
        ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color="#191919")
        ax.set_xlabel(xl, color="#666666")
        ax.set_ylabel(yl, color="#666666")
        ax.set_ylim(0, max(counts) * 1.3 + 1)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.grid(axis="y", color="#eeeeee")
        fig.savefig(OUT / f"free_spaces_{lang}.png", dpi=150, facecolor="white", bbox_inches="tight", pad_inches=0.25)
        plt.close(fig)
    print(f"{i} frames, free spaces min {min(counts)} max {max(counts)}")


if __name__ == "__main__":
    main()
