
from pathlib import Path
import cv2
import numpy as np
from skimage.metrics import structural_similarity

BASE = Path("dataset/BCCD_Dataset/BCCD/JPEGImages")
OUT = Path("results")

IMAGE_A = BASE / "BloodImage_00037.jpg"
IMAGE_B = BASE / "BloodImage_00038.jpg"


def main():
    a = cv2.imread(str(IMAGE_A), cv2.IMREAD_GRAYSCALE)
    b = cv2.imread(str(IMAGE_B), cv2.IMREAD_GRAYSCALE)

    if a is None or b is None:
        raise FileNotFoundError("Could not read input images.")

    height, width = a.shape

    if b.shape != a.shape:
        b = cv2.resize(b, (width, height))

    detector = cv2.ORB_create(nfeatures=2000)
    kp_a, des_a = detector.detectAndCompute(a, None)
    kp_b, des_b = detector.detectAndCompute(b, None)

    if des_a is None or des_b is None:
        raise RuntimeError("Insufficient image features.")

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    pairs = matcher.knnMatch(des_a, des_b, k=2)
    good = [m for m, n in pairs if m.distance < 0.75 * n.distance]

    if len(good) < 6:
        raise RuntimeError("Insufficient feature matches.")

    points_a = np.float32(
        [kp_a[m.queryIdx].pt for m in good]
    )
    points_b = np.float32(
        [kp_b[m.trainIdx].pt for m in good]
    )

    matrix, mask = cv2.estimateAffinePartial2D(
        points_b,
        points_a,
        method=cv2.RANSAC,
        ransacReprojThreshold=5.0,
        maxIters=5000,
        confidence=0.99
    )

    if matrix is None or mask is None:
        raise RuntimeError("Affine estimation failed.")

    inliers = int(mask.sum())
    aligned = cv2.warpAffine(b, matrix, (width, height))

    valid = cv2.warpAffine(
        np.ones((height, width), dtype=np.uint8),
        matrix,
        (width, height)
    )

    valid = cv2.erode(
        valid, np.ones((11, 11), np.uint8)
    ).astype(bool)

    x = a[valid].astype(np.float64)
    y = aligned[valid].astype(np.float64)

    if len(x) < 100:
        raise RuntimeError("Insufficient valid overlapping pixels.")

    mae = float(np.mean(np.abs(x - y)))
    rmse = float(np.sqrt(np.mean((x - y) ** 2)))

    if np.std(x) == 0 or np.std(y) == 0:
        ncc = float("nan")
    else:
        ncc = float(np.corrcoef(x, y)[0, 1])

    _, ssim_map = structural_similarity(
        a, aligned, full=True, data_range=255
    )
    ssim = float(np.mean(ssim_map[valid]))

    overlap = float(valid.sum() / (height * width))

    report = [
        "AFFINE SIMILARITY INVESTIGATION",
        "Pair: BloodImage_00037 <-> BloodImage_00038",
        "Method: ORB + RANSAC affine partial transformation",
        f"Good matches: {len(good)}",
        f"Affine inliers: {inliers}/{len(good)}",
        f"Inlier ratio: {inliers / len(good):.4f}",
        f"Valid overlap fraction: {overlap:.4f}",
        f"NCC: {ncc:.4f}",
        f"MAE: {mae:.4f}",
        f"RMSE: {rmse:.4f}",
        f"Aligned SSIM: {ssim:.4f}",
        "",
        "NOTE: Metrics are calculated on the eroded valid overlap.",
        "These measurements are diagnostic and do not alone",
        "establish that the images are duplicates."
    ]

    OUT.mkdir(exist_ok=True)
    report_path = OUT / "affine_similarity_report.txt"
    report_path.write_text("\n".join(report), encoding="utf-8")

    print("\n".join(report))
    print("\nReport saved:", report_path)


if __name__ == "__main__":
    main()
