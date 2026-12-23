"""
Generate a synthetic Apple Data and Privacy export for the applePrivacyExport tests.

Every value here is fabricated: an export is one person's account, devices and IP history.
The CSVs use file and column names from Apple's File Guides
(https://privacy.apple.com/file-guides), and the names the export uses where they differ.
Covered:

  - the account zip as Apple delivers it, holding sign-ins, devices, passkeys and
    Sign in with Apple, beside an unpacked copy of one of its files, which must not give
    the same rows twice
  - account information with two trusted phone numbers and with none, N/A for a time that is not
    set, a setting that is not reported, and a value that goes in Other Fields
  - both sign-in file names, Apple ID SignOn Information and the guide's Apple Account
    Sign-In Information, with different rows, which must both be read
  - a Devices.csv with its three tables, 0 for a time that is not set, and a lost mode time
  - an Activation Lock.csv with the Mac table and the table for other devices
  - a row with more values than headings, rows cut to one value in the middle and at the end
    of a file, and a time in a layout the reader does not know, which must all be shown in
    Other Fields and leave the rows after them intact
  - the media services zip with most files in a second zip inside it, beside a loose copy of
    that second zip, which must not give the same rows twice
  - a redownload and update file whose Content Type and Item Description hold each other's
    values, which must be exchanged, and one with the guide's name and order, which must not
  - a subscription with several purchase records, out of time order, which must become one row
  - podcast episodes with and without a sign of having been played
  - a TV app file with the export's field names, the guide's, no time, and an entry that is
    not an event
  - iCloud photos zipped beside an unpacked copy of one of them, three albums, two of them
    with the same content, a photo with no details row, a details row with no photo, a second
    part with another photo of the same name, and two different photos with one name in one zip
  - iCloud Drive details unpacked, and the same kind of file inside a zip, which is not opened
  - a note with its text, two notes with the same title, a note folder with an attachment, and a
    second part with other notes of the same titles, one with the same text too, beside an
    unpacked copy of one of them
  - bookmarks, and the guide's Recently Deleted.csv
  - contact cards with a group, labels, folded lines and a photo
  - calendar events in UTC, with a zone, all day, with a zone that is not known and with an
    alarm, and a reminder
  - messaging devices, and voice memos in a second zip, one with no movie header and
    two different ones with the same name
  - iCloud usage data in a second zip, with the list that breaks its row written as the export
    writes it, an empty list, a row that cannot be put right, Pacific times in summer, in winter
    and in the hour that repeats, and a table that is not read
  - Safari usage data in a second zip, with a table title that holds commas, an hour whose
    Pacific date is the day before, a row with no city, a row with too many values and a
    bookmark table that is not read

Usage:
    python admin/test/scripts/gen_apple_privacy_synth.py output.zip

Then feed the zip to make_test_data.py.
"""
import base64
import csv
import io
import json
import struct
import sys
import warnings
import zipfile
import zlib

STAMP = (2026, 1, 1, 0, 0, 0)
ACCOUNT = "Apple Account and device information"
OTHER = "Other Data Part 1 of 2"
FEATURES = "Apple Features Using iCloud"
MEDIA = "Apple Media Services Information"
INNER = "Apple_Media_Services"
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


def account_information():
    headings = ["Apple Account Number", "Apple Account", "Create Date", "First Name", "Middle Name", "Last Name",
                "Nickname", "Language", "Last Update Date", "Last Password Change Date", "Trusted Phone Numbers 1",
                "Trusted Phone Numbers 2", "Emails", "Phones", "Official Address", "Mailing Address",
                "Shipping Address", "Payment Type", "Apple Survey", "Family Sharing", "Recovery Contacts",
                "Advanced Data Protection", "Advanced Data Protection - Device IP Address"]
    person = ["1000000001", "s***@example.com", "2010-01-02 03:04:05.678", "Synthetic", "N/A", "Person", "Synth",
              "en-NZ"]
    return csv_text([
        headings,
        [*person, "2024-02-03 04:05:06.789", "N/A", "N/A", "N/A", "s***@example.com", "*****0100",
         "1 Example Street Exampletown", "N/A", "N/A", "N/A", "true", "N/A", "0", "N/A", "N/A"],
        [*person, "2025-03-04 05:06:07.891", "2025-03-04 05:06:00.000", "*****0100", "*****0101",
         "s***@example.com", "*****0100", "2 Example Street Exampletown", "PO Box 1 Exampletown",
         "3 Example Street Exampletown", "Example Card(0001)", "true", "Yes", "1", "true", "192.0.2.10"],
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


def store_purchases():
    return csv_text([
        ["Apple Account Number", "Item Purchased Date", "Content Type", "Item Reference Number", "Item Description",
         "Container Reference Number", "Container Description", "Invoice Item Total", "Device Identifier",
         "Device Details", "Device IP Address", "Invoice Date", "Purchase Created Date", "Order Number",
         "Billing Information ID", "Payment Type", "Currency", "Purchase Chargeback?", "Refund Quantity"],
        ["1000000001", "2025-01-02T03:04:05.678Z", "iOS and tvOS Apps", "900000001", "Synthetic Notes", "", "", "",
         "SYNTHDEVICE01", "AppStore/3.0 iOS/18.1", "192.0.2.20", "", "", "SYNTHORDER1", "", "", "", "No", ""],
        ["1000000001", "2025-01-03T00:00:00Z", "In-App Purchases", "900000002", "Synthetic Coins", "900000001",
         "Synthetic Notes", "$1.99", "SYNTHDEVICE01", "AppStore/3.0 iOS/18.1", "\u2716", "01/03/2025",
         "2025-01-03T00:00:01Z", "SYNTHORDER2", "500000000000001", "Synthetic Card", "USD", "Yes", "1"],
    ])


UPDATE_HEADINGS = ["Apple ID Number", "Activity Date", "Content Type", "Item Reference Number", "Item Description",
                   "Version Text", "Seller", "Device Details", "Device IP Address", "Device Identifier"]


def store_updates_exchanged():
    return csv_text([
        UPDATE_HEADINGS,
        ["1000000001", "2025-02-01T10:00:00", "Synthetic Notes", "900000001", "iOS and tvOS Apps", "2.0.1",
         "Example Developer LLC", "AppStore/3.0 iOS/18.1", "198.51.100.20", "SYNTHDEVICE01"],
        ["1000000001", "2025-02-02T10:00:00", "Synthetic Album", "900000003", "Synthetic Unknown Type", "", "Example Label",
         "iTunes/12.0", "198.51.100.21", "SYNTHDEVICE02"],
    ])


def store_updates_guide_order():
    return csv_text([
        UPDATE_HEADINGS,
        ["1000000001", "2025-02-03T10:00:00", "Mac Apps", "900000004", "Synthetic Editor", "1.1",
         "Example Developer LLC", "MacAppStore/3.0 macOS/15.1", "198.51.100.22", "SYNTHDEVICE03"],
    ])


def subscriptions():
    headings = ["Apple Account Number", "Subscription ID", "Subscription Initiated Date", "Content Type",
                "Item Description", "Container Description", "Device Identifier", "Device IP Address",
                "Device Details", "Automatic Renewal?", "Last Automatic Renewal Disable Date",
                "Last Automatic Renewal Enabled Date", "Subscription Purchase Price",
                "Subscription Purchase Record Creation Date", "Subscription Purchase Record Last Modified Date",
                "Subscription Purchase Reference ID", "Subscription Purchase Status", "Subscription Expiration Date"]
    storage = ["1000000001", "700000001", "2024-01-01T00:00:00Z", "iCloud Storage Subscription", "Synthetic Storage",
               "", "SYNTHDEVICE01", "192.0.2.20", "iCloud/1.0", "Yes", "", "2024-01-01T00:00:00Z"]
    return csv_text([
        headings,
        storage + ["1.99", "2024-03-01T00:00:00Z", "2024-03-01T00:00:01Z", "700000000003", "4", ""],
        storage + ["0.99", "2024-01-01T00:00:00Z", "2024-01-01T00:00:01Z", "700000000001", "4", ""],
        storage + ["1.99", "2024-02-01T00:00:00Z", "2024-02-01T00:00:01Z", "700000000002", "1", ""],
        ["1000000001", "700000002", "2024-06-01T00:00:00Z", "In-App Subscription", "Synthetic Premium",
         "Synthetic Notes", "SYNTHDEVICE01", "\u2716", "AppStore/3.0 iOS/18.1", "No", "2024-07-01T00:00:00Z",
         "2024-06-01T00:00:00Z", "4.99", "2024-06-01T00:00:00Z", "2024-06-01T00:00:01Z", "700000000004", "1",
         "2024-08-01T00:00:00Z"],
        ["cut short"],
    ])


def computer_authorizations():
    return csv_text([
        ["Apple ID Number", "Device Identifier", "Device Name", "Enabled?", "Associated Date"],
        ["1000000001", "SYNTHDEVICE03", "Synthetic Laptop", "Yes", "2024-04-01T00:00:00Z"],
    ])


def push_authorizations():
    return csv_text([
        ["Apple ID Number", "Device Identifier", "Device Name", "Device Serial Number", "Associated Date",
         "Latest Device Details"],
        ["1000000001", "SYNTHDEVICE03", "Synthetic Laptop", "SYNTHSER0003", "2024-04-02T00:00:00Z",
         "MacAppStore/3.0 macOS/15.1"],
    ])


def billing():
    return csv_text([
        ["Apple Account Number", "Billing Information ID", "Active?", "Billing Information Created Date",
         "E-mail Address", "Billing First Name", "Billing Last Name", "Billing Street Address",
         "Billing Street Address 2", "Billing Address City", "Billing State/Province", "Billing Postal Code",
         "Billing Phone Area Code", "Billing Phone Number", "Billing Storefront Country", "Payment Type",
         "Device IP address", "Device Details", "Card Issuing Bank Name", "Card Number"],
        ["1000000001", "500000000000001", "Yes", "2023-01-01T00:00:00Z", "s*****@example.com", "S*******c", "P****n",
         "1 Example Street", "Unit 2", "Exampleville", "EX", "00000", "555", "***0100", "United States",
         "Synthetic Card", "203.0.113.30", "AppStore/3.0 iOS/16.1", "Example Bank", "0001"],
    ])


def tv_viewing():
    return json.dumps({"events": [
        {"stored_event": {
            "bundle_id": "com.example.stream", "brand_id": "example.brand", "timestamp": 1735787045678,
            "play_position_in_milliseconds": 3723999, "media_length_in_milliseconds": 5400000, "is_done": False,
            "media_type": "MOVIE", "content_id": "synthetic.content.1",
            "allowlisted_headers": [{"key": "model", "value": "iPad"}, {"key": "x-apple-tz", "value": "46800"}],
            "statistics": {"first_played_timestamp": 1735783445678, "last_played_timestamp": 1735787045678},
            "additional_attributes": {"device_info": [{"platform": "ipad", "manufacturer": ""}]}},
         "event_interpretation": {"media_description": "Synthetic Movie", "channel_name": "Example Stream",
                                  "readable_timestamp": "Thu Jan 02 03:04:05 GMT 2025"}},
        {"bundle_id": "com.example.other", "human_readable_brand": "Example Other", "timestamp": 1735787045000,
         "play_cursor_in_milliseconds": 0, "media_length_in_milliseconds": 1500000, "is_done": True,
         "media_type": "TV", "canonical_id": "synthetic.content.2",
         "human_readable_media_description": "Synthetic Show"},
        {"stored_event": {"bundle_id": "com.example.stream", "media_type": "TV"},
         "event_interpretation": {"media_description": "Synthetic Show Without a Time"}},
        "not an event",
    ], "user_settings": []})


def playback():
    return csv_text([
        ["Item Reference", "Item Description", "Last activity timestamp", "Playback position", "Play count",
         "Has been played?"],
        ["900000005", "Synthetic Movie", "2025-03-04T05:06:07.890Z", "1234.5", "2", "Yes"],
        ["900000006", "Synthetic Song", "2025-03-05T05:06:07Z", "0.0", "0", "No"],
    ])


def podcasts():
    return csv_text([
        ["Feed URL", "Episode ID", "Visible?", "Marked as played on", "Manually set", "Is New?", "Last played on",
         "Playback position", "Play count", "Has been played?"],
        ["https://feed.example.com/a", "SYNTHEPISODE1", "", "", "No", "Yes", "2025-03-06T05:06:07.000Z", "61.5", "0",
         "No"],
        ["https://feed.example.com/a", "SYNTHEPISODE2", "", "", "Yes", "No", "", "", "", ""],
        ["https://feed.example.com/a", "SYNTHEPISODE3", "", "", "No", "Yes", "", "0.0", "0", "No"],
        ["https://feed.example.com/a", "SYNTHEPISODE4", "", "2025-03-07T05:06:07.000Z", "Yes", "No", "", "0.0", "0",
         "No"],
    ])


def app_store_activity():
    return csv_text([
        ["Action Type", "App Store User ID", "Device Identifier", "Event Date Time", "Event Type", "Hardware Model",
         "Hardware Type", "Impressed Content Names", "Item Descriptions", "Item ID", "OS", "OS Version",
         "Page Context", "Page ID", "Page URL", "Purchase Date", "Search Tab Term", "Search Term",
         "Search Term Source", "Term", "Timezone Offset Min"],
        ["input", "1000000001", "SYNTHDEVICE04", "2025-04-01T01:02:03.456Z", "search", "iPhone17,1", "iPhone", "", "",
         "", "iOS", "18.1", "Search", "hints", "", "2025-04-01", "", "", "", "synth", "-780"],
        ["submit", "1000000001", "SYNTHDEVICE04", "1 April 2025", "search", "iPhone17,1", "iPhone",
         "not reported", "", "", "iOS", "18.1", "Search", "SearchTopResults", "https://apps.example.com/search",
         "2025-04-01", "synthetic notes", "synthetic notes", "user", "synthetic notes", "-780"],
        ["cut short"],
    ])


def png(red, green, blue):
    """A one pixel picture."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes((0, red, green, blue)), 0)) + chunk(b"IEND", b""))


def recording(created, modified, seconds):
    """The boxes of an MPEG-4 audio file that a reader of its times needs, with no sound."""
    def box(kind, data):
        return struct.pack(">I", len(data) + 8) + kind + data
    header = struct.pack(">IIIII", 0, created, modified, 1000, seconds * 1000) + bytes(80)
    return box(b"ftyp", b"M4A \x00\x00\x00\x00M4A ") + box(b"moov", box(b"mvhd", header))


PHOTO_HEADINGS = ["imgName", "fileChecksum", "favorite", "hidden", "deleted", "originalCreationDate", "viewCount",
                  "importDate"]


def photos():
    return [
        ("Photos/Photo Details.csv", csv_text([
            PHOTO_HEADINGS,
            ["SYNTH_0001.PNG", "SYNTHSUM1", "yes", "no", "no", "Wednesday January 1,2025 12:05 AM GMT", "3",
             "Thursday January 2,2025 12:06 PM GMT"],
            ["SYNTH_0004.PNG", "SYNTHSUM5", "no", "no", "no", "Friday January 3,2025 1:05 AM GMT", "0",
             "Friday January 3,2025 1:06 AM GMT"],
            ["SYNTH_0002.PNG", "SYNTHSUM2", "no", "yes", "no", "Friday August 1,2025 5:59 PM GMT", "0", "1 August 2025"],
        ])),
        ("Photos/SYNTH_0001.PNG", png(255, 0, 0)),
        ("Photos/SYNTH_0003.PNG", png(0, 255, 0)),
        ("Photos/SYNTH_0004.PNG", png(4, 4, 4)),
        ("Photos/SYNTH_0004.PNG", png(5, 5, 5)),
        ("Albums/Synthetic Trip.csv", csv_text([["Images"], ["SYNTH_0001.PNG"], ["SYNTH_0002.PNG"]])),
        ("Albums/Synthetic Other.csv", csv_text([["Images"], ["SYNTH_0001.PNG"]])),
        ("Albums/Synthetic Same.csv", csv_text([["Images"], ["SYNTH_0001.PNG"]])),
    ]


def photos_second_part():
    return [
        ("Photos/Photo Details.csv", csv_text([
            PHOTO_HEADINGS,
            ["SYNTH_0001.PNG", "SYNTHSUM4", "no", "no", "no", "Saturday March 1,2025 1:02 AM GMT", "1",
             "Saturday March 1,2025 1:03 AM GMT"],
            ["SYNTH_0002.PNG", "SYNTHSUM6", "no", "no", "no", "Sunday March 2,2025 1:02 AM GMT", "1",
             "Sunday March 2,2025 1:03 AM GMT"],
        ])),
        ("Photos/SYNTH_0001.PNG", png(0, 0, 255)),
        ("Photos/SYNTH_0002.PNG", png(2, 2, 2)),
    ]


def drive_details(title):
    return csv_text([
        ["Title", " Base Hash", " Type", " Size", " Created On", " Modified On", " Last Opened On", " Favourite",
         " Executable", " Package Signature"],
        [title, "SYNTHHASH1=", "file", "1234", "01-31-2025 10:11:12", "02-01-2025 10:11:12", "02-03-2025 04:05:06",
         "no", "no", ""],
        ["Synthetic App.pkg", "SYNTHHASH2=", "package", "99", "31-01-2025 10:11:12", "02-01-2025 10:11:12", "", "yes",
         "yes", "SYNTHSIGNATURE"],
    ])


def notes():
    return [
        ("Notes Details.csv", csv_text([
            ["Title", " Created On", " Modified On", " Pinned", " Deleted", " Drawing/Handwriting",
             " ContentHash at Import"],
            ["Synthetic list", "01-31-2025 10:11:12", "02-01-2025 10:11:12", "true", "false", "false", ""],
            ["New Note", "02-06-2025 10:11:12", "02-07-2025 10:11:12", "false", "false", "false", ""],
            ["Synthetic pair", "02-08-2025 10:11:12", "02-09-2025 10:11:12", "false", "false", "false", ""],
            ["Synthetic twin", "02-02-2025 10:11:12", "02-03-2025 10:11:12", "false", "false", "false", ""],
            ["Synthetic twin", "02-04-2025 10:11:12", "02-05-2025 10:11:12", "false", "true", "false", ""],
        ])),
        ("Notes/Synthetic list/Synthetic list.txt", "Synthetic list\n\nFirst fabricated line\nSecond, with a comma\n"),
        ("Notes/Synthetic list/Attachment.png", png(9, 9, 9)),
        ("Notes/New Note/New Note.txt", "New Note\n"),
        ("Notes/New Note/Attachment.png", png(8, 8, 8)),
        ("Notes/Synthetic pair/Synthetic pair.txt", "Synthetic pair\n"),
        ("Notes/Synthetic pair/Attachment.png", png(6, 6, 6)),
        ("Notes/Synthetic twin/Synthetic twin.txt", "Synthetic twin\nOne of two\n"),
    ]


def notes_second_part():
    return [
        ("Notes Details.csv", csv_text([
            ["Title", " Created On", " Modified On", " Pinned", " Deleted", " Drawing/Handwriting",
             " ContentHash at Import"],
            ["New Note", "03-03-2025 10:11:12", "03-04-2025 10:11:12", "false", "false", "false", ""],
            ["Synthetic pair", "03-05-2025 10:11:12", "03-06-2025 10:11:12", "false", "false", "false", ""],
            ["Synthetic pair", "03-07-2025 10:11:12", "03-08-2025 10:11:12", "false", "false", "false", ""],
            ["Synthetic list", "03-01-2025 10:11:12", "03-02-2025 10:11:12", "false", "false", "false", ""],
        ])),
        ("Notes/New Note/New Note.txt", "New Note\n"),
        ("Notes/New Note/Attachment.png", png(7, 7, 7)),
        ("Notes/Synthetic pair/Synthetic pair.txt", "Synthetic pair\n"),
        ("Notes/Synthetic list/Synthetic list.txt", "Another note with the same title\n"),
        ("Notes/Synthetic list/Attachment.zip", b"not a zip"),
    ]


def bookmarks():
    return csv_text([
        ["Title", "URL", "modifiedOn", "favorite", "deleted"],
        ["Synthetic Site", "https://www.example.com/", "Tuesday August 26,2025 5:59 PM GMT", "yes", "no"],
    ])


def deleted_bookmarks():
    return csv_text([
        ["Name", "Folder", "Deleted On", "URL"],
        ["Synthetic Old Site", "Synthetic Folder", "2025-08-27", "https://old.example.com/"],
    ])


def contacts():
    photo = base64.b64encode(png(1, 2, 3)).decode()
    return [
        ("vCards/Synthetic Person.vcf", "\r\n".join([
            "BEGIN:VCARD", "VERSION:3.0", "PRODID:-//Example//Synthetic//EN", "N:Person;Synthetic;;;",
            "FN:Synthetic Person", "ORG:Example\\, Inc.;Testing", "TEL;type=CELL;type=VOICE;type=pref:(555) 555-0100",
            "item1.TEL:555-0101", "item1.X-ABLabel:_$!<School>!$_",
            "item2.EMAIL;type=INTERNET;type=pref:synthetic@example.com", "item2.X-ABLabel:_$!<Home>!$_",
            "item3.ADR;type=WORK;type=pref:;;1 Example Street\\nUnit 2;Example", " ville;EX;00000;United States",
            "item3.X-ABADR:us", "NOTE:First line\\nsecond line", "BDAY:1990-01-02",
            "PHOTO;X-ABCROP-RECTANGLE=ABClipRect_1&0&0&1&1&AAAA==;BASE64:" + photo[:40], " " + photo[40:],
            "REV:2025-01-02T03:04:05Z", "UID:AAAA-0001", "X-IMAGETYPE:PHOTO", "END:VCARD", ""])),
        ("vCards/Synthetic Company.vcf", "\r\n".join([
            "BEGIN:VCARD", "VERSION:3.0", "N:;;;;", "FN:Synthetic Company", "X-ABShowAs:COMPANY",
            "PHOTO;BASE64:not base64", "REV:yesterday", "UID:AAAA-0002", "END:VCARD", ""])),
        ("Groups/Synthetic Team.vcf", "\r\n".join([
            "BEGIN:VCARD", "VERSION:3.0", "N:Synthetic Team", "FN:Synthetic Team", "X-ADDRESSBOOKSERVER-KIND:group",
            "X-ADDRESSBOOKSERVER-MEMBER:urn:uuid:aaaa-0001", "REV:2025-01-02T03:04:06Z", "UID:AAAA-0003",
            "END:VCARD", ""])),
    ]


def calendar():
    return "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Example//Synthetic//EN",
        "BEGIN:VEVENT", "UID:SYNTHEVENT1", "DTSTAMP:20250101T000000Z", "CREATED:20250101T000000Z",
        "LAST-MODIFIED:20250102T000000Z", "DTSTART;TZID=America/New_York:20250701T090000",
        "DTEND;TZID=America/New_York:20250701T100000", "SUMMARY:Synthetic meeting\\, weekly",
        "LOCATION:Room 1", "RRULE:FREQ=WEEKLY;COUNT=4",
        "EXDATE;TZID=America/New_York:20250708T090000", "STATUS:CONFIRMED",
        'ORGANIZER;CN="Person, Synthetic";EMAIL=synthetic@example.com:mailto:synthetic@example.com',
        "ATTENDEE;CN=Other Person;CUTYPE=INDIVIDUAL;EMAIL=other@example.com;PARTSTAT=DEC", " LINED:/synthetic/principal/",
        "ATTENDEE;PARTSTAT=ACCEPTED:mailto:third@example.com", "END:VEVENT",
        "BEGIN:VEVENT", "UID:SYNTHEVENT2", "DTSTART:20250702T010203Z", "DTEND:20250702T020203Z",
        "SUMMARY:Synthetic call", "DESCRIPTION:Line one\\nline two",
        "BEGIN:VALARM", "DESCRIPTION:Alarm text", "TRIGGER:-PT15M", "END:VALARM", "END:VEVENT",
        "BEGIN:VEVENT", "UID:SYNTHEVENT3", "DTSTART;VALUE=DATE:20250703", "DTEND;VALUE=DATE:20250704",
        "SUMMARY:Synthetic all day", "END:VEVENT",
        "BEGIN:VEVENT", "UID:SYNTHEVENT4", "DTSTART;TZID=Synthetic Zone:20250704T010203", "SUMMARY:Synthetic zone",
        "DURATION:PT1H", "URL:https://www.example.com/event",
        "END:VEVENT",
        "BEGIN:VTODO", "UID:SYNTHTODO1", "DUE:20250705T000000Z", "SUMMARY:Synthetic reminder", "END:VTODO",
        "END:VCALENDAR", ""])


def messaging_devices():
    return json.dumps({
        "devices": [
            {"device-name": "Synthetic Phone", "hardware-version": "iPhone17,1", "os-version": "iOS,18.5,22F76",
             "software-version": "22F76", "device-trust-level": "synthetic-level",
             "user-trust-level": "synthetic-account-level",
             "registrations": ["FaceTime", "Messenger"]},
            {"device-name": "Synthetic Laptop", "hardware-version": "Mac14,2"},
        ],
        "user-handles": ["tel:+15555550100", "mailto:synthetic@example.com"]})


def features():
    return zip_bytes([
        (f"{FEATURES}/Voice Memos/assets/Synthetic Street 1.m4a", recording(3818599200, 3818599260, 9)),
        (f"{FEATURES}/Voice Memos/assets/Synthetic Street 1.m4a", recording(3818602800, 0, 4)),
        (f"{FEATURES}/Voice Memos/assets/Synthetic Street 2.m4a", b"not a recording"),
        (f"{FEATURES}/News/News.json", "{}"),
    ])


DEVICE_HEADINGS = [
    "Accepted Terms", "Device Model", "Event Created Timestamp", "Event Type", "Hardware Version", "IP City",
    "IP Country Code", "IP Domain", "OS Version", "Platform", "Services Enabled", "Software Version",
    "UDID Number", "User Agent"]


def device_event(stamp, kind, services, *rest):
    """One raw line. The export does not escape the quotes around each service."""
    cells = ["", "synthpad1,1", stamp, kind, "SynthPad1,1", "synthville", "United States", "example.com", "26.1", "iOS"]
    ending = rest or ("SynthOS;26.1;00A000", "0" * 63 + "1", "")
    return ",".join([*(f'"{cell}"' for cell in cells), services, *(f'"{cell}"' for cell in ending)])


def usage_data():
    """The usage CSV: tables under titles, in an invented subset of the export's columns."""
    three = '"("com.example.one","com.example.two","com.example.three")"'
    headings = ",".join(DEVICE_HEADINGS)
    return "\n".join([
        "Device Events Information", headings,
        device_event("2025-07-01 17:12:13", "Login", three),
        device_event("2025-07-02 01:02:03", "Reboot", '"()"'),
        "",
        "Summary of Device Events Information", headings,
        device_event("2025-07-01 10:00:00", "Login", three),
        device_event("2025-01-15 10:00:00", "iCloud Sign Out", '"("com.example.one")"'),
        device_event("2025-11-02 01:00:00", "Device Name Change", '""'),
        device_event("2025-01-16 10:00:00", "Reboot", '"unclear"', "extra", "SynthOS;26.1", "1", ""),
        "",
        "Keychain Feature Events",
        "Application,Device GUID,Device Model,Device Status,Event Count,Event Type,IP City,IP Country Code,IP Domain,"
        "Keychain Device Status,Last Event Timestamp,OS Version,Record ID",
        "securityd,SYNTH-GUID-1,synthbook1,Synthetic status,3,Modify,synthville,United States,example.com,16,"
        "2025-07-01 17:00:00,26.1,SYNTH-RECORD",
        ",SYNTH-GUID-1,,,1,Add,,,,,2025-01-15 18:00:00,,SYNTH-RECORD",
        "",
        "Daily iCloud Private Relay Requests",
        "Device GUID,Device Model,First Private Relay Usage Date,IP City,OS Version,Private Relay Request Timestamp,"
        "Subscriber Type",
        "synth-guid-2,synthbook1,2025-01-01,synthville,26.1,2025-07-01 17:00:00,Paid",
        "",
        "Hourly iCloud Private Relay Requests",
        "Device GUID,Device Model,Enablement Source,OS Version,Private Relay Request Timestamp,"
        "Private Relay Tokens Granted,Subscriber Type",
        "SYNTH-GUID-2,SynthBook1,Synthetic source,26.1,2025-07-01 17:12:13,12,Paid",
        "",
        "Escrow Events for Accounts with Two-Factor Authentication",
        "Asset Identifier,Device Model,Escrow Status,Event Created Timestamp,Event Status,Event Type,OS Version,"
        "Password Recovery,Platform,Remaining Attempts,Type Of Action",
        "synthetic.asset,synthpad1,0,2025-07-01 17:12:14,success,Add Device,26.1,false,iOS,,",
        "synthetic.asset,synthpad1,-1,2025-07-01 17:12:15,fail,,26.1,false,iOS,9,Synthetic action",
        "",
        "iCloud Advanced Data Protection Status",
        "Event Created Timestamp,iCloud Advanced Data Protection Record Status",
        "2025-07-01 17:12:13,record_exists",
        ""])


def safari_usage_data():
    """The Safari usage CSV, in an invented subset of the export's columns."""
    return "\n".join([
        "Safari Bookmarks, Bookmark Folders Events, Settings, and User Activity with and without Safari Syncing",
        "Application,Device GUID,Device Model,Event Created Timestamp,Event Record ID,Event Type,IP City,"
        "IP Country Code,IP Domain,OS Version",
        "SafariShared.CloudTabs,SYNTH-GUID-1,synthbook1,2025-07-02 03:12:13,SYNTH-RECORD,Modify,synthville,"
        "United States,,26.1",
        "SafariShared.Settings,SYNTH-GUID-3,synthpad1,2025-07-02 04:05:06,SYNTH-RECORD,Add,synthville,"
        "United States,example.com,26.1",
        "",
        "Summary of Bookmarks and Bookmark Folders Events",
        "Application,Bookmark ID,Device GUID,Device Model,Event Count,Event Type,Last Event Timestamp,OS Version",
        "SafariShared.WBSCloudBookmarksStore,SYNTH-BOOKMARK,SYNTH-GUID-1,synthbook1,1,Modify Bookmark,"
        "2025-07-01 17:00:00,26.1",
        "",
        "Summary of Safari Records Events",
        "Application,Device GUID,Device Model,Event Date,Event Hour,Event Type,IP City,IP Country Code,OS Version,"
        "Record ID",
        "SafariShared.CloudTabs,SYNTH-GUID-1,synthbook1,2025-07-01,2025-07-02 03:00:00,Modify,synthville,"
        "United States,26.1,SYNTH-RECORD",
        "SafariShared.Settings,SYNTH-GUID-3,synthpad1,2025-01-15,2025-01-15 18:00:00,Add,,,26.1,SYNTH-RECORD",
        "Safari,SYNTH-GUID-1,synthbook1,2025-01-15,2025-01-15 19:00:00,Add,synthville,United States,26.1,"
        "SYNTH-RECORD,one value too many",
        ""])


def under(folder, files):
    return [(f"{folder}/{name}", data) for name, data in files]


def zip_bytes(members):
    """A zip of the members, in order. A name given twice is stored twice, as the export does."""
    buf = io.BytesIO()
    with warnings.catch_warnings(), zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as archive:
        warnings.filterwarnings("ignore", message="Duplicate name")
        for name, data in members:
            archive.writestr(zipfile.ZipInfo(name, STAMP), data)
    return buf.getvalue()


def media_files():
    history = f"{INNER}/Stores Activity/Account and Transaction History"
    return zip_bytes([
        (f"{history}/Store Transaction Purchase and Free Apps History.csv", store_purchases()),
        (f"{history}/Subscription History.csv", subscriptions()),
        (f"{history}/Customer Device History - Computer Authorizations.csv", computer_authorizations()),
        (f"{history}/Customer Device History - Push Notification Authorization.csv", push_authorizations()),
        (f"{INNER}/Apple Media Services/Billing Information History.csv", billing()),
        (f"{INNER}/Stores Activity/Apple TV and Podcast Information/TV App Favorites and Activity.json", tv_viewing()),
        (f"{INNER}/Stores Activity/Apple TV and Podcast Information/Podcasts Playstate.csv", podcasts()),
        (f"{INNER}/Stores Activity/Play Position Information/Playback Activity.csv", playback()),
        (f"{INNER}/Stores Activity/Other Activity/App Store Click Activity.csv", app_store_activity()),
    ])


def build():
    return zip_bytes([
        (f"{FOLDER}/{MEDIA}.zip", zip_bytes([
            (f"{MEDIA}/{INNER}.zip", media_files()),
            (f"{MEDIA}/Update and Redownload History/iTunes and App-Book Re-download and Update History.csv",
             store_updates_exchanged()),
        ])),
        (f"{FOLDER}/{MEDIA}/{INNER}.zip", media_files()),
        (f"{FOLDER}/{MEDIA}/Store Redownload and Update History.csv", store_updates_guide_order()),
        (f"{FOLDER}/{ACCOUNT}.zip", zip_bytes([
            (f"{ACCOUNT}/Apple Account Information.csv", account_information()),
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
            (f"{OTHER}/Devices Registered with Apple Messaging.json", messaging_devices()),
            (f"{OTHER}/{FEATURES}.zip", features()),
            (f"{OTHER}/other-data-iCloudUsageData Set-1.zip", zip_bytes([("iCloudUsageData Set1.csv", usage_data())])),
        ])),
        (f"{FOLDER}/iCloud Photos Part 1 of 2.zip", zip_bytes(under("iCloud Photos Part 1 of 2", photos()))),
        (f"{FOLDER}/iCloud Photos Part 1 of 2/Photos/SYNTH_0003.PNG", png(0, 255, 0)),
        *under(f"{FOLDER}/iCloud Photos Part 2 of 2", photos_second_part()),
        (f"{FOLDER}/iCloud Drive Part 1 of 2/Drive/Drive Details.csv", drive_details("Synthetic File.txt")),
        (f"{FOLDER}/iCloud Drive Part 2 of 2.zip", zip_bytes([
            ("iCloud Drive Part 2 of 2/Drive/Drive Details.csv", drive_details("Synthetic Not Opened.txt"))])),
        (f"{FOLDER}/iCloud Notes Part 1 of 2.zip", zip_bytes(under("iCloud Notes Part 1 of 2", notes()))),
        *under(f"{FOLDER}/iCloud Notes Part 1 of 2", notes()[1:2]),
        *under(f"{FOLDER}/iCloud Notes Part 2 of 2", notes_second_part()),
        (f"{FOLDER}/iCloud Bookmarks.zip", zip_bytes([
            ("iCloud Bookmarks/iCloud Bookmarks/Bookmarks_1.csv", bookmarks()),
            ("iCloud Bookmarks/iCloud Bookmarks/Recently Deleted.csv", deleted_bookmarks()),
            ("iCloud Bookmarks/safari-iCloudUsageData Set-1.zip",
             zip_bytes([("iCloudUsageData Set1.csv", safari_usage_data())]))])),
        (f"{FOLDER}/iCloud Contacts.zip", zip_bytes(under("iCloud Contacts", contacts()))),
        (f"{FOLDER}/iCloud Calendars and Reminders.zip", zip_bytes([
            ("iCloud Calendars and Reminders/Synthetic Calendar.ics", calendar())])),
    ])


if __name__ == "__main__":
    with open(sys.argv[1], "wb") as output:
        output.write(build())
