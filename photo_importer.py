import os
import shutil
import subprocess
import datetime
from pathlib import Path
import platform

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

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_creation_date(file_path):
    """
    Gets the file creation date from the operating system.
    Returns a string in format: YYYY-MM-DD
    """
    # On Windows, getctime is creation time. 
    # On Unix/Mac, it is often the time of the last metadata change.
    # We try getctime first, but you can swap to getmtime (modification) if preferred.
    if platform.system() == 'Windows':
        timestamp = os.path.getctime(file_path)
    else:
        # Fallback for Mac/Linux where 'creation' time is harder to get reliably via standard os lib
        # We use modification time as a proxy
        timestamp = os.path.getmtime(file_path)
        
    return datetime.datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d')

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
    print("--- Starting Photo Import (Using File Creation Date) ---")
    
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

                # 2. Get Date (From File System Creation Date)
                date_str = get_creation_date(file_path)
                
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
                        print(f"[Skip] Exists: {file}")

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
                        
                        # Convert to DNG
                        dng_filename = file_path.stem + ".dng"
                        if not (dest_dir_dng / dng_filename).exists():
                            convert_raw_to_dng(dest_file_raw, dest_dir_dng)
                        else:
                            print(f"[Skip] DNG already exists, skipping conversion.")
                    else:
                        print(f"[Skip] RAW Exists: {file}")

    print("--- Import Complete ---")

if __name__ == "__main__":
    process_photos()