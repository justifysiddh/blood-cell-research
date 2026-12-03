
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image

# Dataset folders
BASE = Path("dataset/BCCD_Dataset/BCCD")
IMAGE_DIR = BASE / "JPEGImages"
ANNOTATION_DIR = BASE / "Annotations"

# Audit counters
total_images = 0
total_boxes = 0
missing_images = []
missing_annotations = []
invalid_boxes = []
invalid_coordinates = []

# Check every XML annotation
for xml_path in sorted(ANNOTATION_DIR.glob("*.xml")):
    total_images += 1

    image_path = IMAGE_DIR / f"{xml_path.stem}.jpg"

    # Check matching image
    if not image_path.exists():
        missing_images.append(xml_path.name)
        continue

    # Read image dimensions
    with Image.open(image_path) as image:
        image_width, image_height = image.size

    # Parse XML
    root = ET.parse(xml_path).getroot()

    for obj in root.findall("object"):
        total_boxes += 1

        name = obj.findtext("name", "UNKNOWN")
        box = obj.find("bndbox")

        if box is None:
            invalid_boxes.append(
                f"{xml_path.name}: {name} has no bndbox"
            )
            continue

        try:
            xmin = float(box.findtext("xmin"))
            ymin = float(box.findtext("ymin"))
            xmax = float(box.findtext("xmax"))
            ymax = float(box.findtext("ymax"))
        except (TypeError, ValueError):
            invalid_boxes.append(
                f"{xml_path.name}: {name} has missing/non-numeric coordinates"
            )
            continue

        # Check box ordering
        if xmin >= xmax or ymin >= ymax:
            invalid_boxes.append(
                f"{xml_path.name}: {name} has invalid box ordering"
            )
            continue

        # Check image boundaries
        if (
            xmin < 0
            or ymin < 0
            or xmax > image_width
            or ymax > image_height
        ):
            invalid_coordinates.append(
                f"{xml_path.name}: {name} box is outside image boundaries"
            )

# Print audit results
print("========== BCCD ANNOTATION AUDIT ==========")
print("XML files checked:", total_images)
print("Bounding boxes checked:", total_boxes)
print("Images missing:", len(missing_images))
print("Invalid boxes:", len(invalid_boxes))
print("Boxes outside image boundaries:", len(invalid_coordinates))

if missing_images:
    print("\nMissing images:")
    for item in missing_images[:10]:
        print(item)

if invalid_boxes:
    print("\nInvalid boxes:")
    for item in invalid_boxes[:10]:
        print(item)

if invalid_coordinates:
    print("\nOut-of-bound boxes:")
    for item in invalid_coordinates[:10]:
        print(item)

print("\nAudit finished.")
