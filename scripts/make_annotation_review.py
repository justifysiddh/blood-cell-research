
from pathlib import Path
import random
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

BASE = Path("dataset/BCCD_Dataset/BCCD")
IMAGE_DIR = BASE / "JPEGImages"
ANNOTATION_DIR = BASE / "Annotations"
OUTPUT_DIR = Path("preview")

OUTPUT_DIR.mkdir(exist_ok=True)

# Fixed random sample: same 12 images every time
random.seed(42)

all_images = sorted(IMAGE_DIR.glob("*.jpg"))
selected_images = random.sample(all_images, 12)

thumb_width = 480
thumb_height = 360
label_height = 30

sheet = Image.new(
    "RGB",
    (thumb_width * 3, (thumb_height + label_height) * 4),
    "white"
)

draw_sheet = ImageDraw.Draw(sheet)

colors = {
    "RBC": "red",
    "WBC": "blue",
    "Platelets": "yellow"
}

for index, image_path in enumerate(selected_images):
    image = Image.open(image_path).convert("RGB")
    original_width, original_height = image.size

    xml_path = ANNOTATION_DIR / (image_path.stem + ".xml")

    tree = ET.parse(xml_path)
    root = tree.getroot()

    draw = ImageDraw.Draw(image)

    scale_x = thumb_width / original_width
    scale_y = thumb_height / original_height

    for obj in root.findall("object"):
        class_name = obj.findtext("name", default="Unknown")
        box = obj.find("bndbox")

        if box is None:
            continue

        xmin = float(box.findtext("xmin"))
        ymin = float(box.findtext("ymin"))
        xmax = float(box.findtext("xmax"))
        ymax = float(box.findtext("ymax"))

        coordinates = (
            xmin, ymin, xmax, ymax
        )

        draw.rectangle(
            coordinates,
            outline=colors.get(class_name, "green"),
            width=2
        )

    image.thumbnail((thumb_width, thumb_height))

    # Resize to a consistent display size
    image = image.resize((thumb_width, thumb_height))

    row = index // 3
    col = index % 3

    x = col * thumb_width
    y = row * (thumb_height + label_height)

    sheet.paste(image, (x, y + label_height))

    draw_sheet.text(
        (x + 5, y + 5),
        image_path.name,
        fill="black"
    )

output_path = OUTPUT_DIR / "annotation_review_sample.jpg"
sheet.save(output_path, quality=95)

print("Selected images:")
for image_path in selected_images:
    print(image_path.name)

print("\nContact sheet saved at:", output_path)
