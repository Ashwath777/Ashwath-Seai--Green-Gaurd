"""
Run this to set up Kaggle and download PlantVillage dataset.
  python scripts/setup_kaggle.py
"""
import os, sys, json, zipfile, pathlib, subprocess

print("="*55)
print("  PlantGuard — Kaggle Dataset Setup")
print("="*55)

KAGGLE_DIR  = pathlib.Path.home() / ".kaggle"
KAGGLE_JSON = KAGGLE_DIR / "kaggle.json"

print("\n[1] Checking kaggle.json...")
if KAGGLE_JSON.exists():
    data = json.loads(KAGGLE_JSON.read_text())
    print(f"    ✅ Found — username: {data.get('username')}")
else:
    print(f"    ❌ Not found at {KAGGLE_JSON}")
    print()
    print("    HOW TO GET YOUR KAGGLE API KEY:")
    print("    1. Go to https://www.kaggle.com and log in")
    print("    2. Click your avatar (top right) → Settings")
    print("    3. Scroll to API → click 'Create New Token'")
    print("    4. kaggle.json will download to your Downloads folder")
    print()
    u = input("    Enter Kaggle username (or press Enter to skip): ").strip()
    if u:
        k = input("    Enter Kaggle API key: ").strip()
        KAGGLE_DIR.mkdir(parents=True, exist_ok=True)
        KAGGLE_JSON.write_text(json.dumps({"username": u, "key": k}))
        os.chmod(KAGGLE_JSON, 0o600)
        print(f"    ✅ kaggle.json saved to {KAGGLE_JSON}")
    else:
        print("    Please create kaggle.json manually and re-run.")
        sys.exit(1)

print("\n[2] Installing kaggle CLI...")
subprocess.run([sys.executable, "-m", "pip", "install", "kaggle", "-q"])
print("    ✅ Done")

DATASET_DIR = pathlib.Path("dataset")
DATASET_DIR.mkdir(exist_ok=True)
ZIP = DATASET_DIR / "plantdisease.zip"

print("\n[3] Downloading PlantVillage dataset (~2.7 GB)...")
if ZIP.exists():
    print(f"    ✅ ZIP already exists ({ZIP.stat().st_size/1e9:.2f} GB) — skipping download")
else:
    subprocess.run([sys.executable, "-m", "kaggle", "datasets", "download",
                    "-d", "emmarex/plantdisease", "-p", str(DATASET_DIR), "--force"])
    print("    ✅ Download complete")

print("\n[4] Extracting...")
EXTRACT = DATASET_DIR / "PlantVillage"
if EXTRACT.exists() and len(list(EXTRACT.iterdir())) > 5:
    print(f"    ✅ Already extracted at {EXTRACT}")
else:
    with zipfile.ZipFile(ZIP) as z:
        z.extractall(DATASET_DIR)
    # find actual folder
    for item in sorted(DATASET_DIR.rglob("*")):
        if item.is_dir() and len(list(item.iterdir())) > 10 and item != EXTRACT:
            import shutil
            shutil.move(str(item), str(EXTRACT))
            break
    print(f"    ✅ Extracted to {EXTRACT}")

print("\n[5] Dataset summary...")
classes = sorted(d.name for d in EXTRACT.iterdir() if d.is_dir())
total = sum(len(list((EXTRACT/c).glob("*.*"))) for c in classes)
print(f"    Classes : {len(classes)}")
print(f"    Images  : {total:,}")

# Save class names
names_path = pathlib.Path("backend/models/class_names.txt")
names_path.parent.mkdir(parents=True, exist_ok=True)
names_path.write_text("\n".join(classes))
print(f"    ✅ Saved class names → {names_path}")

print("\n" + "="*55)
print("  DONE! Dataset ready at: dataset/PlantVillage/")
print("  Next: Open PlantDiseaseDetection.ipynb and train!")
print("="*55)
