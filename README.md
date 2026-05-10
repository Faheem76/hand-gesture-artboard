# Virtual Artboard ✋🎨

Draw on a live camera feed using only your hand gestures — no mouse, no touch screen needed. Point your finger to draw, switch tools by hovering over the toolbar, and create shapes, fill colors, and more in real time.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue) ![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-green) ![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10%2B-orange)

---

## Demo

| Gesture | What happens |
|---|---|
| ☞ Index finger only | Draw / paint on the canvas |
| ✌ Index + middle finger | Navigate toolbar (hover to select) |
| ✋ Open hand (all 5 fingers) | Clear canvas instantly |

---

## Features

- **Freehand pen** with smooth strokes
- **Eraser** tool
- **Shapes** — Line, Rectangle, Circle, Triangle (live preview while drawing)
- **Fill / Bucket** tool
- **10 colors** — white, black, red, green, blue, yellow, cyan, magenta, orange, pink
- **4 brush sizes** — S / M / L / XL
- **Undo** (up to 25 steps)
- **Save** canvas as a PNG file
- Real-time hand skeleton overlay
- FPS counter and mode indicator HUD

---

## Requirements

- Python 3.8 or higher
- A webcam (built-in or USB)
- ~7 MB disk space for the hand tracking model (auto-downloaded on first run)
- Recommended resolution: 1280×720 or higher

---

## Installation

**1. Clone the repository**

```bash
git clone https://github.com/your-username/virtual-artboard.git
cd virtual-artboard
```

**2. (Optional but recommended) Create a virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

---

## Run

```bash
python3 main.py
```

On the **first launch** the app will automatically download the hand landmarker model (~7 MB) from Google's MediaPipe model repository. This happens once and is cached locally.

---

## How to Use

### Drawing

1. Open your hand in front of the camera.
2. **Raise only your index finger** — the green ring appears at your fingertip. Move it across the canvas to draw.
3. **Lower your index finger** (or switch to two fingers) to lift the pen.

### Switching Tools / Colors / Sizes

1. **Raise your index and middle fingers** together (peace sign ✌).
2. Move your hand toward the **top toolbar**.
3. **Hold your fingertip over any item for ~1 second** — a green progress ring fills up and the item is selected.

### Shapes

1. Select a shape tool (Line / Rect / Circle / Triangle) from the toolbar.
2. Raise your **index finger only** and move to where you want to start.
3. Move your finger — a live preview of the shape is drawn.
4. **Lower your finger** to finalize the shape.

### Fill / Bucket

1. Select the **Fill** tool from the toolbar.
2. Raise your **index finger only** and position it over the area you want to fill.
3. The fill triggers on the first frame your finger enters draw mode.

### Clear Canvas

- **Open your entire hand** (all 5 fingers extended) to clear instantly.
- Or press **`c`** on the keyboard.

---

## Keyboard Shortcuts

| Key | Action |
|---|---|
| `q` | Quit |
| `c` | Clear canvas |
| `z` | Undo |
| `s` | Save canvas as PNG |

Saved files are written to the project folder as `artboard_<timestamp>.png`.

---

## Project Structure

```
virtual-artboard/
├── main.py            # Entry point — camera loop and gesture routing
├── hand_tracker.py    # MediaPipe hand detection and gesture recognition
├── canvas.py          # Drawing canvas with undo, shapes, fill, composite
├── toolbar.py         # On-screen toolbar with hover-selection UI
├── requirements.txt   # Python dependencies
└── hand_landmarker.task  # Auto-downloaded on first run (not committed)
```

---

## Tips for Best Results

- **Lighting** — make sure your hand is well lit. Avoid strong backlighting.
- **Background** — a plain, uncluttered background improves detection accuracy.
- **Distance** — keep your hand roughly **40–80 cm** from the camera.
- **Speed** — move your finger at a moderate pace for smooth strokes.
- **One hand** — the app tracks a single hand at a time.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| "Cannot open camera" | Check that no other app is using the webcam. Try changing `cv2.VideoCapture(0)` to `cv2.VideoCapture(1)` in `main.py`. |
| Toolbar items cut off | Your camera resolution may be less than 1280 px wide. The toolbar is optimized for 1280×720+. |
| Gestures not detected | Ensure good lighting and keep your full hand visible to the camera. |
| Low FPS | Close other GPU-intensive apps. The model runs on CPU by default. |
| Model download fails | Download `hand_landmarker.task` manually from [MediaPipe Models](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) and place it in the project folder. |

---

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| `opencv-python` | ≥ 4.8 | Camera capture, drawing primitives, display |
| `mediapipe` | ≥ 0.10 | Real-time hand landmark detection |
| `numpy` | ≥ 1.24 | Canvas array operations |

---

## License

MIT License — feel free to use, modify, and share.
