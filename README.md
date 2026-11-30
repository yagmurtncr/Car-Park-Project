# 🅿️ Car Park Space Counter: see free parking spots live from a camera

<p>
  <img src="https://github.com/yagmurtncr/Car-Park-Project/actions/workflows/demo.yml/badge.svg" alt="Demo" />
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white" />
  <img src="https://img.shields.io/badge/cvzone-CV%20utils-00A98F" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" />
</p>

A real-time **parking space counter** built with OpenCV. It processes a car-park video,
classifies each marked space as **free** or **occupied**, and overlays a live count of
available spots — a classic computer-vision pipeline with no machine-learning model required.

**English** · [Türkçe](README.tr.md)

## What is this?

Circling a car park looking for a spot wastes time. This project watches a single overhead camera and tells you, frame by frame, how many of the 69 marked spaces are free. It needs no training data and no GPU: plain image processing is enough, so it runs in real time on an ordinary laptop.

- **Live count on the video:** every space gets a green (free) or red (taken) box, and the total is shown on top.
- **Set up in a minute:** click on a still image to mark the spaces once; they are saved and reused.
- **Light and fast:** OpenCV only, no model to download.

![How the camera counts free spaces](docs/images/how_it_works_en.svg)

## 👀 See it in action

These images are produced by [`scripts/make_demo.py`](scripts/make_demo.py), which runs the same pipeline as `main.py` on the included video. A GitHub Action re-creates them whenever the code changes.

![Live demo: green boxes are free spaces, red boxes are taken](docs/images/demo.gif)

![Free spaces over the video](docs/images/free_spaces_en.png)

Across the 28-second clip the counter tracks between 12 and 15 free spaces out of 69, and the number goes up as cars leave.

---

## 🎥 How It Works

The pipeline turns each video frame into a clean binary image, then counts white pixels
inside every parking rectangle to decide whether a car is present:

1. **Grayscale** → **Gaussian blur** to reduce noise
2. **Adaptive thresholding** (`ADAPTIVE_THRESH_GAUSSIAN_C`) → binary image
3. **Median blur** + **dilation** to remove speckles and strengthen shapes
4. For each parking box, `cv2.countNonZero` counts white pixels
   - fewer than the threshold (≈900) → **empty** (green box)
   - otherwise → **occupied** (red box)
5. The number of free spaces is rendered on the frame with `cvzone`

Parking-space coordinates are defined once with the interactive picker and stored in the
`CarParkPos` file (Python pickle), so `main.py` reuses them on every run.

### Pipeline

<details>
<summary>Detailed pipeline</summary>

```mermaid
flowchart LR
    VID["🎥 carPark.mp4 frame"] --> GRAY["Grayscale + Gaussian blur"]
    GRAY --> THRESH["Adaptive threshold"]
    THRESH --> MED["Median blur + dilate"]
    MED --> COUNT["countNonZero per parking box"]
    POS[("CarParkPos<br/>(saved positions)")] --> COUNT
    COUNT --> DEC{"count < ~900 ?"}
    DEC -->|yes| FREE["🟩 Free"]
    DEC -->|no| BUSY["🟥 Occupied"]
    FREE --> OUT["Live free-count overlay"]
    BUSY --> OUT
```

</details>

---

## 📁 Project Structure

```text
CarParkProject/
├── main.py                 # Runs detection on the video, shows live free-space count
├── ParkingSpacePicker.py   # Interactive tool to mark/remove parking spaces
├── CarParkPos              # Saved parking-space coordinates (pickle)
├── carPark.mp4             # Source car-park video
└── carParkImg.png          # Reference frame used by the space picker
scripts/
└── make_demo.py            # Re-creates the GIF, still image and chart in docs/images
```

---

## 🚀 Setup

```bash
git clone https://github.com/yagmurtncr/Car-Park-Project.git
cd Car-Park-Project/CarParkProject
pip install -r ../requirements.txt
```

> The scripts load `carPark.mp4`, `carParkImg.png` and `CarParkPos` by relative path,
> so run them from inside the `CarParkProject/` folder.

---

## 💻 Usage

**1. (Optional) Mark parking spaces**

```bash
python ParkingSpacePicker.py
```

- **Left-click** on the reference image to add a parking rectangle
- **Right-click** inside a rectangle to remove it
- Positions are saved automatically to `CarParkPos`

**2. Run the live counter**

```bash
python main.py
```

A window shows the video with green (free) / red (occupied) boxes and the total number of
free spaces. The video loops automatically.

---

## 🛠️ Tech Stack

- **Python**, **OpenCV** (`opencv-python`) — video I/O and image processing
- **cvzone** — convenient text/box overlays
- **NumPy** — dilation kernel and array ops

---

## 📄 License

Released under the [MIT License](LICENSE).
