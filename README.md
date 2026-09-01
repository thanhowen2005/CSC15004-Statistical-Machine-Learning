# Automated System for Medical Personal Protective Equipment Compliance Monitoring

**Course:** CSC15004 - Statistical Machine Learning  
**Team Members:** Nguyễn Thanh Owen (23127447), Nguyễn Đăng Phôn (23127451)  

Object detection models comparison project evaluating Faster R-CNN, RT-DETR, YOLOv8, and YOLO26 on the CPPE-5 dataset, integrated into a real-time checkpoint screening web application (PPE Gate).

## Quick Start

### Environment Requirements

- Python >= 3.8
- CUDA 11.8+ (optional, for GPU acceleration)

### Installation

```bash
pip install -r requirements.txt
```

## Directory Structure

```
23127447_23127451/
├── Data_Preparation/          # Data preparation scripts and notebooks
├── Docs/                      # Documentation and reports
│   ├── report.pdf            # Detailed project report
│   └── slide.pdf             # Presentation slides
├── Models/                    # Source code and model configurations
│   ├── Faster-RCNN-R50/      # Faster R-CNN model
│   │   ├── config.py         # Training configuration
│   │   ├── train.py          # Training script
│   │   └── data_COCO/        # COCO format dataset
│   ├── RT-DETR-L/            # RT-DETR model
│   │   ├── config.py
│   │   ├── train.py
│   │   └── data_YOLO/        # YOLO format dataset
│   ├── Yolo26m/              # YOLO26 model
│   │   ├── config.py
│   │   ├── train.py
│   │   └── data_YOLO/
│   └── Yolov8m/              # YOLOv8 Medium model
│       ├── config.py
│       ├── train.py
│       └── data_YOLO/
├── Weights/                   # model weights
├── source/                    # Web application (backend + frontend)
│   ├── backend/              # REST API server
│   └── frontend/             # Web interface
└── README.md                 # Project documentation
```

## Getting Dataset

**Raw Data (CPPE-5 Dataset):**
The original CPPE-5 dataset is available on the [official GitHub repository](https://github.com/Rishit-dagli/CPPE-Dataset).

- Raw data format: COCO JSON with annotations and images
- Contains: `annotations/` (train.json, test.json) and `images/` folders

**Processed Data for This Project:**
Download the **pre-processed and ready-to-use** dataset from [Google Drive](https://drive.google.com/drive/folders/1xKy4DiF6YLgKaefhj9x7RlYqAibI1Bmg?usp=drive_link).

The processed dataset includes:
- **data_COCO/** - COCO format with train/val/test split (for Faster R-CNN)
- **data_YOLO/** - YOLO format with normalized coordinates (for RT-DETR, YOLOv8, YOLO26)

After downloading, extract into the corresponding model directories:

```bash
# For COCO format models (Faster R-CNN)
Models/Faster-RCNN-R50/data_COCO/

# For YOLO format models (RT-DETR, YOLOv8, YOLO26)
Models/RT-DETR-L/data_YOLO/
Models/Yolov8m/data_YOLO/
Models/Yolo26m/data_YOLO/
```

## Dataset Formats

This project uses two dataset formats depending on the model requirements:

### COCO Format (for Faster R-CNN)

```
data_COCO/
├── annotations/
│   ├── train.json      # Training annotations in COCO format
│   ├── val.json        # Validation annotations in COCO format
│   └── test.json       # Test annotations in COCO format
└── images/
    └── (all images in one folder)
```

**COCO Format Details:**
- Annotations are stored as JSON files
- Each JSON file contains image metadata and bounding box annotations
- Format: `{"images": [...], "annotations": [...], "categories": [...]}`
- Bounding boxes are defined as `[x, y, width, height]` (top-left coordinates)
- All images are stored in a single `images/` folder regardless of train/val/test split

### YOLO Format (for RT-DETR, YOLOv8, YOLO26)

```
data_YOLO/
├── data.yaml           # Dataset configuration file
├── images/
│   ├── train/          # Training images
│   ├── val/            # Validation images
│   └── test/           # Test images
└── labels/
    ├── train/          # Training label files (*.txt)
    ├── val/            # Validation label files (*.txt)
    └── test/           # Test label files (*.txt)
```

**YOLO Format Details:**
- Each image has a corresponding `.txt` file with the same name
- Bounding boxes are defined as `<class_id> <x_center> <y_center> <width> <height>`
- All coordinates are **normalized** to range [0, 1] relative to image dimensions
- Multiple annotations per image are on separate lines
- The `data.yaml` file specifies paths and class names:

```yaml
# data.yaml example
path: /path/to/data_YOLO
train: images/train
val: images/val
test: images/test
nc: 5  # Number of classes
names: ['Coverall', 'Face_Shield', 'Gloves', 'Goggles', 'Mask']
```

## Configuring Train/Test Mode

Each model's `config.py` uses an `only_test` flag to control the execution mode. Simply modify this parameter before running:

### For Training Mode:

```python
# config.py
only_test = False  # Set to False to enable training
```

Then run:
```bash
python train.py
```

### For Testing/Inference Mode:

```python
# config.py
only_test = True   # Set to True to skip training and run inference only
best_weight_path = "./runs/detect/outputs/model_name/weights/best.pt"  # Path to trained weights
```

Then run:
```bash
python train.py  # This will only run the test/evaluation phase
```

**Note:** When `only_test = True`, the script will skip training and directly evaluate the model using the checkpoint specified in `best_weight_path`. Make sure the checkpoint path exists before running.

## Weights

Download the model checkpoints from [Google Drive](https://drive.google.com/drive/folders/1dYABAyyHPq0kPfggEGPspsJjK3OrpfAD?usp=sharing).

Each model's pretrained weights should be placed in the corresponding directory:

```bash
# Faster R-CNN weights
Models/Faster-RCNN-R50/outputs/faster_rcnn/weights/best.pth

# RT-DETR weights
Models/RT-DETR-L/runs/detect/outputs/rtdetr-l/weights/best.pt

# YOLOv8 weights
Models/Yolov8m/runs/detect/outputs/yolov8m/weights/best.pt

# YOLO26 weights
Models/Yolo26m/runs/detect/outputs/yolo26/weights/best.pt
```

Update the `best_weight_path` in `config.py` if your checkpoint locations differ from the defaults.

## Video Demo
Check out the demonstration of the models and web application in action:

**[▶️ Watch the PPE Gate Video Demo on YouTube](https://www.youtube.com/watch?v=NxU0uqKq4xI)**

---