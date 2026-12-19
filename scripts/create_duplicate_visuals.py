
from pathlib import Path
import cv2
import numpy as np

BASE = Path("dataset/BCCD_Dataset/BCCD/JPEGImages")
OUT = Path("preview")

IMAGE_A = BASE / "BloodImage_00037.jpg"
IMAGE_B = BASE / "BloodImage_00038.jpg"


def main():
    OUT.mkdir(exist_ok=True)

    img_a = cv2.imread(str(IMAGE_A))
    img_b = cv2.imread(str(IMAGE_B))

    if img_a is None or img_b is None:
        raise FileNotFoundError("Could not read one or both images.")

    height, width = img_a.shape[:2]

    if img_b.shape[:2] != (height, width):
        img_b = cv2.resize(img_b, (width, height))

    gray_a = cv2.cvtColor(img_a, cv2.COLOR_BGR2GRAY)
    gray_b = cv2.cvtColor(img_b, cv2.COLOR_BGR2GRAY)

    detector = cv2.ORB_create(nfeatures=1500)
    kp_a, des_a = detector.detectAndCompute(gray_a, None)
    kp_b, des_b = detector.detectAndCompute(gray_b, None)

    if des_a is None or des_b is None:
        raise RuntimeError("Insufficient image features.")

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    pairs = matcher.knnMatch(des_a, des_b, k=2)
    good = [m for m, n in pairs if m.distance < 0.75 * n.distance]

    if len(good) < 4:
        raise RuntimeError("Insufficient feature matches.")

    points_a = np.float32(
        [kp_a[m.queryIdx].pt for m in good]
    )
    points_b = np.float32(
        [kp_b[m.trainIdx].pt for m in good]
    )

    matrix, mask = cv2.findHomography(
        points_b, points_a, cv2.RANSAC, 5.0
    )

    if matrix is None or mask is None:
        raise RuntimeError("Homography estimation failed.")

    inliers = int(mask.sum())
    print("Good matches:", len(good))
    print("Homography inliers:", inliers)
    print("Inlier ratio:", round(inliers / len(good), 4))

    aligned_b = cv2.warpPerspective(
        img_b, matrix, (width, height)
    )

    valid = cv2.warpPerspective(
        np.ones((height, width), dtype=np.uint8),
        matrix,
        (width, height)
    )

    overlay = cv2.addWeighted(img_a, 0.5, aligned_b, 0.5, 0)

    # Keep only valid overlapping pixels in the difference image.
    difference = cv2.absdiff(img_a, aligned_b)
    difference[valid == 0] = 0

    overlay[valid == 0] = img_a[valid == 0]

    overlay_path = OUT / "near_duplicate_overlay_v2.jpg"
    difference_path = OUT / "near_duplicate_difference_v2.jpg"
    aligned_path = OUT / "near_duplicate_aligned_v2.jpg"

    cv2.imwrite(str(overlay_path), overlay)
    cv2.imwrite(str(difference_path), difference)
    cv2.imwrite(str(aligned_path), aligned_b)

    print("Overlay saved:", overlay_path)
    print("Difference saved:", difference_path)
    print("Aligned image saved:", aligned_path)
    print("Valid overlap pixels:", int(valid.sum()))


if __name__ == "__main__":
    main()
