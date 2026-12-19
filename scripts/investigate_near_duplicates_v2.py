
from pathlib import Path
from itertools import combinations
from collections import defaultdict
import xml.etree.ElementTree as ET

import cv2
import numpy as np
import imagehash
from PIL import Image
from skimage.metrics import structural_similarity

BASE = Path("dataset/BCCD_Dataset/BCCD")
IMAGE_DIR = BASE / "JPEGImages"
XML_DIR = BASE / "Annotations"
SPLIT_DIR = BASE / "ImageSets" / "Main"
REPORT = Path("results/near_duplicate_investigation_v2.txt")

THRESHOLD = 5


def load_split_map():
    result = {}
    for split in ["train", "val", "test"]:
        path = SPLIT_DIR / f"{split}.txt"
        if path.exists():
            for stem in path.read_text().split():
                result[stem] = split
    return result


def load_boxes(stem):
    root = ET.parse(XML_DIR / f"{stem}.xml").getroot()
    boxes = []

    for obj in root.findall("object"):
        name = obj.findtext("name", "UNKNOWN")
        box = obj.find("bndbox")
        if box is None:
            continue

        try:
            coords = [
                float(box.findtext("xmin")),
                float(box.findtext("ymin")),
                float(box.findtext("xmax")),
                float(box.findtext("ymax")),
            ]
        except (TypeError, ValueError):
            continue

        if coords[0] < coords[2] and coords[1] < coords[3]:
            boxes.append((name, coords))

    return boxes


def box_iou(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b

    ix1 = max(ax1, bx1)
    iy1 = max(ay1, by1)
    ix2 = min(ax2, bx2)
    iy2 = min(ay2, by2)

    intersection = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    area_a = (ax2 - ax1) * (ay2 - ay1)
    area_b = (bx2 - bx1) * (by2 - by1)
    union = area_a + area_b - intersection

    return intersection / union if union > 0 else 0.0


def transform_box(box, matrix):
    x1, y1, x2, y2 = box

    corners = np.float32([
        [x1, y1],
        [x2, y1],
        [x2, y2],
        [x1, y2]
    ]).reshape(-1, 1, 2)

    transformed = cv2.perspectiveTransform(corners, matrix)
    points = transformed.reshape(-1, 2)

    if not np.isfinite(points).all():
        return None

    result = [
        float(points[:, 0].min()),
        float(points[:, 1].min()),
        float(points[:, 0].max()),
        float(points[:, 1].max())
    ]

    if result[0] >= result[2] or result[1] >= result[3]:
        return None

    return result


def aligned_annotation_iou(stem_a, stem_b, matrix):
    boxes_a = load_boxes(stem_a)
    boxes_b = load_boxes(stem_b)

    transformed_b = []

    for name, box in boxes_b:
        new_box = transform_box(box, matrix)
        if new_box is not None:
            transformed_b.append((name, new_box))

    results = {}

    classes = sorted(
        set(name for name, _ in boxes_a) |
        set(name for name, _ in transformed_b)
    )

    for class_name in classes:
        a = [box for name, box in boxes_a if name == class_name]
        b = [box for name, box in transformed_b if name == class_name]

        if not a or not b:
            results[class_name] = "no shared class boxes"
            continue

        scores = [
            max(box_iou(box_a, box_b) for box_b in b)
            for box_a in a
        ]

        results[class_name] = (
            f"A-to-aligned-B mean best IoU={np.mean(scores):.4f}; "
            f"A boxes={len(a)}; aligned B boxes={len(b)}"
        )

    return results


def aligned_image_metrics(path_a, path_b):
    img_a = cv2.imread(str(path_a), cv2.IMREAD_GRAYSCALE)
    img_b = cv2.imread(str(path_b), cv2.IMREAD_GRAYSCALE)

    if img_a is None or img_b is None:
        raise ValueError("Could not read image.")

    if img_a.shape != img_b.shape:
        img_b = cv2.resize(
            img_b, (img_a.shape[1], img_a.shape[0]),
            interpolation=cv2.INTER_AREA
        )

    detector = cv2.ORB_create(nfeatures=1500)
    kp_a, des_a = detector.detectAndCompute(img_a, None)
    kp_b, des_b = detector.detectAndCompute(img_b, None)

    if des_a is None or des_b is None:
        return None, "insufficient features"

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    pairs = matcher.knnMatch(des_a, des_b, k=2)
    good = [m for m, n in pairs if m.distance < 0.75 * n.distance]

    if len(good) < 4:
        return None, "insufficient matches"

    points_a = np.float32([kp_a[m.queryIdx].pt for m in good])
    points_b = np.float32([kp_b[m.trainIdx].pt for m in good])

    matrix, mask = cv2.findHomography(
        points_b, points_a, cv2.RANSAC, 5.0
    )

    if matrix is None or mask is None:
        return None, "homography failed"

    inlier_mask = mask.ravel().astype(bool)
    inlier_points = points_a[inlier_mask]
    inliers = int(inlier_mask.sum())
    ratio = inliers / len(good)

    height, width = img_a.shape
    hull_coverage = 0.0

    if len(inlier_points) >= 3:
        hull = cv2.convexHull(inlier_points)
        hull_area = cv2.contourArea(hull)
        hull_coverage = hull_area / (width * height)

    aligned = cv2.warpPerspective(img_b, matrix, (width, height))

    valid = cv2.warpPerspective(
        np.ones_like(img_b, dtype=np.uint8),
        matrix,
        (width, height)
    )

    # Erode mask to reduce artificial boundary effects.
    kernel = np.ones((11, 11), np.uint8)
    valid = cv2.erode(valid, kernel).astype(bool)

    if valid.sum() == 0:
        ssim_value = "no valid overlap"
    else:
        _, ssim_map = structural_similarity(
            img_a, aligned, full=True, data_range=255
        )
        ssim_value = f"{float(np.mean(ssim_map[valid])):.4f}"

    details = (
        f"inliers={inliers}/{len(good)}; "
        f"inlier_ratio={ratio:.4f}; "
        f"convex_hull_frame_coverage={hull_coverage:.4f}"
    )

    return matrix, details, ssim_value


def main():
    split_map = load_split_map()
    image_paths = sorted(IMAGE_DIR.glob("*.jpg"))

    hashes = {}
    for path in image_paths:
        with Image.open(path) as image:
            hashes[path.stem] = imagehash.phash(image)

    candidates = []
    total_pairs = 0

    for (stem_a, hash_a), (stem_b, hash_b) in combinations(
        hashes.items(), 2
    ):
        total_pairs += 1
        distance = hash_a - hash_b

        if distance <= THRESHOLD:
            candidates.append((stem_a, stem_b, distance))

    lines = [
        "========== NEAR-DUPLICATE INVESTIGATION V2 ==========",
        f"Images checked: {len(image_paths)}",
        f"Image pairs compared: {total_pairs}",
        f"pHash candidate threshold: <= {THRESHOLD}",
        f"Candidate pairs: {len(candidates)}",
        ""
    ]

    for stem_a, stem_b, distance in candidates:
        path_a = IMAGE_DIR / f"{stem_a}.jpg"
        path_b = IMAGE_DIR / f"{stem_b}.jpg"

        lines.append(f"PAIR: {stem_a} <-> {stem_b}")
        lines.append(f"pHash distance: {distance}")
        lines.append(
            f"Split membership: {split_map.get(stem_a, 'UNASSIGNED')} "
            f"<-> {split_map.get(stem_b, 'UNASSIGNED')}"
        )

        result = aligned_image_metrics(path_a, path_b)

        if len(result) == 3:
            matrix, details, ssim = result
        else:
            matrix, details = result
            ssim = "unavailable"

        lines.append(f"Homography: {details}")
        lines.append(f"Aligned SSIM: {ssim}")

        if matrix is not None:
            lines.append("Homography-aligned annotation comparison:")
            for class_name, value in aligned_annotation_iou(
                stem_a, stem_b, matrix
            ).items():
                lines.append(f"  {class_name}: {value}")
        else:
            lines.append("Annotation IoU: unavailable; no valid homography")

        lines.append("")

    lines.append(
        "NOTE: pHash candidates are not confirmed duplicates. "
        "Convex-hull coverage measures the area enclosed by inlier "
        "points as a fraction of image A. Annotation IoU is directional "
        "best-match after homography transformation, not one-to-one "
        "matching. This is a diagnostic, not a final duplicate verdict."
    )

    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")

    print("\n".join(lines))
    print(f"\nReport saved to: {REPORT}")


if __name__ == "__main__":
    main()
