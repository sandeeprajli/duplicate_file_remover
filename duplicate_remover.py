import os, stat, subprocess
import hashlib
import threading
from tkinter import *
from tkinter import ttk, filedialog, messagebox
from send2trash import send2trash

# ------------------------------
# Compute MD5 safely
# ------------------------------
def compute_md5(file_path, block_size=65536):
    md5 = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            while True:
                chunk = f.read(block_size)
                if not chunk:
                    break
                md5.update(chunk)
    except Exception as e:
        return None
    return md5.hexdigest()
def delete_to_recycle_bin(file_path):
    if not os.path.exists(file_path):
        return False

    # Escape quotes for PowerShell
    file_path = file_path.replace("'", "''")

    try:
        ps_cmd = (
            f"(New-Object -ComObject Shell.Application)"
            f".NameSpace(0xA).ParseName('{file_path}').InvokeVerb('delete')"
        )

        subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True,
            text=True
        )
        return True

    except Exception as e:
        print(f"Error deleting {file_path}: {e}")
        return False

# ------------------------------
# Main duplicate finder
# ------------------------------
def scan_and_delete_duplicates(root_dir, progress, log_box, start_btn):

    file_hashes = {}
    duplicates = []

    # Pass 1: Count total files for progress bar
    all_files = []
    for folder, subfolders, files in os.walk(root_dir):
        for file in files:
            full_path = os.path.join(folder, file)
            all_files.append(full_path)

    total = len(all_files)
    progress["maximum"] = total

    # Pass 2: Process files
    for idx, file_path in enumerate(all_files, start=1):

        progress["value"] = idx

        if not os.path.isfile(file_path):
            continue

        md5sum = compute_md5(file_path)

        if md5sum is None:
            log_box.insert(END, f"Skipped unreadable file: {file_path}\n")
            log_box.see(END)
            continue

        if md5sum in file_hashes:
            # FOUND DUPLICATE!
            original = file_hashes[md5sum]
            duplicates.append((file_path, original))

            try:
                delete_to_recycle_bin(file_path)
#                send2trash(file_path)
                log_box.insert(END, f"DELETED (duplicate)\n→ {file_path}\nMATCHES\n→ {original}\n\n")
            except:
                log_box.insert(END, f"FAILED to delete (permission issue): {file_path}\n\n")

            log_box.see(END)
        else:
            file_hashes[md5sum] = file_path

        progress.update()

    start_btn.config(state=NORMAL)
    messagebox.showinfo("Done", f"Scan completed.\nDuplicates deleted: {len(duplicates)}")


# ------------------------------
# GUI Definition
# ------------------------------
def start_scan():
    folder = filedialog.askdirectory()
    if not folder:
        return

    os.chmod(folder, stat.S_IWRITE)
    start_btn.config(state=DISABLED)
    log_box.insert(END, f"\n--- Scanning: {folder} ---\n")
    log_box.see(END)

    thread = threading.Thread(
        target=scan_and_delete_duplicates,
        args=(folder, progress, log_box, start_btn),
        daemon=True
    )
    thread.start()


# ------------------------------
# TKINTER UI
# ------------------------------
root = Tk()
root.title("Duplicate File Remover (Safe - Recycle Bin)")
root.geometry("700x500")

frm = Frame(root)
frm.pack(fill=BOTH, expand=True, padx=10, pady=10)

start_btn = Button(frm, text="Select Folder & Start Scan", font=("Segoe UI", 12), command=start_scan)
start_btn.pack(pady=10)

progress = ttk.Progressbar(frm, orient=HORIZONTAL, length=600, mode="determinate")
progress.pack(pady=10)

log_box = Text(frm, wrap=WORD, height=20)
log_box.pack(fill=BOTH, expand=True)

root.mainloop()
