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
  - the media services zip with most files in a second zip inside it, beside a loose copy of
    that second zip, which must not give the same rows twice
  - a redownload and update file whose Content Type and Item Description hold each other's
    values, which must be exchanged, and one with the guide's name and order, which must not
  - a subscription with several purchase records, out of time order, which must become one row
  - podcast episodes with and without a sign of having been played
  - a TV app file with the export's field names, the guide's, no time, and an entry that is
    not an event

Usage:
    python admin/test/scripts/gen_apple_privacy_synth.py output.zip

Then feed the zip to make_test_data.py.
"""
import csv
import io
import json
import sys
import zipfile

STAMP = (2026, 1, 1, 0, 0, 0)
ACCOUNT = "Apple Account and device information"
OTHER = "Other Data Part 1 of 2"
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


def zip_bytes(members):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as archive:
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
