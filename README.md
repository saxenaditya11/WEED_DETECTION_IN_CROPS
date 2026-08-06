# 🌿 WeedVision — Crop vs. Weed Detection (Web App)

A simple, clean, **web-based** weed-detection project. Upload a photo or video of a
field, and the app draws boxes around each plant, labels it **crop** or
**weed**, and tells you whether to spot-spray.

Built the way I like to work — reasoning first, tech second — and using the
**latest 2026 stack**: Ultralytics **YOLO26** (released Jan 2026, NMS-free),
FastAPI, and an NVIDIA CUDA / TensorRT acceleration path.

- **Crop:** Sesame
- **Weed:** broadleaf field weed (single `weed` class)
- **Task:** object detection → 2 classes (`crop`, `weed`)
- **Real-world payoff:** *spot spraying* — spray only the weeds, sparing the
  crop, cutting herbicide use dramatically.

![Screenshot](screen.png)

---

## 🚀 Quick Start (Clone & Run)

### Prerequisites

- **Python 3.10+** — [download here](https://www.python.org/downloads/)
- **Git LFS** — needed to clone the large model/video files (see below)

### Install Git LFS (one-time)

```bash
# macOS (Homebrew)
brew install git-lfs

# Ubuntu / Debian
sudo apt install git-lfs

# Windows (comes with Git for Windows, or)
# Download from https://git-lfs.github.com
```

Then activate it:

```bash
git lfs install
```

### Clone & Run

```bash
# Clone the repo (Git LFS pulls the large files automatically)
git clone https://github.com/YOUR_USERNAME/Weed-detection.git
cd Weed-detection

# macOS / Linux
chmod +x run.sh
./run.sh

# Windows
setup.bat
```

First run creates a virtual environment, installs everything, and starts the server at
**http://127.0.0.1:8000**. Open it, drop in a field photo or pick a test video, click **Detect weeds**.

> Out of the box it runs with the pretrained `yolo26n.pt` so you can see the
> whole pipeline working immediately (the badge reads *pretrained (demo)*).
> To get real crop/weed labels, train your own model — see **`train_README.md`**
> — and the app auto-switches to it (badge → *weed-trained*).

### Manual Start (if you prefer)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

---

## 📦 Zipping the Project

A helper script is included to create a clean zip (excludes virtual environments, caches, and generated output):

```bash
chmod +x zip_project.sh
./zip_project.sh
# → Creates WeedDetection.zip in the parent directory
```

Or manually:

```bash
cd ..
zip -r WeedDetection.zip "Weed detection/" \
  -x "*.venv/*" "*__pycache__/*" "*.hf_cache/*" \
  -x "*.DS_Store" "*static/output/*.mp4" "*static/output/*.jpg" \
  -x "*runs/*" "*.engine" "*.git/*" "*.zip" "*.pyc"
```

The zip includes all source code, models, test videos, and test images — everything needed to run the project.

---

## 📂 Project Structure

```
Weed detection/
├── app.py               # FastAPI server (API + serves the frontend)
├── detector.py          # YOLO26 inference wrapper (auto GPU/CPU)
├── train.py             # fine-tune YOLO26 on the crop/weed dataset
├── export_tensorrt.py   # NVIDIA TensorRT speed-up (optional)
├── data.yaml            # dataset + class config (0=crop, 1=weed)
├── requirements.txt     # Python dependencies
├── run.sh               # one-command launcher (macOS/Linux)
├── setup.bat            # one-command launcher (Windows)
├── zip_project.sh       # creates a clean shareable zip
├── train_README.md      # dataset download + training steps
├── yolo26n.pt           # pretrained YOLO26 nano weights (demo)
├── screen.png           # screenshot for README
├── .gitignore           # keeps repo clean
├── .gitattributes       # Git LFS config for large files
│
├── models/
│   ├── weed_yolo26.pt         # trained weed detection model
│   ├── yolov3_crop_weed.weights  # legacy YOLOv3 weights
│   ├── crop_weed.cfg          # legacy YOLOv3 config
│   └── obj.names              # class names file
│
├── static/
│   ├── index.html       # clean single-page UI
│   ├── style.css        # frontend styles
│   ├── app.js           # upload, video player, detection logic
│   └── output/          # processed videos land here (generated at runtime)
│
└── weeds_test/
    ├── test/images/     # 15 test images
    └── videotest/       # 3 sample test videos (.mov)
```

---

## 🧠 Path: How This Project Was Reasoned Out

`Principles ✓ → Logic ✓ → Theory ✓ → System ✓ → Stack ✓ → Plan ✓ → Code ✓`

### 0 · First principles (facts we build on)

- **F1.** A digital image is just a grid of numbers (pixels). Finding a weed =
  finding a pattern in that grid.
- **F2.** We can't hand-write rules for "what a weed looks like" — lighting,
  angle and growth stage vary too much. So the pattern must be *learned* from
  labelled examples.
- **F3.** A pretrained detector already knows generic shapes/edges; teaching it
  two new classes needs only ~1300 labelled field images, not millions.
- **F4.** The practical goal isn't a pretty box — it's a **decision**: spray or
  don't spray this patch.
- **F5.** It must run in a browser with no install for the end user → a small
  web server does the ML, the browser only shows results.

### 1 · Logic chain (plain language)

```
1. User uploads a field image in the browser
              ↓
2. Browser sends the image to the server
              ↓
3. Server runs the YOLO26 model on the image
              ↓
4. Model returns boxes, each tagged crop or weed + a confidence score
              ↓
5. Server converts boxes to simple numbers and sends them back
              ↓
6. Browser draws the boxes over the image
              ↓
7. If any weed box exists → recommend spot-spray; else → all clear
```

### 2 · Theory (why each link works)

- **Detection (step 3–4):** the model slides learned filters over the pixel
  grid (F1) and outputs regions that match "crop" or "weed" (F2). YOLO26 is
  *NMS-free* — it no longer needs a separate step to merge duplicate boxes, so
  it's faster and simpler to deploy.
- **Confidence threshold (step 4 & 7):** a slider trades two errors —
  spraying a crop by mistake vs. missing a weed. The user tunes it live.
- **Decision (step 7, from F4):** counting weed boxes turns detection into an
  actionable spray/no-spray call.

### 3 · System shape

```
┌────────────────────────┐
│ Browser (static/)      │  steps 1, 6, 7 — upload UI + canvas overlay
└───────────┬────────────┘
            ↓  image (multipart POST /api/detect)
┌────────────────────────┐
│ API server (app.py)    │  steps 2, 5 — receive image, return JSON
└───────────┬────────────┘
            ↓  file path
┌────────────────────────┐
│ Detector (detector.py) │  steps 3, 4 — YOLO26 inference
└────────────────────────┘
```

### 4 · Tech mapping

| Box | Tool | Why (traces to) |
|-----|------|--------------------|
| Model | **Ultralytics YOLO26** (`yolo26n`) | latest stable YOLO, NMS-free, fast on edge — F3, F1 |
| API server | **FastAPI + Uvicorn** | tiny, async, one-file, auto docs — F5 |
| Frontend | **Vanilla HTML/CSS/JS + `<canvas>`** | no build step, clean & simple — F5 |
| Training | **YOLO26 fine-tune** on crop/weed set | F2, F3 |
| Speed-up | **NVIDIA CUDA + TensorRT** (`.engine`) | 2–5x faster inference on GPU |
| (optional) masks | **YOLO26-seg / SAM 2** | pixel-level weed masks if needed |

### 5 · Build plan (milestones)

1. Inference engine loads a model and returns boxes ✓
2. API serves `/api/detect` ✓
3. Browser uploads + draws boxes ✓
4. Spray recommendation from weed count ✓
5. Training script to make the real weed model ✓

---

## ⚙️ Tech Stack (Latest, 2026)

- **Ultralytics YOLO26** — newest stable YOLO, NMS-free, released January 2026
- **FastAPI + Uvicorn** — async Python web server
- **PyTorch** backend (CUDA build for NVIDIA GPUs)
- **NVIDIA TensorRT** — optional FP16/INT8 engine for real-time speed
- **HTML5 Canvas** frontend — no framework, no build step

## 📝 Notes for the Report / Viva

- *Why YOLO26?* One model, six vision tasks, NMS-free end-to-end inference, and
  strong small-object accuracy — weeds are often small seedlings.
- *Why sesame crop + weed dataset?* Small (~1300 imgs), cleanly YOLO-labelled,
  trains in minutes on a single GPU — ideal scope for a course project.
- *Why detection and not classification?* We need *where* the weed is (to spray
  that spot), not just *whether* one exists.
- *Metric to report:* mAP@0.5 on the validation split (expect ~0.85–0.90).

---

## 📄 License

This project is for educational purposes.
