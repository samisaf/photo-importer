# Automated Photo Importer & DNG Converter

This Python script automates the workflow of importing photos from removable media (SD cards/Thumb drives) to a local computer. It scans for photos, organizes them by date and file type, and automatically integrates Adobe DNG Converter to handle RAW files.

## Features

* **Auto-Detection:** Scans all mounted removable drives for a `DCIM` folder.
* **Date Organization:** Sorts photos based on the **File Creation Date** (no external libraries required).
* **Smart Sorting:**
* **JPGs:** Copied to `Pictures\YYYY-MM-DD-JPG`.
* **RAWs:** Copied to `Pictures\YYYY-MM-DD-[EXT]` (e.g., NEF, CR2).
* **DNG Conversion:** Automatically converts imported RAW files to DNG format and saves them to `Pictures\YYYY-MM-DD-DNG`.
* **Incremental Backup:** Skips files that have already been imported to prevent duplicates.

## Prerequisites

1. **Python 3.x**: Ensure Python is installed on your system.
2. **Adobe DNG Converter**: This script relies on the free Adobe DNG Converter to handle RAW processing.
* [Download for Windows/Mac here](https://helpx.adobe.com/camera-raw/digital-negative.html).



## Configuration

Open the script (`photo_importer.py`) in a text editor and check the **Configuration Section** at the top:
```python
# 1. RAW formats to look for
RAW_EXTENSIONS = {'.ARW', '.CR2', '.NEF', '.ORF', '.RAF', '.DNG'}

# 2. Path to your installed Adobe DNG Converter
DNG_CONVERTER_PATH = r"C:\Program Files\Adobe\Adobe DNG Converter\Adobe DNG Converter.exe"

# 3. Destination folder
DESTINATION_ROOT = Path.home() / "Pictures/Photo-Importer"

```

*Note: If Adobe DNG Converter is installed in a custom location, you must update the `DNG_CONVERTER_PATH` variable.*

## Usage

1. Insert your thumb drive or SD card.
2. Run the script via terminal or command prompt: `python photo_importer.py`
3. The script will print its progress to the console.

# Automated Photo Importer & DNG Converter

This Python script automates the workflow of importing photos from removable media (SD cards/Thumb drives) to a local computer. It scans for photos, organizes them by date and file type, and automatically integrates Adobe DNG Converter to handle RAW files.

## Features

- **Auto-Detection:** Scans all mounted removable drives for a `DCIM` folder.
- **Date Organization:** Prefers EXIF when available for accurate photo dates; falls back to the filesystem modification date if EXIF is missing or Pillow isn't installed.
- **Smart Sorting:**
- **JPGs:** Copied to `Pictures\YYYY-MM-DD-JPG`.
- **RAWs:** Copied to `Pictures\YYYY-MM-DD-[EXT]` (e.g., NEF, CR2).
- **DNG Conversion:** Automatically converts imported RAW files to DNG format and saves them to `Pictures\YYYY-MM-DD-DNG`.
- **Incremental Backup:** Skips files that have already been imported to prevent duplicates.

## Prerequisites
1. **Python 3.x**: Ensure Python is installed on your system.
2. **Adobe DNG Converter**: This script relies on the free Adobe DNG Converter to handle RAW processing.
   * [Download for Windows/Mac here](https://helpx.adobe.com/camera-raw/digital-negative.html).
3. **Pillow** (optional but recommended): Install to enable EXIF date extraction for more accurate sorting. `pip install Pillow`

## Configuration
Open the script (`photo_importer.py`) in a text editor and check the **Configuration Section** at the top. Key settings include:

```python
# 1. RAW formats to look for
RAW_EXTENSIONS = {'.ARW', '.CR2', '.NEF', '.ORF', '.RAF', '.SR2', '.DNG', '.RW2'}

# 2. Path to your installed Adobe DNG Converter
DNG_CONVERTER_PATH = r"C:\Program Files\Adobe\Adobe DNG Converter\Adobe DNG Converter.exe"

# 3. Destination folder (default used by script)
DESTINATION_ROOT = Path.home() / "Pictures/ImportedPhotos"
```

*Note: If Adobe DNG Converter is installed in a custom location, update `DNG_CONVERTER_PATH`. To enable EXIF-based sorting, install `Pillow` as shown in Prerequisites.*

## Usage
1. Insert your thumb drive or SD card.
2. Run the script via terminal or command prompt: `python photo_importer.py`
3. The script will print its progress to the console and also save a timestamped log file to `DESTINATION_ROOT/logs` (for example: `Pictures/ImportedPhotos/logs/log-2026-01-08_12-34-56.txt`).

## Directory Structure Output

The script organizes your `Pictures` folder as follows:

```text
User/
└── Pictures/
    ├── 2023-10-27-JPG/
    │   ├── DSC001.JPG
    │   └── DSC002.JPG
    ├── 2023-10-27-NEF/       <-- Original RAW files
    │   ├── DSC003.NEF
    │   └── DSC004.NEF
    └── 2023-10-27-DNG/       <-- Converted DNG files
        ├── DSC003.dng
        └── DSC004.dng

```

## Troubleshooting

- **"Adobe DNG Converter not found"**: Ensure the path in the configuration section matches exactly where the `.exe` is located on your computer.
- **No Drives Found**: The script looks specifically for a `DCIM` folder on drives other than C:. Ensure your SD card has a standard camera directory structure.
- **Dates are wrong**: The script prefers EXIF data. If EXIF is absent or Pillow isn't installed, it falls back to the filesystem modification date. Copying files between drives can change filesystem timestamps; keep originals on the card until imported for best results.

## Logging

The script writes a timestamped log to `DESTINATION_ROOT/logs` each run while continuing to print to the console. Ensure the configured `DESTINATION_ROOT` path is writable.

## License
Apache License
