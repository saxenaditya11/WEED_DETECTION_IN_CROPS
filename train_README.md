# Dataset & Training Guide

## 1. Get the dataset

**Crop and Weed Detection** — sesame crop vs. broadleaf weed, ~1300 images,
already labelled in YOLO format with 2 classes (`0 = crop`, `1 = weed`).

- Kaggle: `ravirajsinh45/crop-and-weed-detection-data-with-bounding-boxes`
- Download with the Kaggle CLI:

```bash
pip install kaggle
kaggle datasets download -d ravirajsinh45/crop-and-weed-detection-data-with-bounding-boxes
unzip crop-and-weed-detection-data-with-bounding-boxes.zip -d raw_dataset
```

The zip contains an `agri_data/data/` folder with paired `*.jpeg` images and
`*.txt` YOLO labels.

## 2. Arrange into train/val

Create this layout (an 80/20 split):

```
dataset/
  images/train/   images/val/
  labels/train/   labels/val/
```

Quick split (bash):

```bash
mkdir -p dataset/images/{train,val} dataset/labels/{train,val}
imgs=(raw_dataset/agri_data/data/*.jpeg)
n=${#imgs[@]}; val=$((n/5)); i=0
for img in "${imgs[@]}"; do
  base=$(basename "$img" .jpeg); split=train
  [ $i -lt $val ] && split=val
  cp "$img" "dataset/images/$split/"
  cp "raw_dataset/agri_data/data/$base.txt" "dataset/labels/$split/"
  i=$((i+1))
done
```

`data.yaml` already points at this `dataset/` folder.

## 3. Train

```bash
python train.py --model yolo26n.pt --epochs 60 --imgsz 640
```

- On an NVIDIA GPU this finishes in ~10–20 min and reaches ~0.85–0.90 mAP50.
- No GPU? Use `--epochs 20 --imgsz 416` for a quick (slower) CPU run.

The best weights are copied to `models/weed_yolo26.pt` automatically. Restart
the web app and it will use them (the badge switches from *pretrained (demo)* to
*weed-trained*).

## 4. (Optional) NVIDIA TensorRT speed-up

```bash
python export_tensorrt.py     # makes models/weed_yolo26.engine (FP16)
```

TensorRT fuses layers for your specific GPU — typically 2–5x faster inference.
