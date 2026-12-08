"""
STEP 8: The Advanced Image Safety Checker.

New features added:
  1. Checks more file types: PNG, JPEG, SVG, GIF, BMP
  2. Keeps a history of every file you've checked (saved to disk)
  3. Can check a whole FOLDER of pictures at once
  4. Can export a report of your results to a text file

Run this with: python 8_image_checker_advanced.py
"""

import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import re
import os
import json
import struct
from datetime import datetime
from PIL import Image, ImageTk

# ---- File format markers ----
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_END_MARKER = b"IEND\xaeB`\x82"
JPEG_SIGNATURE = b"\xff\xd8\xff"
JPEG_END_MARKER = b"\xff\xd9"
GIF_SIGNATURES = (b"GIF87a", b"GIF89a")
GIF_TRAILER = b"\x3b"
BMP_SIGNATURE = b"BM"

HISTORY_FILE = "scan_history.json"

# ---- Colors (dark theme) ----
BG_DARK = "#0f1117"
BG_CARD = "#1a1d27"
ACCENT_BLUE = "#4f8cff"
ACCENT_BLUE_HOVER = "#3d75e0"
SAFE_GREEN = "#22c55e"
DANGER_RED = "#ef4444"
TEXT_WHITE = "#f1f3f8"
TEXT_GRAY = "#9aa0b4"
BORDER_COLOR = "#2a2e3d"


# ---------------------------------------------------------------
# Core detection logic (used by both single-file and batch modes)
# ---------------------------------------------------------------

def check_image_file(filepath):
    """
    Looks at one file and decides if it's suspicious.
    Returns a dict with all the details. Never runs anything in the file.
    """
    with open(filepath, "rb") as f:
        data = f.read()

    file_size = len(data)
    extension = os.path.splitext(filepath)[1].lower()
    reasons = []
    suspicious = False
    filetype = "Unknown"

    text_start = data.lstrip()
    looks_like_svg = text_start.startswith(b"<?xml") or text_start.startswith(b"<svg")

    if looks_like_svg:
        filetype = "SVG"
        text = data.decode(errors="ignore")
        if re.search(r"<script", text, re.IGNORECASE):
            suspicious = True
            reasons.append("Contains a <script> tag -- can run code in a browser")
        if re.search(r"on(load|click|error|mouseover|focus)\s*=", text, re.IGNORECASE):
            suspicious = True
            reasons.append("Contains an auto-run event (onload=, etc.)")
        if re.search(r"javascript:", text, re.IGNORECASE):
            suspicious = True
            reasons.append("Contains a 'javascript:' link")

    elif data.startswith(PNG_SIGNATURE):
        filetype = "PNG"
        if extension not in (".png",):
            suspicious = True
            reasons.append(f"Real format is PNG but file name ends in '{extension}'")
        end_pos = data.find(PNG_END_MARKER)
        if end_pos != -1:
            extra = file_size - (end_pos + len(PNG_END_MARKER))
            if extra > 0:
                suspicious = True
                reasons.append(f"{extra} extra bytes hidden after the real end of the picture")
        else:
            suspicious = True
            reasons.append("Could not find the normal end-of-picture marker")

    elif data.startswith(JPEG_SIGNATURE):
        filetype = "JPEG"
        if extension not in (".jpg", ".jpeg"):
            suspicious = True
            reasons.append(f"Real format is JPEG but file name ends in '{extension}'")
        end_pos = data.rfind(JPEG_END_MARKER)
        if end_pos != -1:
            extra = file_size - (end_pos + len(JPEG_END_MARKER))
            if extra > 0:
                suspicious = True
                reasons.append(f"{extra} extra bytes hidden after the real end of the picture")
        else:
            suspicious = True
            reasons.append("Could not find the normal end-of-picture marker")

    elif data.startswith(GIF_SIGNATURES):
        filetype = "GIF"
        if extension not in (".gif",):
            suspicious = True
            reasons.append(f"Real format is GIF but file name ends in '{extension}'")
        end_pos = data.rfind(GIF_TRAILER)
        if end_pos != -1:
            extra = file_size - (end_pos + 1)
            if extra > 0:
                suspicious = True
                reasons.append(f"{extra} extra bytes hidden after the real end of the picture")
        else:
            suspicious = True
            reasons.append("Could not find the normal end-of-picture marker")

    elif data.startswith(BMP_SIGNATURE):
        filetype = "BMP"
        if extension not in (".bmp",):
            suspicious = True
            reasons.append(f"Real format is BMP but file name ends in '{extension}'")
        # BMP stores its own expected file size in bytes 2-6 of the header
        if len(data) >= 6:
            stated_size = struct.unpack("<I", data[2:6])[0]
            if stated_size != file_size:
                suspicious = True
                reasons.append(
                    f"Header says the file should be {stated_size} bytes, "
                    f"but it's actually {file_size} bytes"
                )

    else:
        reasons.append("Unrecognized file type -- content doesn't match a known picture format")
        suspicious = True

    if re.search(rb"<\?php", data):
        suspicious = True
        reasons.append("Contains PHP code -- disguised web script trick")
    if re.search(rb"#!/bin/", data):
        suspicious = True
        reasons.append("Contains a shell script marker")

    return {
        "filename": os.path.basename(filepath),
        "filepath": filepath,
        "filetype": filetype,
        "size": file_size,
        "suspicious": suspicious,
        "reasons": reasons,
        "checked_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


# ---------------------------------------------------------------
# History storage (saved to a small JSON file next to the script)
# ---------------------------------------------------------------

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_history(history):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)


# ---------------------------------------------------------------
# Modern flat button (reused style from the previous version)
# ---------------------------------------------------------------

class ModernButton(tk.Canvas):
    def __init__(self, parent, text, command, bg=ACCENT_BLUE, hover=ACCENT_BLUE_HOVER,
                 fg="white", width=260, height=46, font_size=12):
        super().__init__(parent, width=width, height=height, bg=parent["bg"], highlightthickness=0)
        self.command = command
        self.bg_color = bg
        self.hover_color = hover
        self.rect = self.create_rectangle(0, 0, width, height, fill=bg, outline="")
        self.create_text(width / 2, height / 2, text=text, fill=fg, font=("Segoe UI", font_size, "bold"))
        self.bind("<Button-1>", lambda e: self.command())
        self.bind("<Enter>", lambda e: self.itemconfig(self.rect, fill=self.hover_color))
        self.bind("<Leave>", lambda e: self.itemconfig(self.rect, fill=self.bg_color))
        self.configure(cursor="hand2")


# ---------------------------------------------------------------
# Main application with 3 tabs: Single Check, Batch Check, History
# ---------------------------------------------------------------

class AdvancedCheckerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Safety Checker - Advanced")
        self.root.geometry("850x800")
        self.root.configure(bg=BG_DARK)

        self.history = load_history()
        self.last_batch_results = []
        self.last_single_result = None

        self.build_header()
        self.build_tabs()

    # ---------- Header ----------

    def build_header(self):
        header = tk.Frame(self.root, bg=BG_DARK)
        header.pack(fill="x", pady=(20, 10))
        tk.Label(header, text="🛡  Image Safety Checker — Advanced", font=("Segoe UI", 22, "bold"),
                 bg=BG_DARK, fg=TEXT_WHITE).pack()
        tk.Label(header, text="Supports PNG, JPEG, GIF, BMP, and SVG",
                 font=("Segoe UI", 10), bg=BG_DARK, fg=TEXT_GRAY).pack(pady=(3, 0))

    # ---------- Tabs ----------

    def build_tabs(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook", background=BG_DARK, borderwidth=0)
        style.configure("TNotebook.Tab", background=BG_CARD, foreground=TEXT_WHITE,
                         padding=[20, 10], font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", ACCENT_BLUE)])

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)

        self.tab_single = tk.Frame(self.notebook, bg=BG_DARK)
        self.tab_batch = tk.Frame(self.notebook, bg=BG_DARK)
        self.tab_history = tk.Frame(self.notebook, bg=BG_DARK)

        self.notebook.add(self.tab_single, text="  Check One Picture  ")
        self.notebook.add(self.tab_batch, text="  Check A Folder  ")
        self.notebook.add(self.tab_history, text="  History  ")

        self.build_single_tab()
        self.build_batch_tab()
        self.build_history_tab()

    # ---------- Tab 1: Single file check ----------

    def build_single_tab(self):
        ModernButton(self.tab_single, "📂  Choose a Picture to Check", self.choose_single_file,
                     width=300, height=48).pack(pady=15)

        preview_card = tk.Frame(self.tab_single, bg=BG_CARD, highlightbackground=BORDER_COLOR,
                                 highlightthickness=1)
        preview_card.pack(pady=5, fill="x")
        self.image_label = tk.Label(preview_card, text="No picture selected yet",
                                     bg=BG_CARD, fg=TEXT_GRAY, width=40, height=6)
        self.image_label.pack(pady=10)

        self.single_badge = tk.Label(self.tab_single, text="", font=("Segoe UI", 14, "bold"),
                                      bg=BG_DARK, fg="white", padx=25, pady=8)
        self.single_badge.pack(pady=10)
        self.single_badge.pack_forget()

        details_card = tk.Frame(self.tab_single, bg=BG_CARD, highlightbackground=BORDER_COLOR,
                                 highlightthickness=1)
        details_card.pack(fill="both", expand=True, pady=5)
        self.single_output = tk.Text(details_card, bg="#11131a", fg=TEXT_WHITE,
                                      font=("Consolas", 10), wrap="word", bd=0, padx=15, pady=15)
        self.single_output.pack(fill="both", expand=True)
        self.single_output.tag_config("good", foreground=SAFE_GREEN)
        self.single_output.tag_config("bad", foreground=DANGER_RED)
        self.single_output.tag_config("dim", foreground=TEXT_GRAY)

        ModernButton(self.tab_single, "💾  Export This Report", self.export_single_report,
                     width=220, height=40, bg="#374151", hover="#4b5563").pack(pady=10)

    def choose_single_file(self):
        filepath = filedialog.askopenfilename(
            title="Choose a picture to check",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.svg"), ("All files", "*.*")]
        )
        if not filepath:
            return

        result = check_image_file(filepath)
        self.last_single_result = result
        self.add_to_history(result)
        self.display_single_result(result)

    def display_single_result(self, result):
        self.single_output.delete("1.0", tk.END)
        self.single_output.insert(tk.END, f"File: {result['filename']}\n")
        self.single_output.insert(tk.END, f"Type: {result['filetype']}\n")
        self.single_output.insert(tk.END, f"Size: {result['size']:,} bytes\n\n")

        try:
            img = Image.open(result["filepath"]).convert("RGB")
            img.thumbnail((200, 200))
            self.photo = ImageTk.PhotoImage(img)
            self.image_label.config(image=self.photo, text="")
        except Exception:
            self.image_label.config(image="", text="(couldn't preview this file)")

        self.single_badge.pack(pady=10)
        if result["suspicious"]:
            self.single_badge.config(text="⚠  SUSPICIOUS", bg=DANGER_RED)
            self.single_output.insert(tk.END, "RESULT: SUSPICIOUS\n\n", "bad")
            self.single_output.insert(tk.END, "Reasons:\n")
            for r in result["reasons"]:
                self.single_output.insert(tk.END, f"  •  {r}\n", "bad")
        else:
            self.single_badge.config(text="✓  LOOKS SAFE", bg=SAFE_GREEN)
            self.single_output.insert(tk.END, "RESULT: Looks safe. No suspicious signs found.\n", "good")

    def export_single_report(self):
        if not self.last_single_result:
            messagebox.showinfo("No result yet", "Please check a picture first.")
            return
        self.save_report_to_file([self.last_single_result])

    # ---------- Tab 2: Batch folder check ----------

    def build_batch_tab(self):
        ModernButton(self.tab_batch, "📁  Choose a Folder to Check", self.choose_folder,
                     width=300, height=48).pack(pady=15)

        self.batch_summary = tk.Label(self.tab_batch, text="No folder checked yet",
                                       font=("Segoe UI", 11), bg=BG_DARK, fg=TEXT_GRAY)
        self.batch_summary.pack(pady=5)

        style = ttk.Style()
        style.configure("Treeview", background="#11131a", foreground=TEXT_WHITE,
                         fieldbackground="#11131a", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background=BG_CARD, foreground=TEXT_WHITE,
                         font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", ACCENT_BLUE)])

        columns = ("filename", "type", "result")
        self.batch_tree = ttk.Treeview(self.tab_batch, columns=columns, show="headings", height=15)
        self.batch_tree.heading("filename", text="File Name")
        self.batch_tree.heading("type", text="Type")
        self.batch_tree.heading("result", text="Result")
        self.batch_tree.column("filename", width=350)
        self.batch_tree.column("type", width=100, anchor="center")
        self.batch_tree.column("result", width=150, anchor="center")
        self.batch_tree.pack(fill="both", expand=True, pady=10)
        self.batch_tree.bind("<<TreeviewSelect>>", self.show_batch_detail)

        self.batch_detail_label = tk.Label(self.tab_batch, text="", font=("Segoe UI", 10),
                                            bg=BG_DARK, fg=TEXT_GRAY, justify="left", anchor="w")
        self.batch_detail_label.pack(fill="x", pady=5)

        ModernButton(self.tab_batch, "💾  Export Folder Report", self.export_batch_report,
                     width=220, height=40, bg="#374151", hover="#4b5563").pack(pady=10)

    def choose_folder(self):
        folder = filedialog.askdirectory(title="Choose a folder of pictures to check")
        if not folder:
            return

        supported_ext = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".svg")
        files = [os.path.join(folder, f) for f in os.listdir(folder)
                 if f.lower().endswith(supported_ext)]

        self.batch_tree.delete(*self.batch_tree.get_children())
        self.last_batch_results = []

        if not files:
            self.batch_summary.config(text="No supported pictures found in that folder.")
            return

        suspicious_count = 0
        for filepath in files:
            try:
                result = check_image_file(filepath)
            except Exception as e:
                continue
            self.last_batch_results.append(result)
            self.add_to_history(result)

            if result["suspicious"]:
                suspicious_count += 1
                tag = "bad"
                result_text = "⚠ Suspicious"
            else:
                tag = "good"
                result_text = "✓ Safe"

            self.batch_tree.insert("", tk.END, values=(result["filename"], result["filetype"], result_text),
                                    tags=(tag,))

        self.batch_tree.tag_configure("bad", foreground=DANGER_RED)
        self.batch_tree.tag_configure("good", foreground=SAFE_GREEN)

        self.batch_summary.config(
            text=f"Checked {len(files)} pictures — {suspicious_count} suspicious, "
                 f"{len(files) - suspicious_count} safe"
        )

    def show_batch_detail(self, event):
        selection = self.batch_tree.selection()
        if not selection:
            return
        index = self.batch_tree.index(selection[0])
        result = self.last_batch_results[index]
        if result["suspicious"]:
            text = "Reasons:\n" + "\n".join(f"  • {r}" for r in result["reasons"])
        else:
            text = "No suspicious signs found."
        self.batch_detail_label.config(text=text)

    def export_batch_report(self):
        if not self.last_batch_results:
            messagebox.showinfo("No results yet", "Please check a folder first.")
            return
        self.save_report_to_file(self.last_batch_results)

    # ---------- Tab 3: History ----------

    def build_history_tab(self):
        tk.Label(self.tab_history, text="Every picture you've ever checked with this tool:",
                 font=("Segoe UI", 11), bg=BG_DARK, fg=TEXT_GRAY).pack(pady=10)

        columns = ("time", "filename", "type", "result")
        self.history_tree = ttk.Treeview(self.tab_history, columns=columns, show="headings", height=20)
        self.history_tree.heading("time", text="When")
        self.history_tree.heading("filename", text="File Name")
        self.history_tree.heading("type", text="Type")
        self.history_tree.heading("result", text="Result")
        self.history_tree.column("time", width=150)
        self.history_tree.column("filename", width=300)
        self.history_tree.column("type", width=80, anchor="center")
        self.history_tree.column("result", width=120, anchor="center")
        self.history_tree.pack(fill="both", expand=True, pady=10)

        ModernButton(self.tab_history, "🗑  Clear History", self.clear_history,
                     width=180, height=38, bg="#374151", hover="#4b5563").pack(pady=10)

        self.refresh_history_view()

    def add_to_history(self, result):
        self.history.append(result)
        save_history(self.history)
        self.refresh_history_view()

    def refresh_history_view(self):
        if not hasattr(self, "history_tree"):
            return
        self.history_tree.delete(*self.history_tree.get_children())
        for entry in reversed(self.history):  # newest first
            result_text = "⚠ Suspicious" if entry["suspicious"] else "✓ Safe"
            tag = "bad" if entry["suspicious"] else "good"
            self.history_tree.insert("", tk.END,
                                      values=(entry["checked_at"], entry["filename"],
                                              entry["filetype"], result_text), tags=(tag,))
        self.history_tree.tag_configure("bad", foreground=DANGER_RED)
        self.history_tree.tag_configure("good", foreground=SAFE_GREEN)

    def clear_history(self):
        if messagebox.askyesno("Clear history?", "This will delete all saved history. Continue?"):
            self.history = []
            save_history(self.history)
            self.refresh_history_view()

    # ---------- Shared: export report ----------

    def save_report_to_file(self, results):
        filepath = filedialog.asksaveasfilename(
            title="Save report as...",
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt")]
        )
        if not filepath:
            return

        with open(filepath, "w") as f:
            f.write("IMAGE SAFETY CHECK REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            for result in results:
                f.write(f"File: {result['filename']}\n")
                f.write(f"Path: {result['filepath']}\n")
                f.write(f"Type: {result['filetype']}\n")
                f.write(f"Size: {result['size']:,} bytes\n")
                f.write(f"Result: {'SUSPICIOUS' if result['suspicious'] else 'SAFE'}\n")
                if result["suspicious"]:
                    f.write("Reasons:\n")
                    for r in result["reasons"]:
                        f.write(f"  - {r}\n")
                f.write("-" * 60 + "\n\n")

        messagebox.showinfo("Report saved", f"Report saved to:\n{filepath}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedCheckerApp(root)
    root.mainloop()
