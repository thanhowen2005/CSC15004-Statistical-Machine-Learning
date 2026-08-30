from dataclasses import dataclass
import os

@dataclass
class RTDETRConfig:
    # Model
    model_name: str = "rtdetr-l.pt"

    # Pipeline control
    # ==========================================
    only_test: bool = False
    best_weight_path: str = "./runs/detect/outputs/rtdetr-l/weights/best.pt"

    # Dataset
    dataset_dir: str = "./data_YOLO"
    data_yaml_path: str = os.path.join(dataset_dir, "data.yaml")

    # Training
    epochs: int = 300
    batch_size: int = 16
    imgsz: int = 960
    device: str = "0"
    optimizer: str = "AdamW"
    learning_rate: float = 0.0005
    patience: int = 50

    # Augmentation
    mosaic: float = 1.0
    close_mosaic: int = 10
    mixup: float = 0.0
    fliplr: float = 0.5

    # Output
    project_path: str = "./outputs"
    run_name: str = "rtdetr-l"
    
    # Classes
    num_classes: int = 5
    class_names: tuple = ("Coverall", "Face_Shield", "Gloves", "Goggles", "Mask")