import re
import csv
import shutil
import subprocess
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

DEFAULT_DIR = "C:/Games/Richard Burns Rally"
INI_NAME = "rallysimfans_personal.ini"

# FFB sensitivity defaults per car (collected on a moza R9)
# key of the dict = car id; value is the ffb sens
BASELINE = {
    "88": 615,   # Ford Fiesta Rally3
    "106": 720,  # Skoda Fabia RS Rally2
    "46": 220,   # Wartburg 353 W 460 GrpA
    "74": 403,   # Mazda 323 BF 4WD Turbo GrpA
    "73": 496,   # Lancia Delta HF 4WD GrpA
    "108": 496,  # Renault Clio Rally3
    "92": 634,   # Ford Fiesta Mk VI S2000
    "49": 574,   # Mitsubishi Lancer Evo II GrpA
    "84": 358,   # Lancia Stratos HF Grp4
    "91": 634,   # Abarth Grande Punto S2000
    "100": 261,  # Fiat 131 Abarth Grp4
    "85": 496,   # Peugeot 208 Rally4
}

OVERWRITE = True  # False = only fill in empty or missing values
SURFACES = ("tarmac", "gravel", "snow")


BLOCKING_PROCESSES = ("RSFLauncher", "RichardBurnsRally")


def ensure_not_running():
    """Raise if the launcher or the game is running, or if that can't be checked."""
    try:
        output = subprocess.run(
            ["tasklist", "/fo", "csv", "/nh"],
            capture_output=True, text=True, errors="replace", check=True, timeout=15,
            stdin=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).stdout
    except (OSError, subprocess.SubprocessError) as e:
        raise RuntimeError(f"Could not check for running processes, so nothing was changed.\n\n{e}")

    names = [row[0] for row in csv.reader(output.splitlines()) if row]
    messagebox.showinfo("Processes", names)
    running = sorted({
        name for name in names
        if any(p.lower() in name.lower() for p in BLOCKING_PROCESSES)
    })
    if running:
        raise RuntimeError(
            "Please close the following first and try again:\n\n"
            + "\n".join(running)
            + "\n\nNo files were changed."
        )


def apply_default(section, value):
    for surface in SURFACES:
        key = f"forcefeedbacksensitivity{surface}"
        pattern = re.compile(rf"^{key}[ \t]*=[ \t]*(.*)$", re.MULTILINE)
        match = pattern.search(section)

        if not match:
            # add the line after the last non-empty line, keep trailing blank lines
            body = section.rstrip()
            trailing = section[len(body):]
            section = f"{body}\n{key}={value}{trailing}"
        elif OVERWRITE or not match.group(1).strip():
            section = pattern.sub(f"{key}={value}", section, count=1)

    return section


def update_file(loc, factor):
    ensure_not_running()

    with open(loc, "r") as file:
        data = file.read()

    sections = re.split(r"(?m)^(?=\[)", data)

    for i, section in enumerate(sections):
        match = re.match(r"\[car(\d+)\]", section)
        if not match:
            continue

        car_id = str(int(match.group(1)))
        if car_id in BASELINE:
            sections[i] = apply_default(section, round(BASELINE[car_id] * factor))

    new_data = "".join(sections)

    if new_data == data:
        return "Nothing to change"

    backup = f"{loc}.{datetime.now():%Y%m%d_%H%M%S_%f}.bak"
    shutil.copy2(loc, backup)

    with open(loc, "w") as file:
        file.write(new_data)

    return f"File updated, backup saved to:\n{backup}"


def restore_file(loc, backup):
    ensure_not_running()

    message = f"Restored {Path(backup).name}"

    # keep the current file, so a restore can be undone as well
    if loc.is_file():
        current = f"{loc}.{datetime.now():%Y%m%d_%H%M%S_%f}.bak"
        shutil.copy2(loc, current)
        message += f"\n\nThe previous file was saved to:\n{current}"

    shutil.copyfile(backup, loc)
    return message


def find_backups(folder):
    """Return [(label, path)] of backups made by this tool, newest first."""
    pattern = re.compile(rf"{re.escape(INI_NAME)}\.(\d{{8}}_\d{{6}})(?:_(\d{{6}}))?\.bak")
    found = []
    if not folder.is_dir():
        return found

    for path in folder.iterdir():
        match = pattern.fullmatch(path.name)
        if not match or not path.is_file():
            continue
        try:
            date = datetime.strptime(match.group(1), "%Y%m%d_%H%M%S")
        except ValueError:
            continue
        date = date.replace(microsecond=int(match.group(2) or 0))
        found.append((date, path))

    found.sort(reverse=True)
    return [(f"{date:%d.%m.%Y  %H:%M:%S}", path) for date, path in found]


def pick_backup(root, backups):
    """Show a list of backups, return the chosen path or None."""
    dialog = tk.Toplevel(root)
    dialog.title("Restore Backup")
    dialog.resizable(False, False)
    dialog.transient(root)

    frame = ttk.Frame(dialog, padding=12)
    frame.grid()

    ttk.Label(frame, text="Choose a backup (newest first)").grid(row=0, column=0, columnspan=3, sticky="w")
    listbox = tk.Listbox(frame, width=32, height=10, exportselection=False)
    listbox.grid(row=1, column=0, columnspan=2, pady=(6, 0))
    scrollbar = ttk.Scrollbar(frame, command=listbox.yview)
    scrollbar.grid(row=1, column=2, sticky="ns", pady=(6, 0))
    listbox.configure(yscrollcommand=scrollbar.set)
    listbox.insert("end", *(label for label, _ in backups))
    listbox.selection_set(0)

    chosen = None

    def confirm(*_):
        nonlocal chosen
        selection = listbox.curselection()
        if selection:
            chosen = backups[selection[0]][1]
            dialog.destroy()

    ttk.Button(frame, text="Restore", command=confirm).grid(row=2, column=0, sticky="we", pady=(12, 0))
    ttk.Button(frame, text="Cancel", command=dialog.destroy).grid(
        row=2, column=1, columnspan=2, sticky="we", padx=(6, 0), pady=(12, 0)
    )
    listbox.bind("<Double-Button-1>", confirm)
    dialog.bind("<Return>", confirm)
    dialog.bind("<Escape>", lambda _: dialog.destroy())

    dialog.wait_visibility()
    dialog.grab_set()
    listbox.focus_set()
    root.wait_window(dialog)
    return chosen


def main():
    root = tk.Tk()
    root.title("RBR FFB Sensitivity")
    root.resizable(False, False)

    frame = ttk.Frame(root, padding=12)
    frame.grid()

    directory = tk.StringVar(value=DEFAULT_DIR)
    factor = tk.StringVar(value="1.00")

    def browse():
        path = filedialog.askdirectory(initialdir=directory.get())
        if path:
            directory.set(path)

    def apply():
        try:
            value = float(factor.get().replace(",", "."))
        except ValueError:
            value = -1
        if not 0 <= value <= 10:
            messagebox.showerror("Invalid factor", "Factor must be a number between 0 and 10.")
            return

        loc = Path(directory.get()) / INI_NAME
        if not loc.is_file():
            messagebox.showerror("File not found", f"Could not find {INI_NAME} in:\n{directory.get()}")
            return

        try:
            messagebox.showinfo("Done", update_file(loc, value))
        except Exception as e:
            messagebox.showerror("Error", f"{type(e).__name__}: {e}")

    def restore():
        # check before showing the list, restore_file checks again right before writing
        try:
            ensure_not_running()
        except RuntimeError as e:
            messagebox.showerror("Error", str(e))
            return

        folder = Path(directory.get())
        backups = find_backups(folder)
        if not backups:
            messagebox.showerror("No backups", f"Could not find any backups of {INI_NAME} in:\n{directory.get()}")
            return

        path = pick_backup(root, backups)
        if not path:
            return

        if not messagebox.askokcancel(
            "Restore backup",
            f"Replace {INI_NAME} with {Path(path).name}?\n\nA backup of the current file will be created first.",
        ):
            return

        try:
            messagebox.showinfo("Done", restore_file(folder / INI_NAME, path))
        except Exception as e:
            messagebox.showerror("Error", f"{type(e).__name__}: {e}")

    ttk.Label(frame, text="Game directory").grid(row=0, column=0, sticky="w")
    ttk.Entry(frame, textvariable=directory, width=40).grid(row=1, column=0, sticky="we")
    ttk.Button(frame, text="Browse...", command=browse).grid(row=1, column=1, padx=(6, 0))

    ttk.Label(frame, text="Factor").grid(row=2, column=0, sticky="w", pady=(12, 0))
    def typed_value():
        try:
            return float(factor.get().replace(",", "."))
        except ValueError:
            return None

    def on_slide(position):
        current = typed_value()
        if current is None or abs(min(max(current, 0), 10) - float(position)) > 0.006:
            factor.set(f"{float(position):.2f}")

    def on_type(*_):
        current = typed_value()
        if current is not None and 0 <= current <= 10:
            slider.set(current)

    slider = tk.Scale(
        frame, from_=0, to=10, resolution=0.01,
        orient="horizontal", showvalue=False,
    )
    slider.set(1.0)
    slider.grid(row=3, column=0, sticky="we")
    root.update_idletasks()
    slider.configure(command=on_slide)
    factor.trace_add("write", on_type)
    ttk.Spinbox(
        frame, textvariable=factor, from_=0, to=10, increment=0.05, width=8, format="%.2f",
    ).grid(row=3, column=1, padx=(6, 0))

    ttk.Label(
        frame,
        text=(
            "Factor of 1 = our recommendation for a Moza R9. If your wheelbase has lower torque, "
            "reduce the factor and vice versa for stronger wheelbases. Keep in mind that RBRs FFB "
            "sensitivity is NOT linear. A factor of 0.5 more than halves the strength of the felt feedback"
        ),
        wraplength=360, justify="left",
    ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(6, 0))

    ttk.Button(frame, text="Create backup and apply", command=apply).grid(
        row=5, column=0, columnspan=2, sticky="we", pady=(16, 0)
    )

    ttk.Button(frame, text="Restore Backup", command=restore).grid(
        row=6, column=0, columnspan=2, sticky="we", pady=(6, 0)
    )

    root.mainloop()


if __name__ == "__main__":
    main()