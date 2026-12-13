
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

BASE = Path("dataset/BCCD_Dataset/BCCD")
IMAGE_PATH = BASE / "JPEGImages" / "BloodImage_00133.jpg"
XML_PATH = BASE / "Annotations" / "BloodImage_00133.xml"

OUTPUT_DIR = Path("preview")
OUTPUT_DIR.mkdir(exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "BloodImage_00133_annotated.jpg"

# Open original image
image = Image.open(IMAGE_PATH).convert("RGB")
draw = ImageDraw.Draw(image)

# Class colours
colors = {
    "RBC": "red",
    "WBC": "blue",
    "Platelets": "yellow"
}

# Read XML annotations
tree = ET.parse(XML_PATH)
root = tree.getroot()

box_count = 0

for obj in root.findall("object"):
    class_name = obj.findtext("name", default="Unknown")
    box = obj.find("bndbox")

    if box is None:
        continue

    xmin = int(float(box.findtext("xmin")))
    ymin = int(float(box.findtext("ymin")))
    xmax = int(float(box.findtext("xmax")))
    ymax = int(float(box.findtext("ymax")))

    color = colors.get(class_name, "green")

    # Draw bounding box
    draw.rectangle(
        (xmin, ymin, xmax, ymax),
        outline=color,
        width=3
    )

    # Draw class label
    draw.text(
        (xmin, max(0, ymin - 15)),
        class_name,
        fill=color
    )

    box_count += 1

# Save annotated image
image.save(OUTPUT_PATH, quality=95)

print("Image:", IMAGE_PATH.name)
print("Annotations drawn:", box_count)
print("Saved at:", OUTPUT_PATH)
