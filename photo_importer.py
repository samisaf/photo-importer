import os
import shutil
import subprocess
import datetime
from pathlib import Path
try:
    from PIL import Image, ExifTags
except Exception:
    Image = None
    ExifTags = None
import sys

# ==========================================
# CONFIGURATION
# ==========================================

# List of RAW file extensions to look for
RAW_EXTENSIONS = {'.ARW', '.CR2', '.NEF', '.ORF', '.RAF', '.SR2', '.DNG', '.RW2'}
JPG_EXTENSIONS = {'.JPG', '.JPEG'}

# Path to the Adobe DNG Converter executable.
# If it's in your Windows PATH, you can just use "Adobe DNG Converter.exe"
# Otherwise, paste the full path (e.g., r"C:\Program Files\Adobe\Adobe DNG Converter\Adobe DNG Converter.exe")
DNG_CONVERTER_PATH = r"C:\Program Files\Adobe\Adobe DNG Converter\Adobe DNG Converter.exe"

# Destination Root (Your User Pictures folder)
DESTINATION_ROOT = Path.home() / "Pictures/ImportedPhotos"

DEBUG = False
# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_modification_date(file_path):
    """
    Gets the file modification date from the operating system.
    Returns a string in format: YYYY-MM-DD
    """
    timestamp = os.path.getmtime(file_path)
        
    return datetime.datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d')


def get_photo_date(file_path):
    """
    Attempts to get the photo date from EXIF DateTimeOriginal or DateTime.
    Falls back to filesystem creation/modification date using `get_creation_date`.
    Returns YYYY-MM-DD string.
    """
    # Try EXIF via Pillow if available and file type supports it
    try:
        if Image is None:
            raise RuntimeError("Pillow not available")

        with Image.open(file_path) as img:
            exif = img._getexif()
            if exif:
                for tag_id, value in exif.items():
                    tag = ExifTags.TAGS.get(tag_id, tag_id)
                    if tag in ('DateTimeOriginal', 'DateTime', 'DateTaken', 'Date Time Original', 'Date Time', 'Date Taken'):
                        if DEBUG: print(f"   -> Found EXIF date for {file_path.name}: {value}")
                        # EXIF date format is usually 'YYYY:MM:DD HH:MM:SS'
                        date_part = value.split(' ')[0]
                        date_part = date_part.replace(':', '-')
                        # Basic validation
                        try:
                            datetime.datetime.strptime(date_part, '%Y-%m-%d')
                            if DEBUG: print(f"   -> Using EXIF date: {date_part}")
                            return date_part
                        except Exception:
                            # If parsing fails, continue to fallback
                            pass
    except Exception:
        # Any failure falls through to filesystem fallback
        pass

    return get_modification_date(file_path)


class Tee:
    """Simple tee for duplicating stdout/stderr to a file and the original stream."""
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for s in self.streams:
            try:
                s.write(data)
            except Exception:
                pass

    def flush(self):
        for s in self.streams:
            try:
                s.flush()
            except Exception:
                pass


def setup_logging():
    """Redirects stdout and stderr to a timestamped log file in ./logs while keeping console output."""
    try:
        logs_dir = DESTINATION_ROOT / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        log_path = logs_dir / f"log-{timestamp}.txt"

        log_file = open(log_path, 'a', encoding='utf-8')

        # Replace system stdout/stderr with tee objects that write to both
        sys.stdout = Tee(sys.stdout, log_file)
        sys.stderr = Tee(sys.stderr, log_file)

        print(f"--- Log started: {log_path} ---")
    except Exception as e:
        # If logging setup fails, print to console and continue
        try:
            print(f"Failed to initialize logging to file: {e}")
        except Exception:
            pass

def convert_raw_to_dng(source_file, dest_folder):
    """
    Uses Adobe DNG Converter to convert the source file to DNG 
    and save it in the dest_folder.
    """
    if not os.path.exists(DNG_CONVERTER_PATH):
        print(f"ERROR: Adobe DNG Converter not found at {DNG_CONVERTER_PATH}")
        return

    # Adobe DNG Converter CLI flags:
    # -c : Compressed
    # -d : Destination directory
    cmd = [
        DNG_CONVERTER_PATH,
        '-c', 
        '-d', str(dest_folder),
        str(source_file)
    ]
    
    try:
        # Run the conversion quietly
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[DNG] Converted to DNG in: {dest_folder}")
    except subprocess.CalledProcessError:
        print(f"   -> ERROR: Failed to convert {source_file.name} to DNG.")

def find_removable_drives():
    """
    Scans for removable drives containing a DCIM folder.
    """
    drives = []
    # Iterate through standard drive letters (skipping C usually)
    for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        root = Path(f"{letter}:/")
        dcim = root / "DCIM"
        # We check if drive exists and has a DCIM folder
        if root.exists() and dcim.exists():
            drives.append(dcim)
    print(f"Found {len(drives)} removable drive(s) with DCIM folder. {drives}")
    return drives

# ==========================================
# MAIN LOGIC
# ==========================================

def process_photos():
    print("--- Starting Photo Import ---")
    
    # 1. Scan for drives
    source_folders = find_removable_drives()
    
    if not source_folders:
        print("No removable drives with a DCIM folder found.")
        return

    for source_folder in source_folders:
        print(f"Scanning Drive: {source_folder}")
        
        # Walk through the drive recursively
        for root, dirs, files in os.walk(source_folder):
            print(f"Scanning Folder: {root}")
            for file in files:
                file_path = Path(root) / file
                ext = file_path.suffix.upper()
                
                # Check extension types
                if ext not in RAW_EXTENSIONS and ext not in JPG_EXTENSIONS:
                    continue # Skip non-photo files

                # 2. Get Date (From EXIF if available, else filesystem)
                date_str = get_photo_date(file_path)
                
                # 3. Process JPG
                if ext in JPG_EXTENSIONS:
                    # Target: USER\pictures\dateofphoto-JPG
                    dest_dir = DESTINATION_ROOT / f"{date_str}-JPG"
                    dest_dir.mkdir(parents=True, exist_ok=True)
                    
                    dest_file = dest_dir / file
                    
                    if not dest_file.exists():
                        shutil.copy2(file_path, dest_file)
                        print(f"[JPG] Imported: {file} -> {dest_dir.name}")
                    else:
                        print(f"[Skip] JPG Exists: {file}, skip copy.")

                # 4. Process RAW
                elif ext in RAW_EXTENSIONS:
                    # Target 1: USER\pictures\dateofphoto-EXTENSION (Copy Original)
                    folder_ext_name = ext.replace('.', '')
                    dest_dir_raw = DESTINATION_ROOT / f"{date_str}-{folder_ext_name}"
                    dest_dir_raw.mkdir(parents=True, exist_ok=True)
                    
                    dest_file_raw = dest_dir_raw / file
                    
                    # Target 2: USER\pictures\dateofphoto-DNG (Converted)
                    dest_dir_dng = DESTINATION_ROOT / f"{date_str}-DNG"
                    dest_dir_dng.mkdir(parents=True, exist_ok=True)
                    
                    # Check if original RAW exists in dest
                    if not dest_file_raw.exists():
                        # Copy original RAW
                        shutil.copy2(file_path, dest_file_raw)
                        print(f"[RAW] Copied Original: {file} -> {dest_dir_raw.name}")
                        
                    else:
                        print(f"[Skip] RAW Exists: {file}, skip copy.")

                    # Convert to DNG
                    dng_filename = file_path.stem + ".dng"
                    if not (dest_dir_dng / dng_filename).exists():
                        convert_raw_to_dng(dest_file_raw, dest_dir_dng)
                    else:
                        print(f"[Skip] DNG Exists: {dng_filename}, skip conversion.")

    print("--- Import Complete ---")

if __name__ == "__main__":
    setup_logging()
    process_photos()