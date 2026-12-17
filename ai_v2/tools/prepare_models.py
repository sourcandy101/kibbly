"""Download and load the recognition models once, so the first test on a new PC does not wait.

Run by kibbly_demo.bat during setup. Needs internet the first time (about 1.3 GB).
"""

import pathlib

from common import DEFAULT_GALLERY, load_models


def main():
    from kibbly_ai.config import load_settings
    pathlib.Path(load_settings().yolo_weights).parent.mkdir(parents=True, exist_ok=True)
    print("Downloading and loading the models (about 1.3 GB the first time, then nothing)...")
    load_models()
    print("Models ready.")
    if (DEFAULT_GALLERY / "gallery.json").exists():
        print(f"Recorded dogs found in {DEFAULT_GALLERY}")
    else:
        print(f"No recorded dogs yet in {DEFAULT_GALLERY}: record some with the menu (4).")


if __name__ == "__main__":
    main()
