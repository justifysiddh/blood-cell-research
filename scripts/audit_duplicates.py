
from pathlib import Path
from collections import defaultdict
import hashlib

BASE = Path("dataset/BCCD_Dataset/BCCD")
IMAGE_DIR = BASE / "JPEGImages"

hash_groups = defaultdict(list)

for image_path in sorted(IMAGE_DIR.glob("*.jpg")):
    sha256 = hashlib.sha256()

    with open(image_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    hash_groups[sha256.hexdigest()].append(image_path.name)

duplicates = [
    names for names in hash_groups.values()
    if len(names) > 1
]

print("========== DUPLICATE IMAGE AUDIT ==========")
print("Total images checked:", sum(len(v) for v in hash_groups.values()))
print("Unique SHA-256 hashes:", len(hash_groups))
print("Duplicate groups:", len(duplicates))

if duplicates:
    print("\nDuplicate image groups:")
    for group in duplicates:
        print(group)
else:
    print("\nNo exact duplicate images found.")

print("\nAudit finished.")
