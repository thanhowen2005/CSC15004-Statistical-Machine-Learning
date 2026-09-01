from __future__ import annotations

from typing import Any

from app.core.ppe import LABEL_ALIASES, MIN_APPROVAL_SCORE, MIN_CONFIDENCE, REQUIRED_ITEMS


def normalize_label(label: str) -> str:
    return LABEL_ALIASES.get(label.strip().lower(), label)


def meets_confidence_threshold(confidence: Any) -> bool:
    return round(float(confidence or 0) * 100) >= round(MIN_CONFIDENCE * 100)


def analyze_ppe(detections: list[dict[str, Any]]) -> dict[str, Any]:
    detected_items = sorted(
        {
            normalize_label(item["label"])
            for item in detections
            if meets_confidence_threshold(item.get("confidence", 0))
        }
    )
    missing = [item for item in REQUIRED_ITEMS if item not in detected_items]
    found_required = [item for item in REQUIRED_ITEMS if item in detected_items]
    score = round((len(found_required) / len(REQUIRED_ITEMS)) * 100)
    passed = score >= MIN_APPROVAL_SCORE

    return {
        "requiredItems": REQUIRED_ITEMS,
        "detectedItems": detected_items,
        "missing": missing,
        "minConfidence": MIN_CONFIDENCE,
        "score": score,
        "pass": passed,
        "prediction": "Approved - allowed" if passed else "Missing PPE - warning required",
    }
