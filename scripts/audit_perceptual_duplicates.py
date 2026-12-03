
from pathlib import Path
from PIL import Image
import imagehash
from itertools import combinations

IMAGE_DIR = Path("dataset/BCCD_Dataset/BCCD/JPEGImages")

# Load perceptual hashes
hashes = {}

for image_path in sorted(IMAGE_DIR.glob("*.jpg")):
    with Image.open(image_path) as image:
        hashes[image_path.name] = imagehash.phash(image)

# Compare every image pair
similar_pairs = []

for (name1, hash1), (name2, hash2) in combinations(hashes.items(), 2):
    distance = hash1 - hash2

    # Candidate threshold, not proof of duplication
    if distance <= 5:
        similar_pairs.append((name1, name2, distance))

print("========== PERCEPTUAL HASH AUDIT ==========")
print("Images checked:", len(hashes))
print("Image pairs compared:", len(hashes) * (len(hashes) - 1) // 2)
print("Candidate similar pairs (pHash distance <= 5):", len(similar_pairs))

if similar_pairs:
    print("\nCandidate pairs:")
    for name1, name2, distance in similar_pairs:
        print(f"{name1} <-> {name2} | Distance: {distance}")
else:
    print("\nNo candidate pairs found at this threshold.")

print("\nAudit finished.")
