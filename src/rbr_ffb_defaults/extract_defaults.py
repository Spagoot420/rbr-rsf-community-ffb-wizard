# This code is not used in the actual application.
# It merely exists to extract car IDs, matching names and current ffb settings to accellerate the dev process

import re
from statistics import mean

loc = "C:/Games/Richard Burns Rally/rallysimfans_personal.ini"

with open(loc, 'r') as file:
    data = file.read()
    all_segments = data.split("\n\n")

    for s in all_segments:
        if s[:4] == "[car":

            # grabbing car no
            match = re.search(r"^\[car(\d+)\]", s, re.MULTILINE)
            car_id = int(match.group(1)) if match else None

            # grabbing car name
            match = re.search(r"^name[ \t]*=[ \t]*(.*?)[ \t]*$", s, re.MULTILINE)
            car_name = match.group(1) if match and match.group(1) else None

            # grabbing ffb sensitivity
            pattern = r"^forcefeedbacksensitivity(?:tarmac|gravel|snow)[ \t]*=[ \t]*(\d+)[ \t]*$"
            values = [int(v) for v in re.findall(pattern, s, re.MULTILINE)]
            ffb_avg = int(mean(values)) if values else None

            if ffb_avg:
                print(f'    "{car_id}":{ffb_avg},   # {car_name}')