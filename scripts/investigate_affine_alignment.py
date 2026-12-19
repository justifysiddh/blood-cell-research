
from pathlib import Path
import cv2
import numpy as np
from skimage.metrics import structural_similarity

BASE = Path("dataset/BCCD_Dataset/BCCD/JPEGImages")
OUT = Path("preview")

IMAGE_A = BASE / "BloodImage_00037.jpg"
IMAGE_B = BASE / "BloodImage_00038.jpg"


def main():
    OUT.mkdir(exist_ok=True)

    a = cv2.imread(str(IMAGE_A))
    b = cv2.imread(str(IMAGE_B))

    if a is None or b is None:
        raise FileNotFoundError("Could not read input images.")

    height, width = a.shape[:2]

    if b.shape[:2] != (height, width):
        b = cv2.resize(b, (width, height))

    gray_a = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    gray_b = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)

    detector = cv2.ORB_create(nfeatures=2000)
    kp_a, des_a = detector.detectAndCompute(gray_a, None)
    kp_b, des_b = detector.detectAndCompute(gray_b, None)

    if des_a is None or des_b is None:
        raise RuntimeError("Insufficient image features.")

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    pairs = matcher.knnMatch(des_a, des_b, k=2)

    good = [m for m, n in pairs if m.distance < 0.75 * n.distance]

    print("Good matches:", len(good))

    if len(good) < 6:
        raise RuntimeError("Not enough matches for affine estimation.")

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
    ratio = inliers / len(good)

    print("Affine inliers:", inliers, "/", len(good))
    print("Inlier ratio:", round(ratio, 4))
    print("Affine matrix:")
    print(matrix)

    aligned = cv2.warpAffine(
        b, matrix, (width, height)
    )

    valid = cv2.warpAffine(
        np.ones((height, width), dtype=np.uint8),
        matrix,
        (width, height)
    )

    overlay = cv2.addWeighted(a, 0.5, aligned, 0.5, 0)

    difference = cv2.absdiff(a, aligned)
    difference[valid == 0] = 0

    overlay[valid == 0] = a[valid == 0]

    valid_eroded = cv2.erode(
        valid, np.ones((11, 11), np.uint8)
    ).astype(bool)

    if valid_eroded.sum() > 0:
        _, ssim_map = structural_similarity(
            gray_a,
            cv2.cvtColor(aligned, cv2.COLOR_BGR2GRAY),
            full=True,
            data_range=255
        )
        ssim = float(np.mean(ssim_map[valid_eroded]))
        print("Affine aligned SSIM:", round(ssim, 4))
    else:
        print("SSIM unavailable: no valid overlap.")

    print("Valid overlap pixels:", int(valid.sum()))

    cv2.imwrite(str(OUT / "affine_overlay.jpg"), overlay)
    cv2.imwrite(str(OUT / "affine_difference.jpg"), difference)
    cv2.imwrite(str(OUT / "affine_aligned.jpg"), aligned)

    print("Saved affine_overlay.jpg")
    print("Saved affine_difference.jpg")
    print("Saved affine_aligned.jpg")


if __name__ == "__main__":
    main()
