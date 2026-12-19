
from pathlib import Path
import xml.etree.ElementTree as ET
from collections import Counter
from PIL import Image

BASE = Path("dataset/BCCD_Dataset/BCCD")
IMAGE_DIR = BASE / "JPEGImages"
ANNOTATION_DIR = BASE / "Annotations"
SPLIT_DIR = BASE / "ImageSets" / "Main"
REPORT_DIR = Path("results")
REPORT_DIR.mkdir(exist_ok=True)

# Read train, validation and test membership
split_map = {}

for split in ["train", "val", "test"]:
    split_file = SPLIT_DIR / f"{split}.txt"
    if split_file.exists():
        for stem in split_file.read_text().split():
            split_map[stem] = split

total_xml = 0
total_boxes = 0
class_counts = Counter()
split_counts = Counter()
invalid_boxes = []
out_of_bounds = []
missing_images = []
parse_errors = []

for xml_path in sorted(ANNOTATION_DIR.glob("*.xml")):
    total_xml += 1
    split = split_map.get(xml_path.stem, "UNASSIGNED")
    image_path = IMAGE_DIR / f"{xml_path.stem}.jpg"

    if not image_path.exists():
        missing_images.append(xml_path.name)
        image_size = None
    else:
        with Image.open(image_path) as img:
            image_size = img.size

    try:
        root = ET.parse(xml_path).getroot()
    except ET.ParseError as error:
        parse_errors.append(f"{xml_path.name}: {error}")
        continue

    for obj_index, obj in enumerate(root.findall("object"), start=1):
        total_boxes += 1
        name = obj.findtext("name", "UNKNOWN").strip()
        class_counts[name] += 1
        split_counts[split] += 1

        box = obj.find("bndbox")

        if box is None:
            invalid_boxes.append(
                f"{xml_path.name} | object {obj_index} | "
                f"class={name} | split={split} | missing bndbox"
            )
            continue

        try:
            xmin = float(box.findtext("xmin"))
            ymin = float(box.findtext("ymin"))
            xmax = float(box.findtext("xmax"))
            ymax = float(box.findtext("ymax"))
        except (TypeError, ValueError):
            invalid_boxes.append(
                f"{xml_path.name} | object {obj_index} | "
                f"class={name} | split={split} | non-numeric coordinates"
            )
            continue

        if xmin >= xmax or ymin >= ymax:
            invalid_boxes.append(
                f"{xml_path.name} | object {obj_index} | "
                f"class={name} | split={split} | "
                f"coords=({xmin}, {ymin}, {xmax}, {ymax})"
            )
            continue

        if image_size is not None:
            width, height = image_size
            if (
                xmin < 0 or ymin < 0
                or xmax > width or ymax > height
            ):
                out_of_bounds.append(
                    f"{xml_path.name} | object {obj_index} | "
                    f"class={name} | split={split} | "
                    f"coords=({xmin}, {ymin}, {xmax}, {ymax}) | "
                    f"image_size=({width}, {height})"
                )

# Build report
report = []
report.append("========== BCCD EXHAUSTIVE ANNOTATION AUDIT ==========")
report.append(f"XML files checked: {total_xml}")
report.append(f"Bounding boxes checked: {total_boxes}")
report.append(f"Invalid boxes: {len(invalid_boxes)}")
report.append(f"Out-of-bound boxes: {len(out_of_bounds)}")
report.append(f"Missing images: {len(missing_images)}")
report.append(f"XML parse errors: {len(parse_errors)}")

report.append("\nCLASS COUNTS:")
for name, count in sorted(class_counts.items()):
    report.append(f"{name}: {count}")

report.append("\nBOX COUNTS BY SPLIT:")
for name in ["train", "val", "test", "UNASSIGNED"]:
    report.append(f"{name}: {split_counts[name]}")

report.append("\nINVALID BOX DETAILS:")
report.extend(invalid_boxes or ["None"])

report.append("\nOUT-OF-BOUND BOX DETAILS:")
report.extend(out_of_bounds or ["None"])

report.append("\nMISSING IMAGE DETAILS:")
report.extend(missing_images or ["None"])

report.append("\nXML PARSE ERRORS:")
report.extend(parse_errors or ["None"])

report.append("\nAudit finished. Original XML files were not modified.")

report_path = REPORT_DIR / "annotation_audit_v1.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

print("\n".join(report))
print(f"\nReport saved to: {report_path}")
