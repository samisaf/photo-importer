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
2. Run the script via terminal or command prompt:
```bash
python photo_importer.py

```


3. The script will print its progress to the console.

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

* **"Adobe DNG Converter not found"**: Ensure the path in the configuration section matches exactly where the `.exe` is located on your computer.
* **No Drives Found**: The script looks specifically for a `DCIM` folder on drives other than C:. Ensure your SD card has a standard camera directory structure.
* **Dates are wrong**: This script uses the file system "Created Date." If you copy files between drives before running this script, Windows may reset the "Created Date" to the moment of the copy.

## License

Free to use and modify for personal workflow automation.