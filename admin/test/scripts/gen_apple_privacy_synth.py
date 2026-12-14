"""
Generate a synthetic Apple Data and Privacy export for the applePrivacyExport tests.

Every value here is fabricated: an export is one person's account, devices and IP history.
The CSVs use file and column names from Apple's File Guides
(https://privacy.apple.com/file-guides), and the names the export uses where they differ.
Covered:

  - the account zip as Apple delivers it, holding sign-ins, devices, passkeys and
    Sign in with Apple, beside an unpacked copy of one of its files, which must not give
    the same rows twice
  - both sign-in file names, Apple ID SignOn Information and the guide's Apple Account
    Sign-In Information, with different rows, which must both be read
  - a Devices.csv with its three tables, 0 for a time that is not set, and a lost mode time
  - an Activation Lock.csv with the Mac table and the table for other devices
  - a row with more values than headings, rows cut to one value in the middle and at the end
    of a file, and a time in a layout the reader does not know, which must all be shown in
    Other Fields and leave the rows after them intact

Usage:
    python admin/test/scripts/gen_apple_privacy_synth.py output.zip

Then feed the zip to make_test_data.py.
"""
import csv
import io
import sys
import zipfile

STAMP = (2026, 1, 1, 0, 0, 0)
ACCOUNT = "Apple Account and device information"
OTHER = "Other Data Part 1 of 2"
FOLDER = "Apple export"


def csv_text(rows):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    return buf.getvalue()


SIGN_IN_HEADINGS = ["Application", "Apple Account Number", "Device Identifier", "IP Address",
                    "Logged In Date", "Signon Status", "StoreFront Name"]


def sign_ins_old_name():
    return csv_text([
        SIGN_IN_HEADINGS,
        ["iCloud Account Services", "1000000001", "", "192.0.2.10", "2025-03-01T10:11:12Z", "0", ""],
        ["iTunes Music Store", "1000000001", "SYNTHDEVICE01", "198.51.100.7", "2025-03-02T23:59:59Z", "0",
         "Synthetic Person"],
        ["cut short"],
        ["FaceTime", "1000000001", "", "2001:db8::5", "2 March 2025", "0", ""],
        ["cut short at the end"],
    ])


def sign_ins_guide_name():
    return csv_text([
        SIGN_IN_HEADINGS,
        ["Game Center", "1000000001", "", "203.0.113.4", "2025-03-03T01:02:03Z", "0", "", "one value too many"],
    ])


def account_devices():
    return csv_text([
        ["Device Added Date", "Device Name", "Device Model Name", "Device Serial Number", "Device IMEI",
         "Device MEID", "Device ICCID", "Device Phone Number", "Device OS Version", "Device Time Zone",
         "Device Locale Language", "Device Last Heartbeat Timestamp", "Device Last Heartbeat IP",
         "Stolen Device Protection", "AppleCare+ slot used"],
        ["2024-05-06 07:08:09.123", "Synthetic Phone", "iPhone", "SYNTHSER0001", "*****0001", "*****0002",
         "*****0003", "*****0100", "18.5", "NZST", "en_NZ", "2025-03-01 10:11:12.5", "192.0.2.10", "Enabled", "0"],
        ["2020-01-02 03:04:05.000", "N/A", "N/A", "SYNTHSER0002", "N/A", "N/A", "N/A", "N/A", "N/A", "N/A", "N/A",
         "N/A", "N/A", "N/A", "0"],
    ])


def passkeys():
    return csv_text([
        ["Created Date", "Last Used Date", "Domain", "Device Name", "Hardware Model", "Device Serial Number",
         "Device UDID", "Device IP Address", "Credential ID", "Key ID", "Public Key"],
        ["2025-01-01 12:00:00.000", "2025-02-01 12:00:00.000", "example.com", "Synthetic Phone", "iPhone17,1",
         "*****0001", "*****UDID", "NA", "SYNTHCREDENTIAL", "1", "SYNTHPUBLICKEY"],
    ])


def sign_in_with_apple():
    return csv_text([
        ["Application", "Developer", "Consented Date", "Consented Device", "Consented OS Version", "Shared Email",
         "Forwarded Email", "Shared Info", "Sharing Indicator", "User ID"],
        ["Synthetic App iOS", "Example Developer LLC", "2024-12-25 08:00:00.000", "iPhone", "18.1",
         "s*****@privaterelay.example.com", "p*****@example.com", "name,email", "No", "000000.synthetic.0000"],
    ])


def find_my_devices():
    device = ["Device Name", "Last Known Device Name", "Device Class", "Device Model", "Device Serial Number", "UDID",
              "Product Version", "Device OS Build Version", "Device Status", "Device Timezone",
              "First Register Timestamp", "Find My iPhone Enabled Timestamp", "Last Change Timestamp",
              "Location Cache Update Timestamp", "Lost Mode Timestamp", "In Lost Mode", "Is Find My iPhone Enabled",
              "Location Services Enabled", "Paired Device (Watch)", "Apple Push Notification Token"]
    return csv_text([
        ["Devices Information"],
        device,
        ["Synthetic Phone", "", "iPhone", "iPhone17_1", "SYNTHSER0001", "SYNTHUDID0001", "18.5", "22F76",
         "Device Online", "Pacific/Auckland", "Mon May 06 07:09:09 GMT 2024", "Mon May 06 07:09:10 GMT 2024",
         "Sat Mar 01 10:11:12 GMT 2025", "Sat Mar 01 10:00:00 GMT 2025", "Sat Mar 01 10:05:00 GMT 2025", "true",
         "true", "true", "[]", "SYNTHTOKEN"],
        [],
        ["Deleted Devices Information"],
        ["Device Name", "Product Type", "Product Version", "UDID", "Delete Timestamp",
         "Find My iPhone Registration Timestamp", "Find My iPhone Enabled Timestamp",
         "Find My iPhone Disable Reason", "Passcode Set", "Apple Push Notification Token"],
        ["Synthetic Tablet", "iPad13,1", "17.0", "SYNTHUDID0002", "Wed Jan 01 00:00:01 GMT 2025",
         "Sun Jan 01 12:00:00 GMT 2023", "0", "Delete Account", "true", "SYNTHTOKEN"],
        [],
        ["Me Device Registration Information"],
        device,
        ["", "Synthetic Old Laptop", "MacBookAir", "MacBookAir7_2", "", "SYNTHUDID0003", "10.15", "",
         "Device Offline", "", "0", "0", "Fri Jan 03 04:05:06 GMT 2020", "0", "0", "false", "false", "false", "[]",
         "SYNTHTOKEN"],
        [],
    ])


def activation_lock():
    return csv_text([
        ["Mac Information"],
        ["Activation Lock Created Timestamp", "Activation Lock Updated Timestamp", "Apple Account Number", "Chip ID",
         "Device Activation Lock Status", "Device Serial Number", "Device Type", "Device UDID", "Lost Message",
         "Masked Apple Account Email Address"],
        ["Tue Jan 07 01:02:03 GMT 2025", "Wed Jan 08 01:02:03 GMT 2025", "1000000001", "0x0001", "Locked",
         "SYNTHSER0003", "mac", "SYNTHUDID0004", "", "s*****@example.com"],
        [],
        ["iPhone/iPad/Watch/iPod/VisionPro Information"],
        ["Activation Unlock Eligible", "Apple Account Number", "Device Activation Lock Status",
         "Device MDM Lock Status", "Device Serial Number", "First Unbrick Timestamp", "IMEI1", "IMEI2",
         "Last Modified Timestamp", "Lost Message", "Masked Apple Account Email Address", "MEID", "Product Type"],
        ["true", "1000000001", "Locked", "false", "SYNTHSER0001", "Mon May 06 07:00:00 GMT 2024", "000000000000001",
         "000000000000002", "Mon May 06 07:09:11 GMT 2024", "Call 555-0100", "s*****@example.com", "00000000000001",
         "iPhone17,1"],
    ])


def zip_bytes(members):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in members:
            archive.writestr(zipfile.ZipInfo(name, STAMP), data)
    return buf.getvalue()


def build():
    return zip_bytes([
        (f"{FOLDER}/{ACCOUNT}.zip", zip_bytes([
            (f"{ACCOUNT}/Apple ID SignOn Information.csv", sign_ins_old_name()),
            (f"{ACCOUNT}/Apple Account Sign-In Information.csv", sign_ins_guide_name()),
            (f"{ACCOUNT}/Apple ID Device Information.csv", account_devices()),
            (f"{ACCOUNT}/Passkeys Information.csv", passkeys()),
            (f"{ACCOUNT}/Apps Using Sign In with Apple.csv", sign_in_with_apple()),
        ])),
        (f"{FOLDER}/{ACCOUNT}/Apple ID SignOn Information.csv", sign_ins_old_name()),
        (f"{FOLDER}/{OTHER}.zip", zip_bytes([
            (f"{OTHER}/Find My Usage Data/Devices.csv", find_my_devices()),
            (f"{OTHER}/Find My Usage Data/Activation Lock.csv", activation_lock()),
        ])),
    ])


if __name__ == "__main__":
    with open(sys.argv[1], "wb") as output:
        output.write(build())
