from __future__ import annotations


REQUIRED_ITEMS = [
    "Coverall",
    "Face_Shield",
    "Gloves",
    "Goggles",
    "Mask",
]

MIN_CONFIDENCE = 0.60
MIN_APPROVAL_SCORE = 60

LABEL_ALIASES = {
    "coverall": "Coverall",
    "face_shield": "Face_Shield",
    "face shield": "Face_Shield",
    "faceshield": "Face_Shield",
    "glove": "Gloves",
    "gloves": "Gloves",
    "goggles": "Goggles",
    "mask": "Mask",
    "medical mask": "Mask",
}
