"""
Generate a synthetic return for the netflixArchive Devices test case.

Every value here is fabricated. A Netflix production is subscriber data, and the Google
return it can arrive next to is too, so neither can be committed or sanitised into a
fixture. The case only has to hold the two file shapes the Devices artifact has to tell
apart:

  - a Netflix Devices.csv, whose header has an Esn column
  - a Google Play Store Devices.csv (header Device Name,Manufacturer) in the folder layout
    from issue #702, which matches the same **/Devices.csv pattern and must not be read
    as Netflix data

Usage:
    python admin/test/scripts/gen_netflix_synth.py [output_dir]

Then zip the result and feed it to make_test_data.py to regenerate the committed fixture:
    python admin/test/scripts/make_test_data.py netflixArchive --case SYNTH001 --input <zip>
"""
import csv
import os
import shutil
import sys

BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "synth_return")
if os.path.exists(BASE):
    shutil.rmtree(BASE)


def write_csv(rows, *parts):
    path = os.path.join(BASE, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerows(rows)


write_csv([
    ("Profile Name", "Esn", "Device Type", "Acct First Playback Date", "Acct Last Playback Date"),
    ("Synthetic Profile", "SYNTH-ESN-0001", "Example Smart TV",
     "2024-01-02 03:04:05", "2024-06-07 08:09:10"),
    ("Synthetic Profile", "SYNTH-ESN-0002", "Example Phone",
     "2024-02-03 04:05:06", ""),
], "netflix", "DEVICES", "Devices.csv")

write_csv([
    ("Device Name", "Manufacturer"),
    ("Fictional tablet", "Example Manufacturer"),
], "return", "SyntheticGooglePlayStore.Devices_001", "Google Play Store", "Devices.csv")

print(f"Synthetic return written to {BASE}")
