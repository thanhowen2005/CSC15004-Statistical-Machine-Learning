import os
import time
import torch
import torchvision
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from torchvision.models.detection import FasterRCNN_ResNet50_FPN_V2_Weights
from torch.utils.data import Dataset, DataLoader
from PIL import Image
from torchvision import transforms
from pycocotools.coco import COCO
from torchmetrics.detection.mean_ap import MeanAveragePrecision
import csv

# Import configuration file
from config import FasterRCNNConfig

# ==========================================
# 1. CLASS DATASET (PYCOCOTOOLS)
# ==========================================
class MedicalCocoDataset(Dataset):
    def __init__(self, img_dir, json_path):
        self.img_dir = img_dir
        self.coco = COCO(json_path)
        self.img_ids = list(self.coco.imgs.keys())
        self.transforms = transforms.Compose([transforms.ToTensor()])

    def __getitem__(self, idx):
        img_id = self.img_ids[idx]
        img_info = self.coco.loadImgs(img_id)[0]
        img_path = os.path.join(self.img_dir, img_info['file_name'])

        img = Image.open(img_path).convert("RGB")
        img_tensor = self.transforms(img)

        ann_ids = self.coco.getAnnIds(imgIds=img_id)
        anns = self.coco.loadAnns(ann_ids)

        boxes, labels = [], []
        for ann in anns:
            x, y, w, h = ann['bbox']
            boxes.append([x, y, x + w, y + h])
            # Assuming the JSON file is numbered from 1. If the JSON is numbered from 0, change to ann['category_id'] + 1
            labels.append(ann['category_id']) 

        if len(boxes) > 0:
            boxes = torch.as_tensor(boxes, dtype=torch.float32)
            labels = torch.as_tensor(labels, dtype=torch.int64)
        else:
            boxes = torch.empty((0, 4), dtype=torch.float32)
            labels = torch.empty((0,), dtype=torch.int64)

        target = {"boxes": boxes, "labels": labels, "image_id": torch.tensor([img_id])}
        return img_tensor, target

    def __len__(self):
        return len(self.img_ids)

def collate_fn(batch):
    return tuple(zip(*batch))

# ==========================================
# 2. INITIALIZE MODEL (HARDCODED PRETRAINED)
# ==========================================
def get_model(num_classes):
    print("[*] Loading Pretrained Weights: FasterRCNN_ResNet50_FPN_V2_Weights.DEFAULT")
    weights = FasterRCNN_ResNet50_FPN_V2_Weights.DEFAULT
    model = torchvision.models.detection.fasterrcnn_resnet50_fpn_v2(weights=weights)
    in_features = model.roi_heads.box_predictor.cls_score.in_features
    model.roi_heads.box_predictor = FastRCNNPredictor(in_features, num_classes)
    return model

# 3. EVALUATION FUNCTION (INTEGRATED GREEDY GLOBAL MATCHING)
# ==========================================
def run_test(cfg: FasterRCNNConfig, weights_path: str, test_loader):
    print("\n" + "="*60)
    print(" EVALUATING FASTER R-CNN MODEL ON TEST SET")
    print("="*60)
    
    if not os.path.exists(weights_path):
        print(f"[ERROR] Weight file not found: {weights_path}")
        return

    device = torch.device(cfg.device if torch.cuda.is_available() else "cpu")
    model = get_model(cfg.num_classes).to(device)
    model.load_state_dict(torch.load(weights_path, map_location=device))
    model.eval()

    # Standard mAP calculation library
    metric = MeanAveragePrecision(box_format='xyxy', class_metrics=True)
    
    total_infer_time = 0.0
    total_images = 0

    # Initialize True Positive, False Positive, False Negative counters
    tp = {i: 0 for i in range(1, cfg.num_classes)}
    fp = {i: 0 for i in range(1, cfg.num_classes)}
    fn = {i: 0 for i in range(1, cfg.num_classes)}
    
    CONF_THRESH = 0.5 # Confidence threshold
    IOU_THRESH = 0.5  # Matching threshold (IoU)

    print("[*] Scanning Test set (Measuring mAP, P, R, F1, FPS)...")
    with torch.no_grad():
        for images, targets in test_loader:
            images = list(img.to(device) for img in images)
            
            # --- MEASURE INFERENCE TIME ---
            start_time = time.time()
            preds = model(images)
            if device.type == 'cuda': torch.cuda.synchronize() # Wait for GPU synchronization
            end_time = time.time()
            
            total_infer_time += (end_time - start_time)
            total_images += len(images)
            
            # --- PASS TO TORCHMETRICS TO CALCULATE mAP ---
            formatted_targets = [{'boxes': t['boxes'].to(device), 'labels': t['labels'].to(device)} for t in targets]
            metric.update(preds, formatted_targets)
            
            # --- MANUALLY CALCULATE P, R, F1 (GREEDY GLOBAL MATCHING) ---
            for pred, target in zip(preds, formatted_targets):
                p_boxes = pred['boxes'].cpu()
                p_scores = pred['scores'].cpu()
                p_labels = pred['labels'].cpu()
                
                t_boxes = target['boxes'].cpu()
                t_labels = target['labels'].cpu()
                
                # Remove predictions with low Confidence
                keep = p_scores >= CONF_THRESH
                p_boxes = p_boxes[keep]
                p_labels = p_labels[keep]
                
                for cls_id in range(1, cfg.num_classes):
                    cls_p_boxes = p_boxes[p_labels == cls_id]
                    cls_t_boxes = t_boxes[t_labels == cls_id]
                    
                    if len(cls_p_boxes) == 0:
                        fn[cls_id] += len(cls_t_boxes)
                        continue
                    if len(cls_t_boxes) == 0:
                        fp[cls_id] += len(cls_p_boxes)
                        continue
                        
                    # Calculate IoU matrix between Ground Truth Bounding Boxes and predicted Bounding Boxes
                    ious = torchvision.ops.box_iou(cls_t_boxes, cls_p_boxes) # Shape: [num_gt, num_pred]
                    matched_gt = set()
                    matched_pred = set()
                    
                    # START: GREEDY GLOBAL MATCHING
                    num_gt, num_pred = ious.shape
                    flat_ious = ious.flatten()
                    # Sort IoU from highest to lowest
                    sorted_indices = torch.argsort(flat_ious, descending=True)
                    
                    for idx in sorted_indices:
                        iou_val = flat_ious[idx].item()
                        
                        # Early pruning: If the highest IoU is already below the threshold, stop immediately
                        if iou_val < IOU_THRESH:
                            break 
                            
                        # Convert 1D index back to 2D coordinates (gt_idx, pred_idx)
                        gt_idx = (idx // num_pred).item()
                        pred_idx = (idx % num_pred).item()
                        
                        # Match if both GT and Prediction have not been "claimed" by anyone
                        if gt_idx not in matched_gt and pred_idx not in matched_pred:
                            matched_gt.add(gt_idx)
                            matched_pred.add(pred_idx)
                    # END: GREEDY GLOBAL MATCHING
                            
                    # Update TP, FN, FP
                    tp[cls_id] += len(matched_gt)
                    fn[cls_id] += len(cls_t_boxes) - len(matched_gt)
                    fp[cls_id] += len(cls_p_boxes) - len(matched_pred)
            
    # Get mAP results from TorchMetrics
    result = metric.compute()
    
    # Calculate average P, R, F1 (Macro-average)
    mean_p, mean_r, mean_f1 = 0.0, 0.0, 0.0
    f1_per_class = {}
    valid_classes = 0
    
    for cls_id in range(1, cfg.num_classes):
        # 1e-6 to avoid division by 0 (ZeroDivisionError)
        p = tp[cls_id] / (tp[cls_id] + fp[cls_id] + 1e-6)
        r = tp[cls_id] / (tp[cls_id] + fn[cls_id] + 1e-6)
        f1 = 2 * p * r / (p + r + 1e-6)
        
        f1_per_class[cls_id] = f1
        mean_p += p
        mean_r += r
        mean_f1 += f1
        valid_classes += 1
        
    mean_p /= valid_classes
    mean_r /= valid_classes
    mean_f1 /= valid_classes

    # Calculate Speed (FPS)
    avg_infer_time_ms = (total_infer_time / total_images) * 1000
    fps = 1000 / avg_infer_time_ms if avg_infer_time_ms > 0 else 0.0
    
    # --- PRINT STATISTICS TABLE ---
    print("\n" + "★"*60)
    print(" EVALUATION METRICS STATISTICS TABLE (FASTER R-CNN)".center(60))
    print("★"*60)
    print(f"  1. Precision (Precision): {mean_p:.4f}  ({mean_p*100:.2f}%)")
    print(f"  2. Recall    (Recall):   {mean_r:.4f}  ({mean_r*100:.2f}%)")
    print(f"  3. F1-Score  (F1 Score):      {mean_f1:.4f}  ({mean_f1*100:.2f}%)")
    print("-" * 60)
    print(f"  4. mAP@50    (IoU Threshold 50):  {result['map_50'].item():.4f}")
    print(f"  5. mAP@50-95 (Strict threshold): {result['map'].item():.4f}")
    print("-" * 60)
    print(f"  6. Inference Time (Inference):   {avg_infer_time_ms:.2f} ms/image")
    print(f"  7. Frame Rate (FPS):     {fps:.1f} FPS")
    print("★"*60)
    
    print("\n[*] Detailed F1 scores for each object:")
    for cls_id in range(1, cfg.num_classes):
        cls_name = cfg.class_names[cls_id] if cls_id < len(cfg.class_names) else f"Class {cls_id}"
        print(f"    - {cls_name:12}: F1 = {f1_per_class[cls_id]:.4f}")

# ==========================================
# 4. MAIN FUNCTION (TRAIN + VAL + EARLY STOPPING)
# ==========================================
def main():
    cfg = FasterRCNNConfig()
    device = torch.device(cfg.device if torch.cuda.is_available() else "cpu")
    
    weights_dir = os.path.dirname(cfg.best_weight_path)
    os.makedirs(weights_dir, exist_ok=True)

    test_dataset = MedicalCocoDataset(cfg.test_img_dir, cfg.test_json)
    test_loader = DataLoader(test_dataset, batch_size=cfg.batch_size, shuffle=False, collate_fn=collate_fn, num_workers=2, pin_memory=True)

    if not cfg.only_test:
        print(f"\n{'='*50}\n STARTING FASTER R-CNN TRAINING\n{'='*50}")
        
        # 1. Prepare DataLoader
        train_dataset = MedicalCocoDataset(cfg.train_img_dir, cfg.train_json)
        train_loader = DataLoader(train_dataset, batch_size=cfg.batch_size, shuffle=True, collate_fn=collate_fn, num_workers=2, pin_memory=True)
        
        val_dataset = MedicalCocoDataset(cfg.val_img_dir, cfg.val_json)
        val_loader = DataLoader(val_dataset, batch_size=cfg.batch_size, shuffle=False, collate_fn=collate_fn, num_workers=2, pin_memory=True)

        # 2. Initialize Model & Optimizer
        model = get_model(cfg.num_classes).to(device)
        optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=cfg.learning_rate, weight_decay=cfg.weight_decay)

        # 3. Early Stopping Management Variables
        best_map50_95 = 0.0
        epochs_no_improve = 0

        # 4. Array for storing history to export CSV and plot charts
        history_epochs = []
        history_map50 = []
        history_map50_95 = []

        for epoch in range(cfg.epochs):
            # ===== TRAINING =====
            model.train()
            total_loss = 0
            for images, targets in train_loader:
                images = list(img.to(device) for img in images)
                targets = [{k: v.to(device) for k, v in t.items()} for t in targets]
                
                loss_dict = model(images, targets)
                losses = sum(loss for loss in loss_dict.values())
                
                optimizer.zero_grad()
                losses.backward()
                optimizer.step()
                total_loss += losses.item()
                
            avg_train_loss = total_loss / len(train_loader)
            
            # ===== VALIDATION =====
            model.eval()
            val_metric = MeanAveragePrecision(box_format='xyxy', class_metrics=False)
            
            with torch.no_grad():
                for val_images, val_targets in val_loader:
                    val_images = list(img.to(device) for img in val_images)
                    preds = model(val_images)
                    formatted_val_targets = [{'boxes': t['boxes'].to(device), 'labels': t['labels'].to(device)} for t in val_targets]
                    val_metric.update(preds, formatted_val_targets)
            
            val_result = val_metric.compute()
            current_map50 = val_result['map_50'].item()
            
            # Get additional mAP@50-95 (In the library it is named 'map')
            current_map50_95 = val_result['map'].item()
            
            # Store data in history arrays
            history_epochs.append(epoch + 1)
            history_map50.append(current_map50)
            history_map50_95.append(current_map50_95)
            
            print(f"Epoch [{epoch+1:03d}/{cfg.epochs:03d}] - Loss: {avg_train_loss:.4f} | mAP@50: {current_map50:.4f} | mAP@50-95: {current_map50_95:.4f}", end="")

            # ===== EARLY STOPPING LOGIC =====
            if current_map50_95 > best_map50_95:
                best_map50_95 = current_map50_95
                torch.save(model.state_dict(), cfg.best_weight_path)
                epochs_no_improve = 0
                print(f" --> [NEW SAVE] mAP@50-95 increased to {best_map50_95:.4f}")
            else:
                epochs_no_improve += 1
                print(f" --> [Patience {epochs_no_improve}/{cfg.patience}]")
                
            if epochs_no_improve >= cfg.patience:
                print(f"\n[!] Early Stopping at Epoch {epoch+1} because mAP@50-95 did not improve for {cfg.patience} consecutive epochs.")
                break

        # ===== EXPORT TRAINING HISTORY TO CSV FILE =====
        csv_filename = "faster_rcnn_results.csv"
        with open(csv_filename, mode='w', newline='') as file:
            writer = csv.writer(file)
            # Write header (exactly the same format as Ultralytics for reusing plotting code)
            writer.writerow(['epoch', 'metrics/mAP50(B)', 'metrics/mAP50-95(B)'])
            # Write data for each epoch
            for e, m50, m95 in zip(history_epochs, history_map50, history_map50_95):
                writer.writerow([e, m50, m95])
        print(f"\n[*] Exported training history file: {csv_filename}")
        
    # Run Test Phase at the end using best.pth weights
    run_test(cfg, cfg.best_weight_path, test_loader)

if __name__ == "__main__":
    main()