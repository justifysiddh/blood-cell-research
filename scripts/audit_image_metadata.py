
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image

BASE = Path("dataset/BCCD_Dataset/BCCD")
IMAGE_DIR = BASE / "JPEGImages"
ANNOTATION_DIR = BASE / "Annotations"

checked = 0
mismatches = []
missing_metadata = []

for xml_path in sorted(ANNOTATION_DIR.glob("*.xml")):
    image_path = IMAGE_DIR / f"{xml_path.stem}.jpg"

    if not image_path.exists():
        continue

    root = ET.parse(xml_path).getroot()
    size = root.find("size")

    if size is None:
        missing_metadata.append(xml_path.name)
        continue

    try:
        xml_width = int(size.findtext("width"))
        xml_height = int(size.findtext("height"))

        with Image.open(image_path) as image:
            actual_width, actual_height = image.size

        checked += 1

        if (xml_width, xml_height) != (actual_width, actual_height):
            mismatches.append(
                f"{xml_path.name}: XML={xml_width}x{xml_height}, "
                f"Actual={actual_width}x{actual_height}"
            )

    except (TypeError, ValueError):
        missing_metadata.append(xml_path.name)

print("========== IMAGE METADATA AUDIT ==========")
print("Images checked:", checked)
print("Dimension mismatches:", len(mismatches))
print("Missing/invalid metadata:", len(missing_metadata))

if mismatches:
    print("\nDimension mismatches:")
    for item in mismatches[:20]:
        print(item)

if missing_metadata:
    print("\nMissing/invalid metadata:")
    for item in missing_metadata[:20]:
        print(item)

print("\nAudit finished.")
