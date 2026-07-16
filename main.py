import os
import shutil
import hashlib
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox


def compute_hash(file_path, block_size=65536):
    """Compute SHA-256 hash of file content."""
    sha = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            while True:
                chunk = f.read(block_size)
                if not chunk:
                    break
                sha.update(chunk)
    except Exception:
        return None
    return sha.hexdigest()


def format_size(size_bytes):
    if size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} MB"
    elif size_bytes >= 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes} B"


class DuplicateRemover:
    def __init__(self, root):
        self.root = root
        self.root.title("Duplicate File Remover")
        self.root.geometry("800x650")
        self.root.resizable(True, True)

        self.scan_folder = ""
        self.move_folder = ""
        self.duplicates = []       # List of (duplicate_path, original_path, size)
        self.scanning = False

        self._build_ui()

    # ---------------------------------------------------------------- UI
    def _build_ui(self):
        pad = {"padx": 15, "pady": 5}

        # ---- Scan Folder ----
        tk.Label(self.root, text="Folder to Scan:", font=("Arial", 12, "bold")).pack(anchor="w", **pad)
        scan_frame = tk.Frame(self.root)
        scan_frame.pack(fill="x", **pad)

        self.scan_var = tk.StringVar(value="No folder selected")
        tk.Label(scan_frame, textvariable=self.scan_var, anchor="w",
                 relief="sunken", padx=5).pack(side="left", fill="x", expand=True)
        tk.Button(scan_frame, text="Browse", command=self._select_scan_folder,
                  font=("Arial", 11)).pack(side="right", padx=(10, 0))

        # ---- Include Subfolders ----
        self.recursive_var = tk.BooleanVar(value=True)
        tk.Checkbutton(self.root, text="Include subfolders (recursive scan)",
                       variable=self.recursive_var, font=("Arial", 11)).pack(anchor="w", padx=15)

        # ---- Separator ----
        ttk.Separator(self.root, orient="horizontal").pack(fill="x", pady=8, padx=15)

        # ---- Action Mode ----
        tk.Label(self.root, text="What to do with duplicates:", font=("Arial", 12, "bold")).pack(anchor="w", **pad)

        self.action_var = tk.StringVar(value="move")
        action_frame = tk.Frame(self.root)
        action_frame.pack(fill="x", **pad)

        tk.Radiobutton(action_frame, text="Move to folder", variable=self.action_var,
                       value="move", font=("Arial", 11),
                       command=self._toggle_move_folder).pack(anchor="w")
        tk.Radiobutton(action_frame, text="Delete permanently", variable=self.action_var,
                       value="delete", font=("Arial", 11),
                       command=self._toggle_move_folder).pack(anchor="w")

        # ---- Move-to Folder ----
        self.move_frame = tk.Frame(self.root)
        self.move_frame.pack(fill="x", **pad)

        self.move_var = tk.StringVar(value="Default: <scan_folder>_duplicates")
        tk.Label(self.move_frame, text="Move to:", font=("Arial", 11)).pack(side="left")
        tk.Label(self.move_frame, textvariable=self.move_var, anchor="w",
                 relief="sunken", padx=5).pack(side="left", fill="x", expand=True, padx=(5, 0))
        self.move_browse_btn = tk.Button(self.move_frame, text="Browse",
                                          command=self._select_move_folder, font=("Arial", 11))
        self.move_browse_btn.pack(side="right", padx=(10, 0))

        # ---- Separator ----
        ttk.Separator(self.root, orient="horizontal").pack(fill="x", pady=8, padx=15)

        # ---- Scan Button ----
        self.scan_btn = tk.Button(self.root, text="Scan for Duplicates",
                                   command=self._start_scan,
                                   font=("Arial", 13, "bold"), height=1, width=25)
        self.scan_btn.pack(pady=5)

        # ---- Progress ----
        self.progress_var = tk.StringVar(value="")
        tk.Label(self.root, textvariable=self.progress_var, font=("Arial", 11)).pack()

        self.progress_bar = ttk.Progressbar(self.root, length=700, mode="determinate")
        self.progress_bar.pack(pady=5, padx=15)

        # ---- Log Box ----
        log_frame = tk.Frame(self.root)
        log_frame.pack(fill="both", expand=True, padx=15, pady=(5, 15))

        scrollbar = tk.Scrollbar(log_frame)
        scrollbar.pack(side="right", fill="y")

        self.log_box = tk.Text(log_frame, wrap="word", height=12, font=("Courier", 10),
                               yscrollcommand=scrollbar.set)
        self.log_box.pack(fill="both", expand=True)
        scrollbar.config(command=self.log_box.yview)

    # -------------------------------------------------------- Toggle move
    def _toggle_move_folder(self):
        if self.action_var.get() == "move":
            for w in self.move_frame.winfo_children():
                w.config(state="normal")
        else:
            for w in self.move_frame.winfo_children():
                try:
                    w.config(state="disabled")
                except Exception:
                    pass

    # -------------------------------------------------- Folder Selection
    def _select_scan_folder(self):
        folder = filedialog.askdirectory(parent=self.root, title="Select Folder to Scan")
        if folder:
            self.scan_folder = folder
            self.scan_var.set(folder)

    def _select_move_folder(self):
        folder = filedialog.askdirectory(parent=self.root, title="Select Folder to Move Duplicates To")
        if folder:
            self.move_folder = folder
            self.move_var.set(folder)

    # -------------------------------------------------------- Scan Logic
    def _get_move_folder(self):
        if self.move_folder:
            return self.move_folder
        return self.scan_folder + "_duplicates"

    def _start_scan(self):
        if self.scanning:
            return

        if not self.scan_folder:
            messagebox.showwarning("Warning", "Please select a folder to scan.")
            return

        self.scanning = True
        self.scan_btn.config(state="disabled")
        self.duplicates = []
        self.log_box.delete("1.0", "end")
        self.progress_bar["value"] = 0

        thread = threading.Thread(target=self._scan, daemon=True)
        thread.start()

    def _log(self, msg):
        self.root.after(0, self._append_log, msg)

    def _append_log(self, msg):
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")

    def _scan(self):
        action = self.action_var.get()
        recursive = self.recursive_var.get()

        self._log(f"Scanning: {self.scan_folder}")
        self._log(f"Mode: {'Recursive' if recursive else 'Top-level only'}")
        self._log(f"Action: {'Move duplicates' if action == 'move' else 'Delete permanently'}")
        self._log("─" * 60)

        # --- Collect all files ---
        all_files = []
        if recursive:
            for folder, _, files in os.walk(self.scan_folder):
                for f in files:
                    all_files.append(os.path.join(folder, f))
        else:
            for f in os.listdir(self.scan_folder):
                full = os.path.join(self.scan_folder, f)
                if os.path.isfile(full):
                    all_files.append(full)

        total = len(all_files)
        self._log(f"Found {total} files to check.\n")
        self.root.after(0, self._set_progress_max, total)

        # --- Hash and find duplicates ---
        hash_map = {}       # hash -> first file path
        duplicates = []     # (duplicate, original, size)

        for idx, file_path in enumerate(all_files):
            self.root.after(0, self._update_progress, idx + 1, total, os.path.basename(file_path))

            if not os.path.isfile(file_path):
                continue

            file_hash = compute_hash(file_path)
            if file_hash is None:
                self._log(f"⚠ Skipped (unreadable): {file_path}")
                continue

            if file_hash in hash_map:
                original = hash_map[file_hash]
                size = os.path.getsize(file_path)
                duplicates.append((file_path, original, size))
            else:
                hash_map[file_hash] = file_path

        self.duplicates = duplicates

        if not duplicates:
            self._log("✔ No duplicates found!")
            self.root.after(0, self._done, 0, 0)
            return

        self._log(f"\nFound {len(duplicates)} duplicate(s):\n")

        # --- Process duplicates ---
        moved = 0
        errors = 0

        if action == "move":
            move_dir = self._get_move_folder()
            os.makedirs(move_dir, exist_ok=True)
            self._log(f"Moving duplicates to: {move_dir}\n")

        for dup_path, orig_path, size in duplicates:
            try:
                if action == "move":
                    move_dir = self._get_move_folder()
                    # Preserve relative path structure inside move folder
                    rel = os.path.relpath(dup_path, self.scan_folder)
                    dest = os.path.join(move_dir, rel)
                    os.makedirs(os.path.dirname(dest), exist_ok=True)

                    # Handle name collision in destination
                    if os.path.exists(dest):
                        base, ext = os.path.splitext(dest)
                        counter = 1
                        while os.path.exists(dest):
                            dest = f"{base}_{counter}{ext}"
                            counter += 1

                    shutil.move(dup_path, dest)
                    self._log(f"MOVED  [{format_size(size)}]  {os.path.basename(dup_path)}")
                    self._log(f"  from: {dup_path}")
                    self._log(f"  same: {orig_path}")
                    self._log(f"    to: {dest}\n")

                elif action == "delete":
                    os.remove(dup_path)
                    self._log(f"DELETED  [{format_size(size)}]  {os.path.basename(dup_path)}")
                    self._log(f"  path: {dup_path}")
                    self._log(f"  same: {orig_path}\n")

                moved += 1

            except Exception as e:
                errors += 1
                self._log(f"✘ FAILED: {dup_path}\n  Error: {e}\n")

        # --- Summary ---
        total_size = sum(s for _, _, s in duplicates)
        self._log("─" * 60)
        self._log(f"Done! {moved} duplicates processed, {errors} errors.")
        self._log(f"Space recovered: {format_size(total_size)}")

        self.root.after(0, self._done, moved, errors)

    # ------------------------------------------------------- Progress
    def _set_progress_max(self, total):
        self.progress_bar["maximum"] = total

    def _update_progress(self, i, total, filename):
        self.progress_bar["value"] = i
        self.progress_var.set(f"[{i}/{total}]  Hashing: {filename}")

    def _done(self, processed, errors):
        self.scanning = False
        self.scan_btn.config(state="normal")
        self.progress_var.set(f"Complete — {processed} duplicates processed, {errors} errors.")

        if processed > 0 or errors > 0:
            messagebox.showinfo("Scan Complete",
                                f"✔ {processed} duplicates processed\n"
                                f"✘ {errors} errors\n\n"
                                f"See log for details.")


if __name__ == "__main__":
    root = tk.Tk()
    DuplicateRemover(root)
    root.mainloop()
