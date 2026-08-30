import os
import yaml
from ultralytics import RTDETR
from config import RTDETRConfig

def generate_yaml(cfg: RTDETRConfig):
    """Automatically generate data.yaml file for Ultralytics"""
    yaml_content = {
        'train': os.path.abspath(os.path.join(cfg.dataset_dir, 'images/train')),
        'val': os.path.abspath(os.path.join(cfg.dataset_dir, 'images/val')),
        'test': os.path.abspath(os.path.join(cfg.dataset_dir, 'images/test')),
        'nc': cfg.num_classes,
        'names': list(cfg.class_names)
    }
    with open(cfg.data_yaml_path, 'w', encoding='utf-8') as f:
        yaml.dump(yaml_content, f, sort_keys=False)
    print(f"[*] Created configuration file: {cfg.data_yaml_path}")


def run_test(cfg: RTDETRConfig, weights_path: str):
    """Detailed evaluation function on the Test set (Additionally calculates F1-Score, Precision, Recall and FPS)"""
    print("\n" + "="*60)
    print(" EVALUATING MODEL ON TEST SET")
    print("="*60)
    
    #cfg.device = "cpu" # Run test on CPU to avoid CUDA out of memory error
    
    if not os.path.exists(weights_path):
        print(f"[ERROR] Weight file not found at: {weights_path}")
        return

    print(f"[*] Loading best weights from: {weights_path}")
    test_model = RTDETR(weights_path)
    
    # 1. Run evaluation on Test set
    metrics = test_model.val(
        data=cfg.data_yaml_path,
        split='test',
        device=cfg.device,
        imgsz=cfg.imgsz,
        project=cfg.project_path,
        name=f"{cfg.run_name}_test",
        exist_ok=True,
        verbose=False 
    )
    
    # 2. Extract Precision and Recall arrays
    p_array = metrics.box.p
    r_array = metrics.box.r
    
    mean_precision = p_array.mean()
    mean_recall = r_array.mean()
    f1_score = 2 * (mean_precision * mean_recall) / (mean_precision + mean_recall + 1e-6)
    
    # 3. EXTRACT SPEED & FPS
    speed = metrics.speed
    preprocess_ms = speed.get('preprocess', 0.0)
    inference_ms = speed.get('inference', 0.0)
    postprocess_ms = speed.get('postprocess', 0.0)
    
    total_time_ms = preprocess_ms + inference_ms + postprocess_ms
    fps = 1000 / total_time_ms if total_time_ms > 0 else 0.0
    
    # 4. Print statistics table for report submission
    print("\n" + "★"*60)
    print(" EVALUATION METRICS".center(60))
    print("★"*60)
    print(f"  1. Precision (Precision): {mean_precision:.4f}  ({mean_precision*100:.2f}%)")
    print(f"  2. Recall    (Recall):    {mean_recall:.4f}  ({mean_recall*100:.2f}%)")
    print(f"  3. F1-Score  (F1 Score):  {f1_score:.4f}  ({f1_score*100:.2f}%)")
    print("-" * 60)
    print(f"  4. mAP@50    (IoU Threshold 50):  {metrics.box.map50:.4f}")
    print(f"  5. mAP@50-95 (Strict threshold): {metrics.box.map:.4f}")
    print("-" * 60)
    print(f"  6. Inference Time (Inference):   {inference_ms:.2f} ms/image")
    print(f"  7. Frame Rate (FPS):     {fps:.1f} FPS")
    print("★"*60)
    
    print("\n[*] Detailed F1 scores for each object:")
    for i, class_name in enumerate(cfg.class_names):
        p_cls = p_array[i] if i < len(p_array) else 0.0
        r_cls = r_array[i] if i < len(r_array) else 0.0
        f1_cls = 2 * (p_cls * r_cls) / (p_cls + r_cls + 1e-6)
        print(f"    - {class_name:12}: F1 = {f1_cls:.4f}")

def main():
    cfg = RTDETRConfig()
    
    # 1. Prepare YAML file
    generate_yaml(cfg)
    
    # 2. CHECK ONLY_TEST FLAG
    if not cfg.only_test:
        print("\n" + "="*50)
        print(" TRAINING MODEL")
        print("="*50)
        
        model = RTDETR(cfg.model_name)
        model.train(
            data=cfg.data_yaml_path,
            epochs=cfg.epochs,
            batch=cfg.batch_size,
            imgsz=cfg.imgsz,
            device=cfg.device,
            optimizer=cfg.optimizer,
            lr0=cfg.learning_rate,
            patience=cfg.patience,
            mosaic=cfg.mosaic,
            close_mosaic=cfg.close_mosaic,
            mixup=cfg.mixup,
            fliplr=cfg.fliplr,
            project=cfg.project_path,
            name=cfg.run_name,
            exist_ok=True,
            verbose=True
        )

    # 3. PHASE 2: RUN TEST FUNCTION
    run_test(cfg, weights_path=cfg.best_weight_path)


if __name__ == "__main__":
    main()