import pandas as pd
import json
import os
import shutil

# -------------------- CONFIGURATION --------------------
IMAGES_DIR = "images"
BACKUP_DIR = "backup_images"
DATASET_DIR = "datasets"
LABELS_DIR = os.path.join(DATASET_DIR, "labels")
JSON_FILE = os.path.join(DATASET_DIR, "annotations_labelstudio.json")
CSV_FILE = "label_annotation.csv"

# YOLO Class Mapping
CLASS_MAP = {
    "Bike": 0,
    "Car": 1,
    "Dog": 2,
    "Cat": 3,
    "Person": 4
}

# -----------------CREATING BACKUP FOLDER------------------
def backup_images():
    """Create backup_images folder and copy all images into it."""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    for image in os.listdir(IMAGES_DIR):
        src = os.path.join(IMAGES_DIR, image)
        dst = os.path.join(BACKUP_DIR, image)
        shutil.copy(src, dst)
    print("Step 1 Complete → Images backed up into backup_images/")

# -----------------CONVERTING JSON TO CSV------------------
def json_to_csv():
    """Read Label Studio JSON and convert annotations into a CSV."""
    with open(JSON_FILE) as file:
        json_data = json.load(file)

    records = []
    for task in json_data:
        # Extract original file name from Label Studio (after '-')
        image = task["file_upload"]
        image_name = image.split("-")[1]

        # Loop over all annotations in this task
        for ann in task["annotations"]:
            for res in ann["result"]:
                # Extract bounding box info (percentage values)
                x = round(res["value"]["x"], 2)
                y = round(res["value"]["y"], 2)
                width = round(res["value"]["width"], 2)
                height = round(res["value"]["height"], 2)
                label = res["value"]["rectanglelabels"][0]

                records.append([image_name, label, x, y, width, height])

    # Save to CSV
    df = pd.DataFrame(records, columns=["filename", "labels", "x", "y", "width", "height"])
    df.to_csv(CSV_FILE, index=False)
    print(f"Step 2 Complete → CSV saved as {CSV_FILE}")

# -----------------CONVERTING CSV TO YOLO------------------
def csv_to_yolo():
    """Convert CSV annotations into YOLO format text files."""
    df = pd.read_csv(CSV_FILE)
    os.makedirs(LABELS_DIR, exist_ok=True)

    # Group by filename → one .txt file per image
    for filename, group in df.groupby("filename"):
        txt_path = os.path.join(LABELS_DIR, filename.replace(".jpg", ".txt"))
        with open(txt_path, "w") as f:  # open once per file
            for _, row in group.iterrows():
                class_id = CLASS_MAP[row["labels"]]
                x_center = (row["x"] + row["width"] / 2) / 100
                y_center = (row["y"] + row["height"] / 2) / 100
                width = row["width"] / 100
                height = row["height"] / 100
                f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")

    print(f"Step 3 Complete → YOLO .txt labels saved in {LABELS_DIR}")

# --------------------VALIDATION --------------------
def validate_yolo():
    """Check that YOLO labels exist for every image and are valid."""
    valid_classes = set(CLASS_MAP.values())
    missing, empty, invalid = [], [], []

    for image in os.listdir(BACKUP_DIR):  # using backup to keep original filenames
        if image.endswith(".jpg"):
            label_file = os.path.join(LABELS_DIR, image.replace(".jpg", ".txt"))
            if not os.path.exists(label_file):
                missing.append(label_file)
                continue

            with open(label_file) as f:
                lines = f.readlines()
                if len(lines) == 0:
                    empty.append(label_file)
                    continue

                for line in lines:
                    parts = line.strip().split()
                    if int(parts[0]) not in valid_classes:
                        invalid.append(label_file)
                        break

    print("\nValidation Summary")
    print("-------------------")
    print("Missing:", missing)
    print("Empty:", empty)
    print("Invalid class IDs:", invalid)
    print("Validation Completed!")


# -------------------- MAIN PIPELINE --------------------
if __name__ == "__main__":
    backup_images()
    json_to_csv()
    csv_to_yolo()
    validate_yolo()