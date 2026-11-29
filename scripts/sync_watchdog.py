"""
Photo Archive Sync Watchdog
Detects drift, missing files, and pending replications between Master and Mirrors.
"""

import os
import sys
from datetime import datetime

# Volume labels or paths
MASTER_LABEL = "WORK 4tb"
BACKUP1_LABEL = "ARCHIVE"
BACKUP2_LABEL = "1vansJPEG"

def find_drive_by_label(label, fallback_letter):
    # Check fallback first
    if os.path.exists(f"{fallback_letter}:\\"):
        return f"{fallback_letter}:\\"
    # Search all letters
    for letter in "EFGHIJKLMNOPQRSTUVWXYZ":
        root = f"{letter}:\\"
        if os.path.exists(root):
            # On windows, volume labels can be matched via cmd or win32
            pass
    return f"{fallback_letter}:\\" if os.path.exists(f"{fallback_letter}:\\") else None

def scan_dir_shallow(path):
    if not path or not os.path.exists(path):
        return None
    files = {}
    for r, d, fs in os.walk(path):
        rel = os.path.relpath(r, path)
        for f in fs:
            k = os.path.join(rel, f).lower() if rel != '.' else f.lower()
            try:
                files[k] = os.path.getsize(os.path.join(r, f))
            except:
                pass
    return files

def check_chapter_sync(master_path, backup_path, chapter_name):
    if not os.path.exists(master_path):
        return {"status": "MISSING_MASTER", "master_count": 0, "backup_count": 0, "drift": 0}
    
    if not backup_path or not os.path.exists(backup_path):
        m_files = scan_dir_shallow(master_path)
        return {
            "status": "NOT_CONFIGURED",
            "master_count": len(m_files),
            "master_size_gb": sum(m_files.values()) / (1024**3),
            "backup_count": 0,
            "drift": len(m_files)
        }
    
    m_files = scan_dir_shallow(master_path)
    b_files = scan_dir_shallow(backup_path)
    
    missing_on_backup = set(m_files.keys()) - set(b_files.keys())
    size_mismatches = [k for k in set(m_files.keys()) & set(b_files.keys()) if m_files[k] != b_files[k]]
    
    total_drift = len(missing_on_backup) + len(size_mismatches)
    
    status = "IN_SYNC" if total_drift == 0 else "DRIFT_DETECTED"
    
    return {
        "status": status,
        "master_count": len(m_files),
        "master_size_gb": sum(m_files.values()) / (1024**3),
        "backup_count": len(b_files),
        "backup_size_gb": sum(b_files.values()) / (1024**3),
        "missing_count": len(missing_on_backup),
        "mismatches": len(size_mismatches),
        "total_drift": total_drift
    }

def main():
    print("=" * 60)
    print("🛡️  PHOTO ARCHIVE SYNCHRONIZATION WATCHDOG")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    master_root = r"F:\IVANS MAIN FOTOARCHIVE"
    backup1_root = r"G:\АРХИВ_1970-2014"
    backup2_root = r"E:\01_1970-2006_Пленка_и_Ранняя_Цифра"
    
    print(f"Master (F:):  {'ONLINE' if os.path.exists(master_root) else 'OFFLINE'}")
    print(f"Backup 1 (G:): {'ONLINE' if os.path.exists(r'G:\АРХИВ_1970-2014') else 'OFFLINE'}")
    print(f"Backup 2 (E:): {'ONLINE' if os.path.exists(r'E:\ ') else 'OFFLINE'}")
    print("-" * 60)
    
    # Check Chapter 01
    ch1_master = os.path.join(master_root, "01_1970-2006_Пленка_и_Ранняя_Цифра")
    ch1_backup1 = os.path.join(backup1_root, "01_1970-2006_Пленка_и_Ранняя_Цифра")
    
    res1 = check_chapter_sync(ch1_master, ch1_backup1, "Chapter 01")
    print(f"Chapter 01 (1970-2006) vs Backup 1 (G:):")
    print(f"  Status:       {res1['status']}")
    print(f"  Master:       {res1['master_count']} files ({res1.get('master_size_gb', 0):.2f} GB)")
    print(f"  Backup 1 (G): {res1['backup_count']} files ({res1.get('backup_size_gb', 0):.2f} GB)")
    print(f"  Drift:        {res1['total_drift']} files need sync")
    print("-" * 60)
    
    if res1['status'] == 'IN_SYNC':
        print("✅ Chapter 01 is 100% synchronized and protected!")
    else:
        print("⚠️  Action required: Chapter 01 has drift. Run replication script.")

if __name__ == '__main__':
    main()
