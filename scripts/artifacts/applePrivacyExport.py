"""Account, device, store and viewing records from an Apple Data and Privacy export (privacy.apple.com).

The export comes as zips named for an app or service, and a service can be split into
numbered parts. The Apple Media Services zip holds most of its files in a second zip,
Apple_Media_Services.zip. The artifacts accept the zips as downloaded, or the folders they
unpack to. A file that is present in more than one form is read once.

Field meanings come from Apple's File Guides (https://privacy.apple.com/file-guides):
Apple Account Sign-In Information (September 2026), Apple Account Device Information
(November 2026), Passkeys Information (September 2023), Apps Using Sign In With Apple
(October 2024), Devices (September 2025), Activation Lock (September 2025), Store
Transaction Purchase and Free Apps Download History (April 2026), Store Redownload and
Update History (May 2019), Subscription History (February 2026), Customer Device History
(April and May 2019), Billing Information History (January 2026), TV App Favorites and
Activity (May 2019), Playback Activity (May 2019), Podcasts Playstate (April 2019) and App
Store Click Activity (October 2026).
"""

__artifacts_v2__ = {
    "applePrivacySignIns": {
        "name": "Apple Privacy Export - Account Sign-Ins",
        "description": "Sign-in records for an Apple Account, with the Apple app or service, IP address and device identifier, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the account sign-in CSV, either inside the Apple Account and device information zip as downloaded or unpacked. Logged In Date is read as UTC; the file marks it with a Z. Apple's guide says the file includes sign-in dates for the last 18 months. Do not read that as a limit on the dates in the file. Device Identifier is blank on rows where the file has no value. Signon Status is reported as stored: Apple's guide says the field records whether the sign-in succeeded but does not list its values, so 0 is not established here as success or failure. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it.",
        "paths": (
            '*/Apple*Sign[-Oo]*Information*.csv',
            '*/Apple*[Dd]evice [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "log-in",
    },
    "applePrivacyAccountDevices": {
        "name": "Apple Privacy Export - Account Devices",
        "description": "Devices listed for an Apple Account, with identifiers and the last connection to Apple's authentication servers, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the account device CSV, either inside the Apple Account and device information zip as downloaded or unpacked. Apple's guide describes these as devices that are, or recently have been, used with the account. Device Added Date is when the device was added to the account and authenticated, and the last heartbeat is the most recent connection to Apple's authentication servers. The file states no time zone; the times are read as UTC, which Apple's support page (https://support.apple.com/en-us/102208) gives as the time standard of the export. Apple's guide says IMEI, MEID, ICCID and phone number are obfuscated; they are reported as stored. N/A is the file's own text. A time the file gives as N/A is shown blank. Other Fields lists every remaining column that has a value, including model name and phone number, leaving out blank, N/A, NA and 0. The file does not name the account it belongs to, so process one account's export at a time.",
        "paths": (
            '*/Apple ID Device Information*.csv',
            '*/Apple Account Device Information*.csv',
            '*/Apple*[Dd]evice [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "smartphone",
    },
    "applePrivacyFindMyDevices": {
        "name": "Apple Privacy Export - Find My Devices",
        "description": "Find My device records for an Apple Account, with identifiers, registration times and status, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Find My Usage Data/Devices.csv, either inside an Other Data zip as downloaded or unpacked. The file holds several tables. File Section is the title of the table each row came from, as stored, or the file name when a table has no title line. Apple's guide says that for Me device registration the file lists devices that were only registered within Find My Friends. The same device can be in both tables, with its UDID written in a different case and with or without dashes. Deleted devices are in a separate artifact. Location Cache Update is when the cache was updated with a location for the device; it is not a location, and the guide says the Location column itself is encrypted. Other Fields lists every remaining column that has a value, which is where lost mode, wipe, passcode, repair and paired accessory details appear when they hold a value. It leaves out blank, N/A, NA, 0, false and []. A field missing there held one of those values or is not in the file. A time the file gives as 0 is shown blank. The two Apple Push Notification Token columns are not reported, except in a row shown whole because it does not line up with its headings. The Apple Account Email Address column can be blank; when it has a value it is in Other Fields. Process one account's export at a time.",
        "paths": (
            '*/Find My Usage Data/Devices*.csv',
            '*/Other [Dd]ata*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "map-pin",
    },
    "applePrivacyFindMyDeleted": {
        "name": "Apple Privacy Export - Find My Deleted Devices",
        "description": "Devices deleted from an Apple Account, with the deletion time and reason Find My was disabled, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the Deleted Devices Information table of Find My Usage Data/Devices.csv, either inside an Other Data zip as downloaded or unpacked. Apple's guide describes the table as devices deleted from the account. Find My Disable Reason is Apple's text as stored; the guide does not list its values. A time the file gives as 0, N/A or blank is shown blank. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it. Apple Push Notification Token is not reported.",
        "paths": (
            '*/Find My Usage Data/Devices*.csv',
            '*/Other [Dd]ata*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "trash-2",
    },
    "applePrivacyActivationLock": {
        "name": "Apple Privacy Export - Activation Lock",
        "description": "Activation Lock status, times and device identifiers for an Apple Account's devices, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Find My Usage Data/Activation Lock.csv, either inside an Other Data zip as downloaded or unpacked. Apple's guide lists two tables, one for Macs and one for iPhone, iPad, Watch, iPod and Vision Pro. The second is read from the field names in the guide and has not been run on a real file. Its Last Modified Timestamp, which the guide defines as when the record was last modified, goes in Lock Updated, and its Product Type in Device Type. The guide lists no Device UDID or lock created time for it, so those are blank. Its IMEI, MEID, MDM lock and unbrick fields go in Other Fields. File Section names the table each row came from, or the file when a table has no title line. Other Fields also carries the chip identifiers, and a lost mode message when one is set. It leaves out blank, N/A, NA and 0.",
        "paths": (
            '*/Find My Usage Data/Activation Lock*.csv',
            '*/Other [Dd]ata*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "lock",
    },
    "applePrivacyPasskeys": {
        "name": "Apple Privacy Export - Passkeys",
        "description": "Passkey records for an Apple Account, with the domain and the device each was added from, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Passkeys Information.csv, either inside the Apple Account and device information zip as downloaded or unpacked. Apple's guide describes the file as passkey information and the trusted device that initiated the registration. Device columns describe the device the passkey was added from, not the device it was last used on. The file states no time zone; the times are read as UTC, which Apple's support page (https://support.apple.com/en-us/102208) gives as the time standard of the export. The same page says Apple masks certain information, including device identifiers. They are reported as stored, masked or not. The Public Key column is not reported. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it.",
        "paths": (
            '*/Passkeys Information*.csv',
            '*/Apple*[Dd]evice [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "key",
    },
    "applePrivacySignInWithApple": {
        "name": "Apple Privacy Export - Sign in with Apple",
        "description": "Third-party applications enabled for Sign in with Apple on an Apple Account, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Apps Using Sign In with Apple.csv, either inside the Apple Account and device information zip as downloaded or unpacked. Consented Date is when the authorization was given. Per Apple's guide, Shared Email is a unique, random address created and shared when Hide My Email was chosen, or the address shared when Share My Email was chosen. Forwarded Email is the address that mail is forwarded to. The guide describes User ID as an opaque user ID shared with the service provider. The file states no time zone; the times are read as UTC, which Apple's support page (https://support.apple.com/en-us/102208) gives as the time standard of the export. The same page says Apple masks certain information, including email addresses. They are reported as stored. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it.",
        "paths": (
            '*/Apps Using Sign In with Apple*.csv',
            '*/Apple*[Dd]evice [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "user-check",
    },
    "applePrivacyStorePurchases": {
        "name": "Apple Privacy Export - Store Purchases",
        "description": "Store purchases and free app downloads of an Apple Account, with the item, IP address and device, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the Store Transaction Purchase and Free Apps history CSV from the Apple Media Services Information zip as downloaded, from the Apple_Media_Services zip inside it, or unpacked. Apple's guide describes it as the history of purchases and of the free apps downloaded. Rows whose content type names a subscription are in it. The file does not say whether such a row is a first purchase or a renewal. The file marks its times with a Z and they are read as UTC. Per the guide, Device Details gives the device, operating system and browser the purchase was made from, and Device IP Address that device's address. Some rows hold a cross mark (U+2716) where the IP address would be. Apple's guide does not explain it, and it is reported as stored. Billing Information ID is the record in the Billing Information artifact. Other Fields lists every remaining column that has a value, such as invoice date, tax, refund and family purchase, leaving out blank, N/A, NA, 0 and No. Invoice Date there is as stored. The account number is the same on every row of one account's export. It is kept so rows stay apart when more than one export is processed together.",
        "paths": (
            '*/Store Transaction Purchase*.csv',
            '*/Apple_Media_Services*.zip',
            '*/Apple Media Services [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "shopping-cart",
    },
    "applePrivacyStoreUpdates": {
        "name": "Apple Privacy Export - Store Redownloads and Updates",
        "description": "Redownloads and updates of apps and other store content, with the version, IP address and device, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the redownload and update history CSV from the Apple Media Services Information zip as downloaded, or unpacked. Apple's guide describes it as when the user redownloaded or updated apps, books or music. The file does not say which of the two a row is, or whether an update was automatic, so a row is not shown here to be something a person did. Activity Date has no time zone in the file and is read as UTC, which Apple's support page (https://support.apple.com/en-us/102208) gives as the time standard of the export. The Content Type and Item Description columns can hold each other's values, with the item name under Content Type, the reverse of Apple's guide. When a file has more known content types under Item Description than under Content Type, the two are exchanged here and the log says so. Otherwise they are reported as headed. The account number is the same on every row of one account's export. It is kept so rows stay apart when more than one export is processed together. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it.",
        "paths": (
            '*/*[Rr]e*download and Update History*.csv',
            '*/Apple Media Services [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "refresh-cw",
    },
    "applePrivacySubscriptions": {
        "name": "Apple Privacy Export - Subscriptions",
        "description": "Subscriptions of an Apple Account, one row for each, with its dates and the IP address and device it was purchased from, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Subscription History.csv from the Apple Media Services Information zip as downloaded, from the Apple_Media_Services zip inside it, or unpacked. The file can have several rows for one subscription, each with its own Subscription Purchase Reference ID. Rows with the same Subscription ID are put together here, and Purchase Records is how many there were. Last Purchase Record is the latest Subscription Purchase Record Creation Date among them. Where the rows differ in any other column the different values are listed, separated by |. A time column whose rows differ is shown blank, with its values in Other Fields. Subscription Purchase Reference ID and Subscription Purchase Record Last Modified Date are not reported. The file marks its times with a Z and they are read as UTC. Per Apple's guide, Subscription Expiration Date is the most recent date when the subscription expired, and the IP address and device are those it was purchased from. Some rows hold a cross mark (U+2716) where the IP address would be. Apple's guide does not explain it, and it is reported as stored. Subscription Purchase Status is a number whose values the guide does not list. Other Fields lists every remaining column that has a value, leaving out blank, N/A, NA, 0 and No.",
        "paths": (
            '*/Subscription History*.csv',
            '*/Apple_Media_Services*.zip',
            '*/Apple Media Services [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "repeat",
    },
    "applePrivacyStoreDevices": {
        "name": "Apple Privacy Export - Store Device Authorizations",
        "description": "Devices authorized for store content or push notifications on an Apple Account, with name, identifier and date, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the three Customer Device History CSVs from the Apple Media Services Information zip as downloaded, from the Apple_Media_Services zip inside it, or unpacked. Authorization File is the name of the file a row came from, without its extension. Per Apple's guides, Computer Authorizations lists devices authorized to play purchased content, iTunes in the Cloud Authorization lists devices authorized to download purchases, and Push Notification Authorization lists devices registered to receive push notifications. Associated Date is when the device was authorized. The files mark their times with a Z and they are read as UTC. The guides describe Device Name as defined by the user, and Enabled? as whether the device currently is enabled. Only the push notification file has a serial number, and it has no Enabled? column. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it.",
        "paths": (
            '*/Customer Device History*.csv',
            '*/Apple_Media_Services*.zip',
            '*/Apple Media Services [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "monitor",
    },
    "applePrivacyBilling": {
        "name": "Apple Privacy Export - Billing Information",
        "description": "Billing records of an Apple Account, with name, address, phone, card and the IP address they were entered from, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Billing Information History.csv from the Apple Media Services Information zip as downloaded, from the Apple_Media_Services zip inside it, or unpacked. The file marks its times with a Z and they are read as UTC. Apple's guide describes Card Number as the last 4 digits of the card, and the IP address and device as those used to enter the billing information. Some rows hold a cross mark (U+2716) where the IP address would be. Apple's guide does not explain it, and it is reported as stored. Some values, such as names, the email address and the phone number, can hold asterisks in place of some characters. Apple's support page (https://support.apple.com/en-us/102208) says Apple masks certain information. They are reported as stored. Other Fields lists every remaining column that has a value, leaving out blank, N/A, NA and 0.",
        "paths": (
            '*/Billing Information History*.csv',
            '*/Apple_Media_Services*.zip',
            '*/Apple Media Services [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "credit-card",
    },
    "applePrivacyTvViewing": {
        "name": "Apple Privacy Export - TV App Viewing",
        "description": "Shows and movies in the Apple TV app's viewing activity, with the app, play position and time, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the events in TV App Favorites and Activity.json from the Apple Media Services Information zip as downloaded, from the Apple_Media_Services zip inside it, or unpacked. Apple's guide describes the file as user activity and favorites within the Apple TV app, and App as the application used to view the content. That can be another company's app. Last Updated is when the entry was last updated. The guide says that time is in Pacific time. The stored value is a count of milliseconds, and reading it as UTC agrees with the GMT text (readable_timestamp) that the same event carries, so it is shown as UTC. Play Position is the position last viewed, counted from the start, and it and Length are converted from milliseconds. Finished is the guide's is_done: the content was finished or nearly finished. Model and x-apple-tz are values stored with the event under those names; the guide does not describe them, and they are reported as stored. First Played, Last Played and Platform are filled only when the event carries them. The guide does not describe them, and the two times are read the same way as Last Updated. The guide describes an event's time as when the entry was last updated, so an event is not shown to be one viewing. A content ID can have more than one event. The settings in the same file are not reported. Some field names in Apple's guide differ from those in the file. Both are read, but the guide's have not been run on a real file.",
        "paths": (
            '*/TV App Favorites and Activity*.json',
            '*/Apple_Media_Services*.zip',
            '*/Apple Media Services [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "tv",
    },
    "applePrivacyPlayback": {
        "name": "Apple Privacy Export - Playback Positions",
        "description": "Play position and play count of movies, podcasts and other store content, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Playback Activity.csv, Podcasts Playstate.csv and Apple TV Bookmarks.csv from the Apple Media Services Information zip as downloaded, from the Apple_Media_Services zip inside it, or unpacked. File is the name of the file a row came from, without its extension. Last Activity is when the play position was last updated, or for a podcast when the episode was played. Playback Activity and Podcasts Playstate mark their times with a Z and they are read as UTC. For a podcast, Item is the feed address and Item Reference the episode identifier, because the file gives no titles. Podcast episodes are left out when they have no played time and their position, count and played flag are blank, 0 or No. They are counted in the log. The file's separate flag for a play state set by hand is not looked at, so an episode that is left out can have it as Yes. Apple's guides describe Playback Position as seconds, and Has Been Played as played to completion for Playback Activity but only as played for podcasts. Apple TV Bookmarks has been seen only without rows, and no guide of that name was found among Apple's File Guides in December 2026. It is read by its headings. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA, 0 and No are left out of it.",
        "paths": (
            '*/Playback Activity*.csv',
            '*/Podcasts Playstate*.csv',
            '*/Apple TV Bookmarks*.csv',
            '*/Apple_Media_Services*.zip',
            '*/Apple Media Services [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "play-circle",
    },
    "applePrivacyAppStoreActivity": {
        "name": "Apple Privacy Export - App Store Activity",
        "description": "App Store activity with search terms, actions, items and the device, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads App Store Click Activity.csv from the Apple Media Services Information zip as downloaded, from the Apple_Media_Services zip inside it, or unpacked. The file marks its times with a Z and they are read as UTC. Event Type and Action Type are Apple's text as stored; the guide does not list them. A row with the event type impressions can have no Action Type and a list of content the guide describes as shown to the user, so do not read such a row as something the person did. Term, Search Term and Search Tab Term are separate columns in the file and can differ on one row. The guide defines Term only as associated to an event. Rows with the action type input can hold part of a word. Search Term Source says where the search tab term came from; hint is one of its values, so do not read every term as typed. Timezone Offset Min is the difference between UTC and local time in minutes, as stored; the sign is not established here. Purchase Date is not reported. The guide defines it as the date of purchase, but it can hold the date of the event on rows that are not purchases. The file has over 100 columns, and the others, such as the lists of content shown, page history and user agent, are not reported. An Other Fields column is added only for a time that could not be read or a row that does not line up with its headings. The export also has click activity for Apple Music and the Apple TV app, and payment and purchase server events. No artifact here reports those, and other files in the Apple Media Services zip are not read either. App Store User ID can be the same on every row. The guide has fields for a change of user ID, so it may not be. It is kept so rows stay apart when more than one export is processed together.",
        "paths": (
            '*/App Store Click Activity*.csv',
            '*/Apple_Media_Services*.zip',
            '*/Apple Media Services [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "search",
    },
}

import csv
import hashlib
import io
import json
import os
import re
import shutil
import tempfile
import zipfile
import zlib
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import artifact_processor, logfunc

_READ_ERRORS = (OSError, zipfile.BadZipFile, zlib.error, RuntimeError, NotImplementedError,
                EOFError, ValueError)

_SIGN_INS = re.compile(r'(^|/)Apple [^/]*Sign-?(On|In) Information[^/]*\.csv$', re.I)
_ACCOUNT_DEVICES = re.compile(r'(^|/)Apple (ID|Account) Device Information[^/]*\.csv$', re.I)
_PASSKEYS = re.compile(r'(^|/)Passkeys Information[^/]*\.csv$', re.I)
_SIGN_IN_WITH_APPLE = re.compile(r'(^|/)Apps Using Sign In with Apple[^/]*\.csv$', re.I)
_FIND_MY_DEVICES = re.compile(r'(^|/)Find My Usage Data/Devices[^/]*\.csv$', re.I)
_ACTIVATION_LOCK = re.compile(r'(^|/)Find My Usage Data/Activation Lock[^/]*\.csv$', re.I)
_STORE_PURCHASES = re.compile(r'(^|/)Store Transaction Purchase[^/]*\.csv$', re.I)
_STORE_UPDATES = re.compile(r'(^|/)[^/]*Re-?download and Update History[^/]*\.csv$', re.I)
_SUBSCRIPTIONS = re.compile(r'(^|/)Subscription History[^/]*\.csv$', re.I)
_STORE_DEVICES = re.compile(r'(^|/)Customer Device History[^/]*\.csv$', re.I)
_BILLING = re.compile(r'(^|/)Billing Information History[^/]*\.csv$', re.I)
_TV_VIEWING = re.compile(r'(^|/)TV App Favorites and Activity[^/]*\.json$', re.I)
_PLAYBACK = re.compile(r'(^|/)(Playback Activity|Podcasts Playstate|Apple TV Bookmarks)[^/]*\.csv$', re.I)
_APP_STORE = re.compile(r'(^|/)App Store Click Activity[^/]*\.csv$', re.I)
_INNER_ZIP = re.compile(r'(^|/)Apple_Media_Services[^/]*\.zip$', re.I)

# A zip found inside another is copied to a temporary file, on disk above this size.
_SPOOL_SIZE = 32 * 1024 * 1024

# Content types seen in the export, used only to tell whether two headings are exchanged.
_CONTENT_TYPES = {'iOS and tvOS Apps', 'Mac Apps', 'Movie Purchases', 'Movie Rentals',
                  'In-App Purchases'}

_DELETED_SECTION = 'Deleted Devices Information'
_MISALIGNED = 'Row that does not match the column headings'

# "Sun Dec 06 19:20:30 GMT 2026". Month names are mapped here because strptime's %b
# follows the examiner's locale.
_JAVA_DATE = re.compile(r'^[A-Za-z]{3} ([A-Za-z]{3}) (\d{1,2}) (\d{2}):(\d{2}):(\d{2}) (GMT|UTC) (\d{4})$')
_MONTHS = {name: number for number, name in enumerate(
    ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'), 1)}
_ISO_DATE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,6})\d*)?Z?$')

_NO_VALUE = {'', 'n/a', 'na', '0'}
_NO_SETTING = _NO_VALUE | {'false', '[]'}
_NO_ANSWER = _NO_VALUE | {'no'}


def _to_utc(value):
    """Return an aware UTC datetime, '' when the export holds no time, or None when unread."""
    text = value.strip()
    if text.lower() in _NO_VALUE:
        return ''
    try:
        match = _ISO_DATE.match(text)
        if match:
            fraction = (match.group(7) or '0').ljust(6, '0')
            return datetime(*(int(part) for part in match.groups()[:6]), int(fraction),
                            tzinfo=timezone.utc)
        match = _JAVA_DATE.match(text)
        if match and match.group(1) in _MONTHS:
            month, day, hour, minute, second, _, year = match.groups()
            return datetime(int(year), _MONTHS[month], int(day), int(hour), int(minute),
                            int(second), tzinfo=timezone.utc)
    except ValueError:
        pass
    return None


def _zip_contents(archive, source, wanted, nested=False):
    """Yield (member name, bytes) for each wanted file, looking one level into the inner zip."""
    for member in archive.infolist():
        name = member.filename
        if member.is_dir():
            continue
        try:
            if wanted.search(name):
                yield name, archive.read(member)
            elif not nested and _INNER_ZIP.search(name):
                with tempfile.SpooledTemporaryFile(max_size=_SPOOL_SIZE) as copy:
                    with archive.open(member) as handle:
                        shutil.copyfileobj(handle, copy)
                    copy.seek(0)
                    with zipfile.ZipFile(copy) as inner:
                        yield from _zip_contents(inner, os.path.basename(name), wanted, True)
        except _READ_ERRORS as ex:
            logfunc(f'Could not read {os.path.basename(name)} in {source}: {type(ex).__name__}')


def _path_contents(path, wanted):
    """Yield (name, bytes) for each wanted file that a found path is or holds."""
    try:
        if path.lower().endswith('.zip'):
            with zipfile.ZipFile(path) as archive:
                yield from _zip_contents(archive, os.path.basename(path), wanted)
        elif wanted.search(path.replace('\\', '/')):
            with open(path, 'rb') as handle:
                data = handle.read()
            yield path, data
    except _READ_ERRORS as ex:
        logfunc(f'Could not read {os.path.basename(path)}: {type(ex).__name__}')


def _export_files(files_found, wanted):
    """Yield (path, file name, text) for each wanted file, loose or zipped, once per content."""
    seen = set()
    for path in files_found:
        path = str(path)
        if os.path.isdir(path):
            continue
        for name, data in _path_contents(path, wanted):
            name = os.path.basename(name)
            digest = hashlib.sha256(data).digest()
            if digest in seen:
                logfunc(f'{name} was already read from another copy; skipped')
                continue
            seen.add(digest)
            try:
                text = data.decode('utf-8-sig')
            except UnicodeDecodeError:
                logfunc(f'{name} is not valid UTF-8; unreadable characters are replaced')
                text = data.decode('utf-8-sig', 'replace')
            yield path, name, text


def _tables(text):
    """Yield (section title, records, misaligned row count) for each table of an export CSV.

    A file holds either one table, or several, each under a line holding only its title. A title
    opens the file or follows a blank line, and has the headings on the next line. Any other row
    with more or fewer values than its table has headings is kept whole, under one name.
    """
    rows = list(csv.reader(io.StringIO(text, newline='')))
    title, header, records, misaligned = '', None, [], 0
    for position, row in enumerate(rows):
        if not any(cell.strip() for cell in row):
            continue
        after_blank = position == 0 or not any(cell.strip() for cell in rows[position - 1])
        following = rows[position + 1] if position + 1 < len(rows) else []
        if len(row) == 1 and after_blank and len(following) > 1:
            if header is not None:
                yield title, records, misaligned
            title, header, records, misaligned = row[0].strip(), None, [], 0
        elif header is None:
            header = [cell.strip() for cell in row]
        elif len(row) != len(header):
            misaligned += 1
            records.append({_MISALIGNED: ' | '.join(cell.strip() for cell in row)})
        else:
            records.append(dict(zip(header, (cell.strip() for cell in row))))
    if header is not None:
        yield title, records, misaligned


def _records(files_found, wanted, sources, prepare=None):
    """Yield (section title or file name, record), noting in sources each file that gave one.

    prepare, when given, takes a table's records and the file name and returns the records to use.
    """
    for path, name, text in _export_files(files_found, wanted):
        for title, records, misaligned in _tables(text):
            if misaligned:
                logfunc(f'{name}: {misaligned} row(s) of {title or "the table"} '
                        'do not match its heading line and are shown whole in Other Fields')
            if prepare:
                records = prepare(records, name)
            for record in records:
                if path not in sources:
                    sources.append(path)
                yield title or os.path.splitext(name)[0], record


def _build(records, columns, dropped=(), nothing=frozenset(_NO_VALUE), show_rest=True):
    """Lay records out under columns of (heading, source names, is time).

    Source names of None stand for the section title or file name. Whatever the columns do not
    show goes in Other Fields, which is added when it has content. With show_rest off, only a
    row that does not line up and a time that could not be read go there.
    """
    rows = []
    for title, record in records:
        used, row, other = set(dropped), [], []
        for _, names, is_time in columns:
            if names is None:
                row.append(title)
                continue
            name = next((candidate for candidate in names if candidate in record), None)
            value = record.get(name, '')
            used.add(name)
            if is_time:
                moment = _to_utc(value)
                if moment is None:
                    other.append(f'{name}: {value}')
                    moment = ''
                value = moment
            row.append(value)
        other.extend(f'{name}: {value}' for name, value in record.items()
                     if name not in used and value.lower() not in nothing
                     and (show_rest or name == _MISALIGNED))
        rows.append((row, '\n'.join(other)))
    headers = [(heading, 'datetime') if is_time else heading for heading, _, is_time in columns]
    if any(other for _, other in rows):
        headers.append('Other Fields')
        return tuple(headers), [(*row, other) for row, other in rows]
    return tuple(headers), [tuple(row) for row, _ in rows]


@artifact_processor
def applePrivacySignIns(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _SIGN_INS, sources), (
        ('Logged In Date', ('Logged In Date',), True),
        ('Application', ('Application',), False),
        ('IP Address', ('IP Address',), False),
        ('Device Identifier', ('Device Identifier',), False),
        ('Signon Status (as stored)', ('Signon Status',), False),
        ('StoreFront Name', ('StoreFront Name',), False),
        ('Apple Account Number', ('Apple Account Number',), False),
    ))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyAccountDevices(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _ACCOUNT_DEVICES, sources), (
        ('Device Added Date', ('Device Added Date',), True),
        ('Last Heartbeat', ('Device Last Heartbeat Timestamp',), True),
        ('Last Heartbeat IP', ('Device Last Heartbeat IP',), False),
        ('Device Name', ('Device Name',), False),
        ('Serial Number', ('Device Serial Number',), False),
        ('IMEI', ('Device IMEI',), False),
        ('MEID', ('Device MEID',), False),
        ('ICCID', ('Device ICCID',), False),
        ('OS Version', ('Device OS Version',), False),
        ('Device Time Zone', ('Device Time Zone',), False),
        ('Locale Language', ('Device Locale Language',), False),
        ('Stolen Device Protection', ('Stolen Device Protection',), False),
    ))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyFindMyDevices(context):
    sources = []
    records = (item for item in _records(context.get_files_found(), _FIND_MY_DEVICES, sources)
               if item[0] != _DELETED_SECTION)
    headers, data_list = _build(records, (
        ('Last Change', ('Last Change Timestamp',), True),
        ('First Registered', ('First Register Timestamp',), True),
        ('Find My Enabled Time', ('Find My iPhone Enabled Timestamp',), True),
        ('Location Cache Update', ('Location Cache Update Timestamp',), True),
        ('Device Name', ('Device Name',), False),
        ('Device Class', ('Device Class',), False),
        ('Device Model', ('Device Model',), False),
        ('Serial Number', ('Device Serial Number',), False),
        ('UDID', ('UDID',), False),
        ('Product Version', ('Product Version',), False),
        ('OS Build', ('Device OS Build Version',), False),
        ('Device Status', ('Device Status',), False),
        ('Device Time Zone', ('Device Timezone',), False),
        ('Is Find My Enabled', ('Is Find My iPhone Enabled',), False),
        ('Location Services Enabled', ('Location Services Enabled',), False),
        ('File Section', None, False),
    ), dropped=('Apple Push Notification Token', 'Apple Push Notification Token Friends'),
        nothing=_NO_SETTING)
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyFindMyDeleted(context):
    sources = []
    records = (item for item in _records(context.get_files_found(), _FIND_MY_DEVICES, sources)
               if item[0] == _DELETED_SECTION)
    headers, data_list = _build(records, (
        ('Deleted', ('Delete Timestamp',), True),
        ('Find My Registered', ('Find My iPhone Registration Timestamp',), True),
        ('Find My Enabled Time', ('Find My iPhone Enabled Timestamp',), True),
        ('Device Name', ('Device Name',), False),
        ('Product Type', ('Product Type',), False),
        ('Product Version', ('Product Version',), False),
        ('UDID', ('UDID',), False),
        ('Passcode Set', ('Passcode Set',), False),
        ('Find My Disable Reason', ('Find My iPhone Disable Reason',), False),
    ), dropped=('Apple Push Notification Token',))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyActivationLock(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _ACTIVATION_LOCK, sources), (
        ('Lock Updated', ('Activation Lock Updated Timestamp', 'Last Modified Timestamp'), True),
        ('Lock Created', ('Activation Lock Created Timestamp',), True),
        ('Lock Status', ('Device Activation Lock Status',), False),
        ('Device Type', ('Device Type', 'Product Type'), False),
        ('Serial Number', ('Device Serial Number',), False),
        ('UDID', ('Device UDID',), False),
        ('Apple Account Email (masked)', ('Masked Apple Account Email Address',), False),
        ('Apple Account Number', ('Apple Account Number',), False),
        ('File Section', None, False),
    ))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyPasskeys(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _PASSKEYS, sources), (
        ('Created Date', ('Created Date',), True),
        ('Last Used Date', ('Last Used Date',), True),
        ('Domain', ('Domain',), False),
        ('Device Name', ('Device Name',), False),
        ('Hardware Model', ('Hardware Model',), False),
        ('Device Serial Number', ('Device Serial Number',), False),
        ('Device UDID', ('Device UDID',), False),
        ('Device IP Address', ('Device IP Address',), False),
        ('Credential ID', ('Credential ID',), False),
        ('Key ID', ('Key ID',), False),
    ), dropped=('Public Key',))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacySignInWithApple(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _SIGN_IN_WITH_APPLE, sources), (
        ('Consented Date', ('Consented Date',), True),
        ('Application', ('Application',), False),
        ('Developer', ('Developer',), False),
        ('User ID', ('User ID',), False),
        ('Shared Email', ('Shared Email',), False),
        ('Forwarded Email', ('Forwarded Email',), False),
        ('Shared Info', ('Shared Info',), False),
        ('Consented Device', ('Consented Device',), False),
        ('Consented OS Version', ('Consented OS Version',), False),
        ('Sharing Indicator', ('Sharing Indicator',), False),
    ))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyStorePurchases(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _STORE_PURCHASES, sources), (
        ('Item Purchased Date', ('Item Purchased Date',), True),
        ('Purchase Created Date', ('Purchase Created Date',), True),
        ('Item Description', ('Item Description',), False),
        ('Content Type', ('Content Type',), False),
        ('Container Description', ('Container Description',), False),
        ('Device IP Address', ('Device IP Address',), False),
        ('Device Details', ('Device Details',), False),
        ('Device Identifier', ('Device Identifier',), False),
        ('Invoice Item Total', ('Invoice Item Total',), False),
        ('Currency', ('Currency',), False),
        ('Payment Type', ('Payment Type',), False),
        ('Order Number', ('Order Number',), False),
        ('Item Reference Number', ('Item Reference Number',), False),
        ('Billing Information ID', ('Billing Information ID',), False),
        ('Apple Account Number', ('Apple Account Number',), False),
    ), nothing=_NO_ANSWER)
    return headers, data_list, '\n'.join(sources)


def _right_way_round(records, name):
    """Exchange Content Type and Item Description when a file holds them under each other."""
    typed, described = (sum(record.get(column) in _CONTENT_TYPES for record in records)
                        for column in ('Content Type', 'Item Description'))
    if described <= typed:
        return records
    logfunc(f'{name}: more known content types are under Item Description than under Content '
            'Type; the two columns are exchanged')
    return [{**record, 'Content Type': record['Item Description'],
             'Item Description': record['Content Type']}
            if 'Content Type' in record and 'Item Description' in record else record
            for record in records]


@artifact_processor
def applePrivacyStoreUpdates(context):
    sources = []
    records = _records(context.get_files_found(), _STORE_UPDATES, sources, _right_way_round)
    headers, data_list = _build(records, (
        ('Activity Date', ('Activity Date',), True),
        ('Item Name', ('Item Description',), False),
        ('Content Type', ('Content Type',), False),
        ('Version Text', ('Version Text',), False),
        ('Seller', ('Seller',), False),
        ('Device IP Address', ('Device IP Address',), False),
        ('Device Details', ('Device Details',), False),
        ('Device Identifier', ('Device Identifier',), False),
        ('Item Reference Number', ('Item Reference Number',), False),
        ('Apple Account Number', ('Apple ID Number', 'Apple Account Number'), False),
    ))
    return headers, data_list, '\n'.join(sources)


def _by_subscription(records, _name):
    """Put the purchase records of each subscription together as one record."""
    created = 'Subscription Purchase Record Creation Date'
    groups = {}
    for position, record in enumerate(records):
        number = record.get('Subscription ID')
        key = (record.get('Apple Account Number'), number) if number else position
        groups.setdefault(key, []).append(record)
    merged = []
    for group in groups.values():
        values = {}
        for record in group:
            for name, value in record.items():
                if value and value not in values.setdefault(name, []):
                    values[name].append(value)
        whole = {name: ' | '.join(found) for name, found in values.items()}
        times = sorted((_to_utc(value), value) for value in values.get(created, ())
                       if _to_utc(value))
        if len(times) == len(values.get(created, ())) and times:
            whole['Last Purchase Record'] = times[-1][1]
            del whole[created]
        if _MISALIGNED not in whole:
            whole['Purchase Records'] = str(len(group))
        merged.append(whole)
    return merged


@artifact_processor
def applePrivacySubscriptions(context):
    sources = []
    records = _records(context.get_files_found(), _SUBSCRIPTIONS, sources, _by_subscription)
    headers, data_list = _build(records, (
        ('Subscription Initiated Date', ('Subscription Initiated Date',), True),
        ('Last Purchase Record', ('Last Purchase Record',), True),
        ('Subscription Expiration Date', ('Subscription Expiration Date',), True),
        ('Automatic Renewal Last Enabled', ('Last Automatic Renewal Enabled Date',), True),
        ('Automatic Renewal Last Disabled', ('Last Automatic Renewal Disable Date',
                                            'Last Automatic Renewal Disabled Date'), True),
        ('Item Description', ('Item Description',), False),
        ('Container Description', ('Container Description',), False),
        ('Content Type', ('Content Type',), False),
        ('Purchase Records', ('Purchase Records',), False),
        ('Automatic Renewal?', ('Automatic Renewal?',), False),
        ('Purchase Price', ('Subscription Purchase Price',), False),
        ('Device IP Address', ('Device IP Address',), False),
        ('Device Details', ('Device Details',), False),
        ('Device Identifier', ('Device Identifier',), False),
        ('Subscription ID', ('Subscription ID',), False),
        ('Apple Account Number', ('Apple Account Number',), False),
    ), dropped=('Subscription Purchase Reference ID',
                'Subscription Purchase Record Last Modified Date'), nothing=_NO_ANSWER)
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyStoreDevices(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _STORE_DEVICES, sources), (
        ('Associated Date', ('Associated Date',), True),
        ('Device Name', ('Device Name',), False),
        ('Device Serial Number', ('Device Serial Number',), False),
        ('Device Identifier', ('Device Identifier',), False),
        ('Enabled?', ('Enabled?',), False),
        ('Latest Device Details', ('Latest Device Details',), False),
        ('Authorization File', None, False),
        ('Apple Account Number', ('Apple ID Number', 'Apple Account Number'), False),
    ))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyBilling(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _BILLING, sources), (
        ('Billing Information Created Date', ('Billing Information Created Date',), True),
        ('Active?', ('Active?',), False),
        ('First Name', ('Billing First Name',), False),
        ('Last Name', ('Billing Last Name',), False),
        ('E-mail Address', ('E-mail Address',), False),
        ('Street Address', ('Billing Street Address',), False),
        ('City', ('Billing Address City',), False),
        ('State/Province', ('Billing State/Province',), False),
        ('Postal Code', ('Billing Postal Code',), False),
        ('Storefront Country', ('Billing Storefront Country',), False),
        ('Phone Area Code', ('Billing Phone Area Code',), False),
        ('Phone Number', ('Billing Phone Number',), False),
        ('Payment Type', ('Payment Type',), False),
        ('Card Number (last 4)', ('Card Number',), False),
        ('Card Issuing Bank', ('Card Issuing Bank Name',), False),
        ('Device IP Address', ('Device IP address', 'Device IP Address'), False),
        ('Device Details', ('Device Details',), False),
        ('Billing Information ID', ('Billing Information ID',), False),
        ('Apple Account Number', ('Apple Account Number',), False),
    ))
    return headers, data_list, '\n'.join(sources)


def _leaves(value, found):
    """Collect the fields of nested JSON objects by name, keeping the first of each name."""
    for name, content in value.items():
        if isinstance(content, dict):
            _leaves(content, found)
        elif name not in found:
            found[name] = content
    return found


def _first(fields, *names):
    """Return the first field that is present, else ''."""
    return next((fields[name] for name in names if fields.get(name) is not None), '')


def _from_millis(value):
    """Return an aware UTC datetime for a count of milliseconds since 1970, or ''."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return ''
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(milliseconds=value)
    except OverflowError:
        return ''


def _as_duration(value):
    """Return milliseconds as h:mm:ss, or the value as text when it is not a count."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        return str(value)
    seconds = int(value // 1000)
    return f'{seconds // 3600}:{seconds // 60 % 60:02d}:{seconds % 60:02d}'


def _header_value(fields, key):
    """Return a value from the key and value pairs stored with an event."""
    pairs = fields.get('allowlisted_headers')
    return next((str(pair.get('value', '')) for pair in pairs if isinstance(pair, dict)
                 and pair.get('key') == key), '') if isinstance(pairs, list) else ''


@artifact_processor
def applePrivacyTvViewing(context):
    headers = (('Last Updated', 'datetime'), ('First Played', 'datetime'),
               ('Last Played', 'datetime'), 'Description', 'Media Type', 'Channel', 'App',
               'Play Position', 'Length', 'Finished', 'Model (as stored)', 'Platform',
               'x-apple-tz (as stored)', 'Content ID')
    sources, data_list = [], []
    for path, name, text in _export_files(context.get_files_found(), _TV_VIEWING):
        try:
            events = json.loads(text).get('events')
        except (ValueError, AttributeError, RecursionError) as ex:
            logfunc(f'Could not read {name}: {type(ex).__name__}')
            continue
        if not isinstance(events, list):
            logfunc(f'{name} has no list of events')
            continue
        unread = 0
        for event in events:
            if not isinstance(event, dict):
                unread += 1
                continue
            fields = _leaves(event, {})
            devices = fields.get('device_info')
            devices = devices if isinstance(devices, list) else []
            updated = _from_millis(fields.get('timestamp'))
            if not updated:
                logfunc(f'{name}: an event has no readable time')
            data_list.append((
                updated,
                _from_millis(fields.get('first_played_timestamp')),
                _from_millis(fields.get('last_played_timestamp')),
                _first(fields, 'media_description', 'human_readable_media_description'),
                _first(fields, 'media_type'),
                _first(fields, 'channel_name', 'human_readable_brand', 'brand_id'),
                _first(fields, 'bundle_id'),
                _as_duration(_first(fields, 'play_position_in_milliseconds',
                                    'play_cursor_in_milliseconds')),
                _as_duration(_first(fields, 'media_length_in_milliseconds')),
                str(_first(fields, 'is_done')),
                _header_value(fields, 'model'),
                ', '.join(dict.fromkeys(str(device.get('platform', '')) for device in devices
                                        if isinstance(device, dict))),
                _header_value(fields, 'x-apple-tz'),
                _first(fields, 'content_id', 'canonical_id'),
            ))
            if path not in sources:
                sources.append(path)
        if unread:
            logfunc(f'{name}: {unread} event(s) are not in a known layout and are left out')
    return headers, data_list, '\n'.join(sources)


def _played_episodes(records, name):
    """Leave out podcast episodes that carry no sign of having been played."""
    if not name.lower().startswith('podcasts playstate'):
        return records
    signs = ('Last played on', 'Marked as played on', 'Playback position', 'Play count',
             'Has been played?', _MISALIGNED)

    def is_sign(value):
        try:
            return float(value) != 0
        except ValueError:
            return value.lower() not in _NO_ANSWER
    played = [record for record in records
              if any(is_sign(record.get(sign, '')) for sign in signs)]
    if len(played) != len(records):
        logfunc(f'{name}: {len(records) - len(played)} episode(s) with no played time, and no '
                'position, count or played flag other than 0 or No, are left out')
    return played


@artifact_processor
def applePrivacyPlayback(context):
    sources = []
    records = _records(context.get_files_found(), _PLAYBACK, sources, _played_episodes)
    headers, data_list = _build(records, (
        ('Last Activity', ('Last activity timestamp', 'Last played on'), True),
        ('Item', ('Item Description', 'Feed URL'), False),
        ('Playback Position (seconds)', ('Playback position',), False),
        ('Play Count', ('Play count',), False),
        ('Has Been Played?', ('Has been played?',), False),
        ('Item Reference', ('Item Reference', 'Episode ID'), False),
        ('File', None, False),
    ), nothing=_NO_ANSWER)
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyAppStoreActivity(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _APP_STORE, sources), (
        ('Event Date Time', ('Event Date Time',), True),
        ('Event Type', ('Event Type',), False),
        ('Action Type', ('Action Type',), False),
        ('Term', ('Term',), False),
        ('Search Term', ('Search Term',), False),
        ('Search Tab Term', ('Search Tab Term',), False),
        ('Search Term Source', ('Search Term Source',), False),
        ('Item Descriptions', ('Item Descriptions',), False),
        ('Item ID', ('Item ID',), False),
        ('Page Context', ('Page Context',), False),
        ('Page ID', ('Page ID',), False),
        ('Page URL', ('Page URL',), False),
        ('Hardware Type', ('Hardware Type',), False),
        ('Hardware Model', ('Hardware Model',), False),
        ('OS', ('OS',), False),
        ('OS Version', ('OS Version',), False),
        ('Timezone Offset Min (as stored)', ('Timezone Offset Min',), False),
        ('Device Identifier', ('Device Identifier',), False),
        ('App Store User ID', ('App Store User ID',), False),
    ), show_rest=False)
    return headers, data_list, '\n'.join(sources)
