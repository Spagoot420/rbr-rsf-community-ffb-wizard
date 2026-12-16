import re
import shutil
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

DEFAULT_DIR = "C:/Games/Richard Burns Rally"
INI_NAME = "rallysimfans_personal.ini"

# FFB sensitivity defaults per car (collected on a moza R9)
# key = car id; value = (car name, ffb sens)
BASELINE = {
    "88": ("Ford Fiesta Rally3", 991),
    "106": ("Skoda Fabia RS Rally2", 1200),
    "46": ("Wartburg 353 W 460 GrpA", 205),
    "74": ("Mazda 323 BF 4WD Turbo GrpA", 568),
    "73": ("Lancia Delta HF 4WD GrpA", 754),
    "108": ("Renault Clio Rally3", 754),
    "92": ("Ford Fiesta Mk VI S2000", 1029),
    "49": ("Mitsubishi Lancer Evo II GrpA", 909),
    "84": ("Lancia Stratos HF Grp4", 480),
    "91": ("Abarth Grande Punto S2000", 1029),
    "100": ("Fiat 131 Abarth Grp4", 287),
    "85": ("Peugeot 208 Rally4", 754),
    "78": ("Ford Escort Mk II RS Grp4", 480),
    "86": ("Peugeot 106 Rallye S20 GrpA", 376),
    "27": ("Citroen C2 R2 Max", 376),
    "20": ("Trabant P 800 RS GrpA", 699),
    "83": ("Alpine A110 Rally RGT", 689),
    "62": ("Aston Martin Vantage RGT", 370),
    "72": ("Audi 200 quattro GrpA", 391),
    "66": ("Audi quattro A1 GrpB", 480),
    "67": ("Audi quattro A2 GrpB", 480),
    "18": ("Audi quattro Grp4", 480),
    "68": ("Audi Sport quattro GrpB", 480),
    "99": ("BMW M1 GrpB", 718),
    "87": ("BMW M3 E30 GrpA", 535),
    "89": ("BMW M3 E36 GrpA", 205),
    "54": ("Citroen C2 GT S1600", 689),
    "69": ("Citroen C3 R5", 1029),
    "14": ("Citroen C3 WRC 2017", 1029),
    "12": ("Citroen C4 WRC 2008", 1029),
    "25": ("Citroen DS3 R1", 205),
    "32": ("Citroen DS3 R3-MAX", 689),
    "51": ("Citroen DS3 R5", 1029),
    "8": ("Citroen DS3 WRC", 1029),
    "94": ("Citroen Xsara Kit Car", 503),
    "40": ("Fiat 124 Abarth Rally RGT", 370),
    "17": ("Fiat 126 Grp2", 579),
    "97": ("Fiat Abarth 500 R3T", 689),
    "43": ("Ford Escort Mk V RS Cosworth Grp", 535),
    "71": ("Ford Fiesta Mk VIII R2", 754),
    "28": ("Ford Fiesta R2", 376),
    "37": ("Ford Fiesta R5", 1029),
    "81": ("Ford Fiesta Rally2", 1124),
    "109": ("Ford Fiesta rally3 evo", 991),
    "80": ("Ford Fiesta Rally4", 754),
    "9": ("Ford Fiesta RS WRC 2014", 1029),
    "11": ("Ford Fiesta WRC 2019", 1029),
    "55": ("Ford Focus Mk II RS WRC 2006", 1029),
    "33": ("Honda Civic Type R(FN2) R3", 689),
    "15": ("Hyundai i20 Coupe WRC 2017", 1029),
    "76": ("Hyundai i20 Coupe WRC 2020", 1029),
    "104": ("Hyundai i20 Coupe WRC 2021", 1029),
    "102": ("Hyundai i20 N Rally2", 1177),
    "38": ("Hyundai i20 R5", 1029),
    "60": ("Lada Kalina RC2 GrpA", 150),
    "41": ("Lada VFTS GrpB", 205),
    "64": ("Lotus Exige S RGT", 480),
    "101": ("Mini JCW WRC", 1173),
    "24": ("Mitsubishi Lancer Evo IX N4", 754),
    "48": ("Mitsubishi Lancer Evo IX R4", 754),
    "56": ("Mitsubishi Lancer Evo X R4", 754),
    "29": ("Opel ADAM R2", 376),
    "19": ("Opel Ascona 400 Grp4", 205),
    "65": ("Opel Manta 400 GrpB", 370),
    "70": ("Peugeot 205 T16 GrpB", 480),
    "90": ("Peugeot 207 S2000 Evolution Plus", 1029),
    "30": ("Peugeot 208 R2", 376),
    "103": ("Peugeot 208 T16 R5", 1029),
    "95": ("Peugeot 306 Maxi Kit Car", 503),
    "63": ("Porsche 911 GT3 RS (2007) RGT", 414),
    "50": ("Porsche 911 GT3 RS (2010) RGT", 414),
    "52": ("Porsche 911 SC 3.0 Grp4", 298),
    "23": ("Porsche 911 SC RS GrpB", 298),
    "44": ("Renault 5 GT Turbo GrpA", 370),
    "21": ("Renault Clio 16S Williams GrpA", 480),
    "34": ("Renault Clio III R3", 689),
    "35": ("Renault Clio IV R3T", 689),
    "93": ("Renault Clio Rally4", 754),
    "96": ("Renault Clio Rally5", 754),
    "26": ("Renault Twingo R1", 376),
    "31": ("Renault Twingo R2 Evo", 376),
    "79": ("Seat Leon Cupra R GrpN", 205),
    "61": ("Skoda 130 LR GrpB", 480),
    "58": ("Skoda 130 RS Grp2", 480),
    "39": ("Skoda Fabia R5", 1029),
    "42": ("Skoda Fabia R5 evo", 1029),
    "98": ("Skoda Fabia S2000 Evo 2", 1029),
    "82": ("Skoda Fabia WRC 2006", 1029),
    "59": ("Skoda Favorit 136 L GrpA", 480),
    "22": ("Subaru Impreza GC8 555 GrpA", 754),
    "57": ("Subaru Impreza GDA WRC2003 (S9)", 1029),
    "47": ("Subaru Impreza N14 N4", 666),
    "36": ("Subaru Impreza N15 R4", 666),
    "53": ("Toyota Celica 2000GT(ST185) GrpA", 754),
    "77": ("Toyota Celica TCT (TA64) GrpB", 617),
    "107": ("Toyota GR Yaris Rally2", 1122),
    "16": ("Toyota Yaris WRC 2018", 1029),
    "105": ("Volvo 240 Turbo GrpA", 316),
    "75": ("VW Golf II GTI 16V GrpA", 187),
    "45": ("VW Polo GTI R5", 1029),
    "10": ("VW Polo R WRC 2016", 1029),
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


def new_entry(car_id, name, value):
    lines = [
        f"[car{car_id}]",
        f"name={name}",
        "rbrvr_seat0=",
        "rbrvr_seat1=",
        "rbrvr_seat2=",
        "fulldashposition_2d=",
        "fulldashposition_vr=",
        "steeringrotation=",
        "fmod_mastervolume=",
        *(f"forcefeedbacksensitivity{surface}={value}" for surface in SURFACES),
        "setuptarmac=",
        "setupgravel=",
        "setupsnow=",
    ]
    return "\n".join(lines)


def update_file(loc, factor):
    with open(loc, "r") as file:
        data = file.read()

    sections = re.split(r"(?m)^(?=\[)", data)

    found = set()

    for i, section in enumerate(sections):
        match = re.match(r"\[car(\d+)\]", section)
        if not match:
            continue

        car_id = str(int(match.group(1)))
        if car_id in BASELINE:
            found.add(car_id)
            _, sensitivity = BASELINE[car_id]
            sections[i] = apply_default(section, round(sensitivity * factor))

    new_data = "".join(sections)

    missing = [
        new_entry(car_id, name, round(sensitivity * factor))
        for car_id, (name, sensitivity) in BASELINE.items()
        if car_id not in found
    ]
    if missing:
        existing = new_data.rstrip()
        blocks = [existing, *missing] if existing else missing
        new_data = "\n\n".join(blocks) + "\n"

    if new_data == data:
        return "Nothing to change"

    backup = f"{loc}.{datetime.now():%Y%m%d_%H%M%S_%f}.bak"
    shutil.copy2(loc, backup)

    with open(loc, "w") as file:
        file.write(new_data)

    return f"File updated, backup saved to:\n{backup}"


def restore_file(loc, backup):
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
            "sensitivity is NOT linear. A factor of 0.5 more than halves the strength of the felt feedback."
            "You can change the factor while RBR is running, but keep in mind that the change is only applied when"
            "starting a stage, not during a stage. If you are currently on a stage, you have to either finish it or retire first."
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