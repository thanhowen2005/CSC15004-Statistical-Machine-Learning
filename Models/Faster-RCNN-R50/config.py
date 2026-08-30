from dataclasses import dataclass
import os

@dataclass
class FasterRCNNConfig:
    # Model
    model_name: str = "fasterrcnn_resnet50_fpn_v2"

    # Pipeline control
    only_test: bool = False
    best_weight_path: str = "./outputs/faster_rcnn/weights/best.pth"

    # ==========================================
    # DATASET STRUCTURE (COCO FORMAT)
    # ==========================================
    dataset_dir: str = "./data_COCO"
    
    # Image directories
    train_img_dir: str = os.path.join(dataset_dir, "images")
    val_img_dir: str = os.path.join(dataset_dir, "images")
    test_img_dir: str = os.path.join(dataset_dir, "images")
    
    # JSON annotation files
    train_json: str = os.path.join(dataset_dir, "annotations", "train.json")
    val_json: str = os.path.join(dataset_dir, "annotations", "val.json")
    test_json: str = os.path.join(dataset_dir, "annotations", "test.json")

    # ==========================================
    # TRAINING PARAMETERS
    # ==========================================
    epochs: int = 150            # Maximum number of epochs
    patience: int = 30           # Maximum number of epochs without improvement before stopping
    batch_size: int = 4          # Safe limit to avoid T4 VRAM overflow
    device: str = "cuda"         
    
    learning_rate: float = 1e-5  
    weight_decay: float = 1e-4     
    
    # Output
    project_path: str = "./outputs"
    run_name: str = "faster_rcnn"
    
    # Classes (Required +1 because Class 0 is Background)
    num_classes: int = 5 + 1 
    class_names: tuple = ("Background", "Coverall", "Face_Shield", "Gloves", "Goggles", "Mask")