import re
import shutil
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

    ttk.Button(frame, text="Apply", command=apply).grid(
        row=5, column=0, columnspan=2, sticky="we", pady=(16, 0)
    )

    root.mainloop()


if __name__ == "__main__":
    main()