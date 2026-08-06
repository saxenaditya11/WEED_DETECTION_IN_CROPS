"""
train.py — fine-tune YOLO26 on the crop-vs-weed dataset
=======================================================
This is the step that turns the generic YOLO26 model into a *weed* model.

Theory (why this works): YOLO26 already knows how to find general shapes/edges
in images (it was pretrained on the huge COCO dataset). Fine-tuning nudges those
learned features toward two new classes — 'crop' and 'weed' — using only ~1300
labelled field images, which is why it trains in minutes on a single GPU.

Usage
-----
1. Download the dataset (see train_README.md) into ./dataset with the layout in
   data.yaml.
2. Train:
       python train.py --model yolo26n.pt --epochs 60 --imgsz 640
3. The best weights are copied to  models/weed_yolo26.pt  and the web app will
   pick them up automatically on next start.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from ultralytics import YOLO

BASE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="yolo26n.pt",
                    help="base weights (yolo26n/s/m .pt). n = fastest, m = most accurate")
    ap.add_argument("--data", default=str(BASE / "data.yaml"))
    ap.add_argument("--epochs", type=int, default=60)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--device", default=None,
                    help="'0' for first NVIDIA GPU, 'cpu' to force CPU (auto if unset)")
    args = ap.parse_args()

    model = YOLO(args.model)
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        project=str(BASE / "runs"),
        name="weed_yolo26",
        patience=15,          # early-stop if val mAP stops improving
        plots=True,           # writes confusion matrix + PR curves
    )

    # Copy the best checkpoint to where the web app looks for it.
    best = Path(results.save_dir) / "weights" / "best.pt"
    dst = BASE / "models" / "weed_yolo26.pt"
    dst.parent.mkdir(exist_ok=True)
    if best.exists():
        shutil.copy(best, dst)
        print(f"\n✅ Trained model saved to {dst}")
        print("   Restart the web app (./run.sh) to use it.")
    else:
        print("⚠️  best.pt not found — check the training logs above.")


if __name__ == "__main__":
    main()
