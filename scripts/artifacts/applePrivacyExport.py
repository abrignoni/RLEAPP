"""Account, device, store, viewing and iCloud content records from an Apple Data and Privacy export (privacy.apple.com).

The export comes as zips named for an app or service, and a service can be split into
numbered parts. The Apple Media Services zip holds most of its files in a second zip,
Apple_Media_Services.zip, and one of the Other Data parts holds Apple Features Using
iCloud.zip and a zip of iCloud usage data. The artifacts accept the zips as downloaded, or the folders they
unpack to. A file is read once per content, so a copy present zipped and unpacked gives its rows once.
iCloud Drive zips are the exception: they hold the files themselves and can be very large, so
one is read only when unpacked or when it is the input itself.

Field meanings come from Apple's File Guides (https://privacy.apple.com/file-guides):
Apple Account Information (November 2026), Apple Account Sign-In Information (September 2026), Apple Account Device Information
(November 2026), Passkeys Information (September 2023), Apps Using Sign In With Apple
(October 2024), Devices (September 2025), Activation Lock (September 2025), Store
Transaction Purchase and Free Apps Download History (April 2026), Store Redownload and
Update History (May 2019), Subscription History (February 2026), Customer Device History
(April and May 2019), Billing Information History (January 2026), TV App Favorites and
Activity (May 2019), Playback Activity (May 2019), Podcasts Playstate (April 2019), App
Store Click Activity (October 2026), iCloud Photos Photo Detail (January 2020), iCloud
Bookmarks Recently Deleted (May 2019), Devices Registered with Apple Messaging (May
2019), Other iCloud Usage Data (October 2025) and Safari iCloud Usage Data (August 2026). No guide was found for the Drive Details, Notes Details, bookmark CSV, album list,
iCalendar, vCard and voice memo files read here.
"""

__artifacts_v2__ = {
    "applePrivacyAccountInformation": {
        "name": "Apple Privacy Export - Account Information",
        "description": "Name, email addresses, phone numbers, addresses, payment type and account dates recorded for an Apple Account, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Apple Account Information.csv, from the Apple Account and device information zip as downloaded or from the unpacked folder. The file can have several rows for one account. Rows can have different Last Update Dates or share one, and their other values can be the same or different. Apple's guide does not say why, so do not read them as a complete history of changes. The guide defines Last Update Date as the date the account was last updated. It does not say what the date means when there are several rows. Last Password Change can be later than Last Update Date on the same row, so do not take Last Update Date as the time the row's values were set. Last Password Change is when the password was last changed, per the guide. The guide gives the times as GMT and they are read as UTC. A time the file gives as N/A is shown blank. A time that cannot be read is also blank, and its text is in Other Fields. The guide says the file holds user-provided identification information. A name or address here is not established as verified. The guide describes Emails as user-added email addresses for iMessage and FaceTime. It describes the trusted phone numbers as obfuscated. Text values are reported as the file gives them, masked or not, apart from spaces at the ends. In most text columns N/A is the file's own text. Trusted Phone Numbers joins the file's Trusted Phone Numbers 1 and Trusted Phone Numbers 2, and is blank when both are N/A or empty. Other Fields lists the remaining columns that have a value, except the settings and consent columns named below. It is not shown when no row has any. It is where aliases, billing, shipping and residence details, Family Sharing, Advanced Data Protection and recovery details appear when they hold a value. It leaves out blank, N/A, NA and 0. Marketing, notification, survey, personalization, CAPTCHA and analytics sharing settings, consent and disclosure records, and Third Party Email Permission are not reported.",
        "paths": (
            '*/Apple Account Information*.csv',
            '*/Apple*[Dd]evice [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "user",
    },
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
        "notes": "Reads App Store Click Activity.csv from the Apple Media Services Information zip as downloaded, from the Apple_Media_Services zip inside it, or unpacked. The file marks its times with a Z and they are read as UTC. Event Type and Action Type are Apple's text as stored; the guide does not list them. A row with the event type impressions can have no Action Type and a list of content the guide describes as shown to the user, so do not read such a row as something the person did. Term, Search Term and Search Tab Term are separate columns in the file and can differ on one row. The guide defines Term only as associated to an event. Rows with the action type input can hold part of a word. Search Term Source says where the search tab term came from; hint is one of its values, so do not read every term as typed. Timezone Offset Min is the difference between UTC and local time in minutes, as stored; the sign is not established here. Purchase Date is not reported. The guide defines it as the date of purchase, but it can hold the date of the event on rows that are not purchases. The file has over 100 columns, and the others, such as the lists of content shown, page history and user agent, are not reported. An Other Fields column is added only for a time that could not be read or a row that does not line up with its headings. The export also has click activity for Apple Music and the Apple TV app, and payment and purchase server events. No artifact here reports those. Apple Music Click Activity.csv and TV App with Channel Support Click Activity.csv have their own guides and have not been assessed for an artifact. Purchase Server Events.csv holds server side information related to the user's purchase events, per its guide. It and the Payment Authorization files are not read. Whether they hold purchases or attempts that the Store Purchases artifact lacks has not been checked. Other files in the Apple Media Services zip are not read either. App Store User ID can be the same on every row. The guide has fields for a change of user ID, so it may not be. It is kept so rows stay apart when more than one export is processed together.",
        "paths": (
            '*/App Store Click Activity*.csv',
            '*/Apple_Media_Services*.zip',
            '*/Apple Media Services [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "search",
    },
    "applePrivacyPhotos": {
        "name": "Apple Privacy Export - iCloud Photos",
        "description": "Photos and videos in iCloud Photos, shown with their dates, view count and albums, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Photo Details.csv and the album lists, and shows the photo or video each row names, from the iCloud Photos zip as downloaded or unpacked. The file marks its times with GMT and gives them to the minute. Import Date is when the file was imported to the library, per Apple's guide. The guide defines only imgName and Import Date. originalCreationDate is read as a time the same way. viewCount, fileChecksum, favorite, hidden and deleted are reported as stored and their meaning is not established here. The media is matched by file name in the same folder as the details file, or anywhere under the iCloud Photos folders when only one row and one photo or video have the name. A photo or video that cannot be matched to one row, because it has none or because several different files share its name, gets a row of its own with no dates. Media over 512 MB inside a zip is not shown and is logged; unpack the zip to show it. Albums lists each album file that names the image. The album files hold only file names, so two photos with the same name show the same albums. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it. AlbumInfo.json and Subscribed Albums.json, which Apple's guides list for shared albums, and the iCloud Photos usage data are not read.",
        "paths": (
            '*/iCloud Photos*/*',
            '*/iCloud Photos*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "photo",
    },
    "applePrivacyDriveFiles": {
        "name": "Apple Privacy Export - iCloud Drive Files",
        "description": "Files in iCloud Drive with their created, modified and last opened times and size, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the Drive Details CSVs. Unpack the iCloud Drive zips first, or give one to RLEAPP as the input itself: a zip found inside a folder or another zip is not opened, because it holds the files themselves and can be many gigabytes. The file does not state a time zone, so times are text with no zone. They are read as month first, the order seen in testing, and rewritten year first so they sort. A file that stores the day first would be misread where the day is 12 or less. A value in another layout is left as stored. The file does not say whether Created On is when the file was made or when it was added to iCloud Drive, and Created On and Modified On can hold the same value. Titles can repeat, and the file does not give the folder. Whole rows can repeat in the file and are reported as often as the file has them. Size is as stored; the file does not name a unit. Base Hash is reported as stored; how it is calculated is not established. Package Signature and Executable appear in Other Fields unless blank, N/A, NA, 0 or no. What they record is not established here, so do not read Executable as showing that the file is a program. Shared Information.csv and Subscribed Information.csv, which Apple's guides list, are not read. The iCloud Drive usage data, which its guide describes as information on the user's activity in iCloud Drive, is not read either.",
        "paths": (
            '*/Drive Details*.csv',
        ),
        "output_types": "standard",
        "artifact_icon": "folder",
    },
    "applePrivacyNotes": {
        "name": "Apple Privacy Export - iCloud Notes",
        "description": "Notes in iCloud with their text and times, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Notes Details.csv and the text files in the Notes folder, from the iCloud Notes zip as downloaded or unpacked. The file does not state a time zone, so times are text with no zone. They are read as month first, the order seen in testing, and rewritten year first so they sort. A file that stores the day first would be misread where the day is 12 or less. A value in another layout is left as stored. The text comes from the folder that has the note's title. When two notes of one details file have the same title, or no folder can be matched, the text is not attached to a note and is shown on a row of its own with no times. A file in a note's folder that is not a .txt file is named in Other Fields and not shown. That has not been run on a real note with attachments. A file in a subfolder of the note gets a row of its own. Other Fields also holds any other value in the details file, such as ContentHash at Import. Pinned, Deleted and Drawing/Handwriting are Apple's values as stored. The iCloud Notes usage data and Subscribed Notes Info.csv, which Apple's guides list, are not read.",
        "paths": (
            '*/iCloud Notes*/*',
            '*/iCloud Notes*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "notes",
    },
    "applePrivacyBookmarks": {
        "name": "Apple Privacy Export - iCloud Bookmarks",
        "description": "Safari bookmarks kept in iCloud, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the Bookmarks CSV and, when present, Recently Deleted.csv, from the iCloud Bookmarks zip as downloaded or unpacked. The bookmark file marks its times with GMT and gives them to the minute. Many bookmarks can share one modified time, so do not read it as the time a bookmark was added. A bookmark is not a visit. Favorite and Deleted are Apple's yes or no as stored. Rows from Recently Deleted.csv have their Folder and Deleted On values in Other Fields, with Deleted On as stored. Their Modified On, Favorite and Deleted columns are blank, and File names the file. That layout comes from Apple's guide and has not been run on a real file. Whether Reading List items are among the rows is not established. Bookmarks.html, the file Apple's guide describes, and the Safari usage data are not read. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it.",
        "paths": (
            '*/iCloud Bookmarks*/*.csv',
            '*/iCloud Bookmarks*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "bookmark",
    },
    "applePrivacyContacts": {
        "name": "Apple Privacy Export - iCloud Contacts",
        "description": "Contact cards in iCloud with phone numbers, email addresses, groups and photo, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the vCard files from the iCloud Contacts zip as downloaded or unpacked. Revised is the card's REV value. It is read as UTC when written as date and time with dashes and colons, with or without a final Z. Any other form is left in Other Fields as stored. The label after a phone number, email address or postal address is the card's custom label, or else its type values; pref, voice and internet are left out. Groups lists each group card that names this contact. A group card gets no row, so a group with no contacts is not shown. Other Fields holds the card's remaining values. The name parts, product, version, UID, photo details, address format code and show-as value are left out of it, as is a value that is blank, N/A, NA or 0. Contacts Metadata.csv, which Apple's guide lists with card creation and change times, is not read.",
        "paths": (
            '*/iCloud Contacts*/*.vcf',
            '*/iCloud Contacts*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "applePrivacyCalendar": {
        "name": "Apple Privacy Export - iCloud Calendar Events",
        "description": "Calendar events with location, organizer and attendees, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the iCalendar files from the iCloud Calendars and Reminders zip as downloaded or unpacked. Start and End are in UTC, converted with the zone the event names. They are blank for an all-day event, a time with no zone, or a zone that is not known; Start and End as Stored hold the file's own value and zone when the event has one, and End as Stored holds the duration when the event gives that in place of an end. Zone names are looked up in the time zone database; the file's own zone definitions are not used. Created and Last Modified are the event's own values. A to-do in an iCalendar file is shown with the type Reminder and its due time under End. A repeating event is one row with its rule, not one row per date, and a changed occurrence stored as its own event gets its own row. To-dos and repeating events have not been run on a real file. The status after an attendee is the one stored on the event. An event in the calendar is not evidence that it took place or that anyone attended. Calendar is the name of the iCalendar file. An Other Fields column is added only when an event has a value not shown elsewhere, such as excluded dates or a URL; its identifier, stamp, sequence and busy setting are left out. Alarms, Calendar Preferences.csv, Reminders.csv and Calendar Metadata.json are not read. Calendar Metadata.json has an entry per calendar with its display name, time zone and times, and can list calendars that have no iCalendar file.",
        "paths": (
            '*/iCloud Calendars and Reminders*/*.ics',
            '*/iCloud Calendars and Reminders*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "calendar",
    },
    "applePrivacyMessagingDevices": {
        "name": "Apple Privacy Export - Messaging Devices",
        "description": "Devices registered with Apple messaging services, with the account's phone numbers and email addresses, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Devices Registered with Apple Messaging.json from an Other Data zip as downloaded or unpacked. Apple's guide lists no time field for this file, and none is read. Device Trust Level is the security level of the user's account on the device, and User Trust Level that of the account, per the guide. User Handles are the email addresses and phone numbers associated with the account, per Apple's guide; the file lists them once for the account, so they repeat on every device. Services are the names stored for the device's registrations. A registration is not evidence that the service was used on the device. A User Trust Level column is added only when the file has that value.",
        "paths": (
            '*/Devices Registered with Apple Messaging*.json',
            '*/Other Data*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "devices",
    },
    "applePrivacyVoiceMemos": {
        "name": "Apple Privacy Export - Voice Memos",
        "description": "Voice memo recordings kept in iCloud, with the times in each recording's header, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Shows the .m4a and .qta files in the Voice Memos folder, from an Other Data zip as downloaded, from the Apple Features Using iCloud zip inside it, or unpacked. Created and Modified come from the movie header inside each recording, which counts seconds from 1904 in UTC (ISO/IEC 14496-12). They are values inside the file, and what wrote them is not established here. Length is the header's duration divided by its time scale. A blank time means the header has none or could not be read. The zip can hold several different recordings under one name, and unpacking it can keep only one of them, so give RLEAPP the zip as downloaded. A recording over 512 MB inside a zip is not shown and is logged. The file name is reported as stored. Whether the app or the person chose it is not established here. The other files in the Apple Features zip, such as News, Books and Wi-Fi networks, are not read.",
        "paths": (
            '*/Voice Memos/*',
            '*/Apple Features Using iCloud*.zip',
            '*/Other Data*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "microphone",
    },
    "applePrivacyDeviceEvents": {
        "name": "Apple Privacy Export - Device Events",
        "description": "Device events such as logins, iCloud sign-outs, restarts and name changes, with device model and a city determined from an IP address, which is not a device location, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Do not read City from IP Address or Country from IP Address as the location of the device or of a person. They are the file's IP City and IP Country Code. Apple's guide words them as the city and country an action was taken from, as determined from the IP address on the device. That is a result worked out from an IP address. The guide does not describe them as a location reported by the device or say how accurate the match is. An IP address can be matched to a different city or country from the one the device was in, for example when a VPN, a relay or a mobile network is in use. This is general background and does not come from Apple's guide. A change of city or country between rows does not by itself show travel. Reads the Device Events Information and Summary of Device Events Information tables from the iCloudUsageData CSV in an Other Data zip, as downloaded or unpacked. Apple's guide does not state a time zone for either. In testing, half of the times in Device Events Information fell within a minute of an account sign-in, which is marked as UTC, and none did at any other whole-hour offset. They are read as UTC. The tested rows were all in standard time. Times in the summary table were whole hours. They lined up with the same events in standard time, and with sign-ins in daylight and standard time, only when read as US Pacific time, although the devices were set to another zone. They are converted to UTC from Pacific time and show the start of the hour. The Timezone value in the Apple Account Updates Information table of the same file was also Pacific in testing, so it is not established whether the zone is Apple's or follows that value. If that table names another zone, do not rely on the converted time; use Time as Stored. A summary time in the hour that repeats when daylight time ends, or is skipped when it starts, is shown only as stored. An event can be in both tables, so do not add their rows together. The guide calls Event Type the type of event the user performs and does not say what starts each one, so an event alone does not show that a person was using the device. In testing UDID Number was a 64-character code and not a readable UDID, so it tells devices apart. The file's Serial Number column was also a 64-character code, one per device. Neither could be matched to a readable serial number or UDID. The file writes the Services Enabled list in a way that breaks its row into extra values. The list is put back together, and the values after it are counted from the end of the row. The file's remaining columns, such as Serial Number and its other identifiers, country settings and storage size, are not shown. An Other Fields column is added only for a row that does not line up with its headings or a time that could not be read.",
        "paths": (
            '*/iCloudUsageData Set*.csv',
            '*/other-data-iCloudUsageData*.zip',
            '*/Other Data*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "smartphone",
    },
    "applePrivacyKeychainEvents": {
        "name": "Apple Privacy Export - Keychain Events",
        "description": "iCloud Keychain events, grouped with a count, with device model and a city determined from an IP address, which is not a device location, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Do not read City from IP Address or Country from IP Address as the location of the device or of a person. They are the file's IP City and IP Country Code. Apple's guide words them as the city and country an action was taken from, as determined from the IP address on the device. That is a result worked out from an IP address. The guide does not describe them as a location reported by the device or say how accurate the match is. An IP address can be matched to a different city or country from the one the device was in, for example when a VPN, a relay or a mobile network is in use. This is general background and does not come from Apple's guide. A change of city or country between rows does not by itself show travel. Reads the Keychain Feature Events table from the iCloudUsageData CSV in an Other Data zip, as downloaded or unpacked. Each row groups events: Event Count is how many, and Last Event Time is when the last one occurred, per Apple's guide. In testing every time was a whole hour. The guide does not state a time zone. In testing, more account sign-ins, which are marked as UTC, shared an hour with a row when the times were read as UTC than at any other whole-hour offset, in summer and in winter. They are read as UTC. The guide ties the table to adding new items in Keychain, but event types seen include Modify, Delete and Zone Subscribe. In testing the Application value was securityd on every row that had one. The guide does not describe it. An event alone does not show that a person was using the device or opened a password. Device model, city and country are blank on rows where the file has none. Device Status and Keychain Device Status are reported as stored. The table has no column for the names of Keychain items. Other columns, such as Application, Record ID, Platform, the country and region settings and the size columns, are not shown. An Other Fields column is added only for a row that does not line up with its headings or a time that could not be read.",
        "paths": (
            '*/iCloudUsageData Set*.csv',
            '*/other-data-iCloudUsageData*.zip',
            '*/Other Data*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "key",
    },
    "applePrivacyPrivateRelay": {
        "name": "Apple Privacy Export - iCloud Private Relay",
        "description": "iCloud Private Relay requests with device model and, for the daily table, a city determined from an IP address, which is not a device location, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Do not read City from IP Address as the location of the device or of a person. It is the file's IP City. Apple's guide words it as the city an action was taken from, as determined from the IP address on the device. That is a result worked out from an IP address. The guide does not describe it as a location reported by the device or say how accurate the match is. An IP address can be matched to a different city from the one the device was in, for example when a VPN, a relay or a mobile network is in use. This is general background and does not come from Apple's guide. The guide does not say whether the city comes from an address assigned by Private Relay. A change of city between rows does not by itself show travel. Reads the Daily and Hourly iCloud Private Relay Requests tables from the iCloudUsageData CSV in an Other Data zip, as downloaded or unpacked. These tables have no column for web addresses. Request Time is when a Private Relay request was made, per Apple's guide, which does not state a time zone. In testing the times in the daily table were whole hours. Read as UTC and turned into a US Pacific date, each matched the Last Private Relay Usage Date on its own row. The hourly table matched the daily table hour for hour over the dates both cover, all in standard time, so both are read as UTC. The guide says the daily table groups requests by day, so its time is not the only time Private Relay was used that day. In testing the day was a US Pacific day, so one UTC date can hold more than one row for a device. A request alone does not show that a person was using the device. The same use can be in both tables. Only the daily table has a city. Tokens Granted and Enablement Source are only in the hourly table. Other columns, such as first and last usage dates, active age, platform and the country settings, are not shown. An Other Fields column is added only for a row that does not line up with its headings or a time that could not be read.",
        "paths": (
            '*/iCloudUsageData Set*.csv',
            '*/other-data-iCloudUsageData*.zip',
            '*/Other Data*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "globe",
    },
    "applePrivacySafariEvents": {
        "name": "Apple Privacy Export - Safari iCloud Events",
        "description": "Safari activity events in iCloud, with times to the second, device model and a city determined from an IP address, which is not a device location, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Do not read City from IP Address or Country from IP Address as the location of the device or of a person. They are the file's IP City and IP Country Code. Apple's guide words them as the city and country an action was taken from, as determined from the IP address on the device. That is a result worked out from an IP address, not a location reported by the device. The guide does not say what method or data matched the IP address to a city, or how accurate the match is. The file does not hold the IP address, so the city cannot be checked from this file. The account sign-in file in the same export lists IP addresses with times, but for sign-ins, not for these events. The file has no field that says whether a VPN, a relay or a mobile network was in use. With any of these, the IP address can be matched to a different city from the one the device was in. A row supports only that Apple's records tie a Safari event from this device model, with the recorded time, to an IP address matched to that city. A change of city between rows does not by itself show travel. Use the city as a lead and look for location records from another source. Reads the table titled Safari Bookmarks, Bookmark Folders Events, Settings, and User Activity with and without Safari Syncing, from the iCloudUsageData CSV in the iCloud Bookmarks zip, as downloaded or unpacked. The table has no column for web addresses, page titles or bookmark names, and a row does not show that a page was visited. In testing on one private export it covered about the last month before the request. The Safari iCloud Events by Hour artifact reads a table that goes back further, to the hour only. In testing every event here also had a row there, and one hourly row could stand for several events. Do not add the two together. Event Time is the file's Event Created Timestamp, the date and time the event was created, per the guide. The guide does not say whether that is when the action happened on the device. It is read as UTC. The file and the guide state no time zone for it. In testing, some of the times fell within minutes of account sign-ins from the same export that are marked UTC, and none did when the times were read as US Pacific. The tested times were all in US standard time. Event Type is reported as stored. The guide calls it the type of event the user performs. It does not list the types or say whether syncing or another automatic process can create an event, so an event alone does not show that a person was using the device. Application is reported as stored; SafariShared.CloudTabs, SafariShared.Settings and SafariShared.WBSCloudBookmarksStore are among the values seen, and the guide does not describe them. Device GUID is the identifier of the device, per the guide. In testing it differed between Application values on one device model, so compare it only between rows with the same Application. Do not count GUIDs as devices. The table has no serial number or device name. IP Domain is the domain of the internet provider, per the guide, and was blank on most rows in testing. Where filled, it may help identify the provider. Record ID is the file's Event Record ID, and can repeat. Other columns, such as OS build, storage plan and the account's country and region, are not shown. An Other Fields column is added only for a row that does not line up with its headings or a time that could not be read.",
        "paths": (
            '*/iCloudUsageData Set*.csv',
            '*/safari-iCloudUsageData*.zip',
            '*/iCloud Bookmarks*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "compass",
    },
    "applePrivacySafariEventsByHour": {
        "name": "Apple Privacy Export - Safari iCloud Events by Hour",
        "description": "Safari record changes in iCloud, by hour, with device model and a city determined from an IP address, which is not a device location, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Do not read City from IP Address or Country from IP Address as the location of the device or of a person. They are the file's IP City and IP Country Code. Apple's guide words them as the city and country an action was taken from, as determined from the IP address on the device. That is a result worked out from an IP address, not a location reported by the device. The guide does not say what method or data matched the IP address to a city, or how accurate the match is. The file does not hold the IP address, so the city cannot be checked from this file. The account sign-in file in the same export lists IP addresses with times, but for sign-ins, not for these events. The file has no field that says whether a VPN, a relay or a mobile network was in use. With any of these, the IP address can be matched to a different city from the one the device was in. A row supports only that Apple's records tie a Safari record change on this device model, with the recorded hour, to an IP address matched to that city. A change of city between rows does not by itself show travel. Use the city as a lead and look for location records from another source. Reads the Summary of Safari Records Events table from the iCloudUsageData CSV in the iCloud Bookmarks zip, as downloaded or unpacked. Apple's guide says the table covers changes to Safari settings through adding, modifying or deleting a record. It has no column for web addresses, page titles or bookmark names, and a row does not show that a page was visited. Event Hour is the date and time on the server when the action was performed, cut to the hour, per the guide. In testing on one private export one row could stand for several events in the hour, so do not count rows as events. The guide does not mention this. The Safari iCloud Events artifact gives times to the second for the most recent rows. Event Hour is read as UTC, with no hours added or taken away. Apple's guide says it is in the Pacific time zone, and the tested data does not agree. Event Hour matched, with no shift, the times to the second in the Safari iCloud Events table, which fit UTC when compared with account sign-ins. Read as UTC, its US Pacific date was the file's own Event Date on every row. Read as Pacific time, the dates did not match on many rows. If the hour matters, confirm it against another record. Event Date is shown as stored and can be the day before the UTC date. Event Type is reported as stored. The guide calls it the type of event the user performs. It does not list the types or say whether syncing or another automatic process can create an event, so an event alone does not show that a person was using the device. Application is reported as stored; SafariShared.CloudTabs, SafariShared.Settings and SafariShared.WBSCloudBookmarksStore are among the values seen, and the guide does not describe them. Device GUID is the identifier of the device, per the guide. In testing it differed between Application values on one device model, so compare it only between rows with the same Application. Do not count GUIDs as devices. The table has no serial number or device name. Record ID is an identifier for the record, per the guide, and can repeat. Rows can share an hour and differ only in Record ID. City and country are blank on rows where the file has none. The Summary of Bookmarks and Bookmark Folders Events table in the same file has no city and is not read. The guide also describes tables for Safari tabs, web pages, settings and first-time use. They were not in the tested export and are not read. Other columns, such as OS build and the account's country and region, are not shown. An Other Fields column is added only for a row that does not line up with its headings or a time that could not be read.",
        "paths": (
            '*/iCloudUsageData Set*.csv',
            '*/safari-iCloudUsageData*.zip',
            '*/iCloud Bookmarks*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "compass",
    },
    "applePrivacyEscrowEvents": {
        "name": "Apple Privacy Export - Escrow Events",
        "description": "Escrow events, which Apple's guide ties to adding a device, removing a device or signing in to a device, with device model and event status, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the Escrow Events for Accounts with Two-Factor Authentication table from the iCloudUsageData CSV in an Other Data zip, as downloaded or unpacked. Apple's guide says these events happen when a user adds a device, removes a device or signs in to a device. It does not state a time zone. In testing every time fell within seconds of an account sign-in, which is marked as UTC, so they are read as UTC. The tested rows were all in standard time. One sign-in can give several rows. Event Type is blank on rows where the file has none. Event Status and Escrow Status are reported as stored; the guide does not list what the Escrow Status numbers mean. In testing the table iCloud Data Protection for a User with Two-Factor Authentication Enabled held the same events with times to the hour only. It is not read. Other columns, such as Password Recovery, Flow ID, the device's build and the account's storage plan, are not shown. An Other Fields column is added only for a row that does not line up with its headings or a time that could not be read.",
        "paths": (
            '*/iCloudUsageData Set*.csv',
            '*/other-data-iCloudUsageData*.zip',
            '*/Other Data*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "shield",
    },
}

import base64
import csv
import hashlib
import io
import json
import os
import posixpath
import re
import shutil
import struct
import tempfile
import zipfile
import zlib
from collections import Counter
from datetime import datetime, timedelta, timezone

import pytz

from scripts.ilapfuncs import (artifact_processor, check_in_embedded_media, check_in_media,
                               logfunc)

_READ_ERRORS = (OSError, zipfile.BadZipFile, zlib.error, RuntimeError, NotImplementedError,
                EOFError, ValueError)

_ACCOUNT_INFORMATION = re.compile(r'(^|/)Apple Account Information[^/]*\.csv$', re.I)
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
_PHOTO_DETAILS = re.compile(r'(^|/)Photo Details[^/]*\.csv$', re.I)
_PHOTO_ALBUM = re.compile(r'(^|/)Albums/[^/]*\.csv$', re.I)
_PHOTO_MEDIA = re.compile(r'(^|/)iCloud Photos[^/]*/(.*/)?[^/]+\.(?!(csv|json|zip|xml|txt|html)$)[^./]+$', re.I)
_DRIVE_DETAILS = re.compile(r'(^|/)Drive Details[^/]*\.csv$', re.I)
_NOTES_DETAILS = re.compile(r'(^|/)Notes Details[^/]*\.csv$', re.I)
_NOTE_FILE = re.compile(r'(^|/)iCloud Notes[^/]*/Notes/(?P<note>.+)/[^/]+$', re.I)
_BOOKMARKS = re.compile(r'(^|/)(Bookmarks|Recently Deleted)[^/]*\.csv$', re.I)
_CONTACT_CARD = re.compile(r'(^|/)[^/]+\.vcf$', re.I)
_CALENDAR = re.compile(r'(^|/)[^/]+\.ics$', re.I)
_MESSAGING_DEVICES = re.compile(r'(^|/)Devices Registered with Apple Messaging[^/]*\.json$', re.I)
_VOICE_MEMO = re.compile(r'(^|/)Voice Memos/(.*/)?[^/]+\.(m4a|qta)$', re.I)
_USAGE_DATA = re.compile(r'(^|/)iCloudUsageData Set[^/]*\.csv$', re.I)
_USAGE_ZIP = re.compile(r'(^|/)other-data-iCloudUsageData[^/]*\.zip$', re.I)
_SAFARI_EVENTS = ('Safari Bookmarks, Bookmark Folders Events, Settings, and User Activity '
                  'with and without Safari Syncing')
_SAFARI_USAGE_ZIP = re.compile(r'(^|/)safari-iCloudUsageData[^/]*\.zip$', re.I)
_INNER_ZIP = re.compile(r'(^|/)Apple_Media_Services[^/]*\.zip$', re.I)
_FEATURES_ZIP = re.compile(r'(^|/)Apple Features Using iCloud[^/]*\.zip$', re.I)
# How RLEAPP names the other files a zip given as the input holds under one name.
_OTHER_VERSION = re.compile(r'~zip-entry-\d+(?=(\.[^./\\]*)?$)')

# A zip found inside another is copied to a temporary file, on disk above this size.
_SPOOL_SIZE = 32 * 1024 * 1024

# A photo, video or recording is read into memory to be shown from a zip, up to this size.
_MEDIA_LIMIT = 512 * 1024 * 1024

# Content types seen in the export, used only to tell whether two headings are exchanged.
_CONTENT_TYPES = {'iOS and tvOS Apps', 'Mac Apps', 'Movie Purchases', 'Movie Rentals',
                  'In-App Purchases'}

# Settings and consent records of the account information file that are not reported.
_ACCOUNT_SETTINGS = (
    'App Store Announcements and Offers', 'Apps, Music, Movies, and More', 'Apple News Updates',
    'Apple Newsletters Preference Opted-In', 'Apple Newsletters Preference Opted-Out',
    'Beats Email Subscription', 'Teacher Engagement Program', 'Apple Survey',
    'Share iCloud Analytics', 'Third Party Email Permission', 'Marketing Communication',
    'Apple Store App Communications', 'Apple Store App Communications Date',
    'AppleCare+ Communications', 'Automatic CAPTCHA Verification',
    'Hardware Personalization Preference', 'Services Personalization Preference',
    'Upgrade Notifications preference', 'Advanced Data Protection Data Collection Disclosure',
    'Privacy Consent Disclosure', 'iCloud Cross Border Consent',
    'iCloud Cross Border Consent Date', 'Apple Cross Border Consent',
    'Apple Regional Entity Consent', 'Apple Regional Entity Consent Date',
    'Apple Data Processing Consent', 'Third Party Transfer Consent')

_DEVICE_EVENTS = 'Device Events Information'
_DEVICE_SUMMARY = 'Summary of Device Events Information'
_PACIFIC = pytz.timezone('America/Los_Angeles')

_DELETED_SECTION = 'Deleted Devices Information'
_MISALIGNED = 'Row that does not match the column headings'

# "Sun Dec 06 19:20:30 GMT 2026". Month names are mapped here because strptime's %b
# follows the examiner's locale.
_JAVA_DATE = re.compile(r'^[A-Za-z]{3} ([A-Za-z]{3}) (\d{1,2}) (\d{2}):(\d{2}):(\d{2}) (GMT|UTC) (\d{4})$')
_MONTHS = {name: number for number, name in enumerate(
    ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'), 1)}
# "Friday August 1,2025 5:59 PM GMT", to the minute.
_LONG_DATE = re.compile(r'^[A-Za-z]+ ([A-Za-z]{3})[a-z]* (\d{1,2}), ?(\d{4}) (\d{1,2}):(\d{2}) ?([AP])M (GMT|UTC)$')
_MONTH_FIRST = re.compile(r'^(0[1-9]|1[0-2])-([0-2]\d|3[01])-(\d{4}) (\d{2}:\d{2}:\d{2})$')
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
        match = _LONG_DATE.match(text)
        if match and match.group(1) in _MONTHS and 1 <= int(match.group(4)) <= 12:
            month, day, year, hour, minute, half, _ = match.groups()
            return datetime(int(year), _MONTHS[month], int(day),
                            int(hour) % 12 + (12 if half == 'P' else 0), int(minute),
                            tzinfo=timezone.utc)
    except ValueError:
        pass
    return None


def _zip_contents(archive, source, wanted, inner_zip=_INNER_ZIP, limit=None):
    """Yield (member name, bytes) for each wanted file, looking one level into the inner zip."""
    for member in archive.infolist():
        name = member.filename
        if member.is_dir():
            continue
        try:
            if wanted.search(name):
                if limit and member.file_size > limit:
                    logfunc(f'{os.path.basename(name)} is over {limit // 1024 ** 2} MB inside '
                            f'{source} and is not shown; unpack the zip to show it')
                    continue
                yield name, archive.read(member)
            elif inner_zip and inner_zip.search(name):
                with tempfile.SpooledTemporaryFile(max_size=_SPOOL_SIZE) as copy:
                    with archive.open(member) as handle:
                        shutil.copyfileobj(handle, copy)
                    copy.seek(0)
                    with zipfile.ZipFile(copy) as inner:
                        yield from _zip_contents(inner, os.path.basename(name), wanted, None, limit)
        except _READ_ERRORS as ex:
            logfunc(f'Could not read {os.path.basename(name)} in {source}: {type(ex).__name__}')


def _with_versions(files_found):
    """Yield (path to read, found path) for each file.

    When a zip given as the input holds different files under one name, RLEAPP stages the others
    beside the first one and does not list them. They are yielded here with the first one's path.
    """
    others = {}
    for path in map(str, files_found):
        # An empty folder of the input is listed too, and may not be there to read.
        if not os.path.isfile(path):
            continue
        yield path, path
        folder, name = os.path.split(path)
        if folder not in others:
            others[folder] = {}
            for other in sorted(os.listdir(folder or '.')):
                first = _OTHER_VERSION.sub('', other)
                if first != other:
                    others[folder].setdefault(first, []).append(other)
        for other in others[folder].get(name, ()):
            yield os.path.join(folder, other), path


def _path_contents(path, wanted, inner_zip=_INNER_ZIP, limit=None):
    """Yield (name, bytes) for each wanted file that a found path is or holds."""
    try:
        if path.lower().endswith('.zip'):
            with zipfile.ZipFile(path) as archive:
                yield from _zip_contents(archive, os.path.basename(path), wanted, inner_zip, limit)
        elif wanted.search(path.replace('\\', '/')):
            with open(path, 'rb') as handle:
                data = handle.read()
            yield path, data
    except _READ_ERRORS as ex:
        logfunc(f'Could not read {os.path.basename(path)}: {type(ex).__name__}')


def _export_texts(files_found, wanted, name_matters=False, inner_zip=_INNER_ZIP):
    """Yield (path, full name, text) for each wanted file, loose or zipped, once per content.

    With name_matters, files with the same content and different names are all read.
    """
    seen = set()
    for staged, path in _with_versions(files_found):
        for name, data in _path_contents(staged, wanted, inner_zip):
            full_name = _OTHER_VERSION.sub('', name.replace('\\', '/'))
            name = posixpath.basename(full_name)
            digest = (hashlib.sha256(data).digest(), name if name_matters else '')
            if digest in seen:
                logfunc(f'{name} was already read from another copy; skipped')
                continue
            seen.add(digest)
            try:
                text = data.decode('utf-8-sig')
            except UnicodeDecodeError:
                logfunc(f'{name} is not valid UTF-8; unreadable characters are replaced')
                text = data.decode('utf-8-sig', 'replace')
            yield path, full_name, text


def _export_files(files_found, wanted):
    """Yield (path, file name, text) for each wanted file, loose or zipped, once per content."""
    for path, name, text in _export_texts(files_found, wanted):
        yield path, posixpath.basename(name), text


def _tables(text, realign=None):
    """Yield (section title, records, misaligned row count) for each table of an export CSV.

    A file holds either one table, or several, each under a line holding only its title. A title
    opens the file or follows a blank line, and has the headings on the next line. Any other row
    with more or fewer values than its table has headings is kept whole, under one name, unless
    realign, given the headings and the row, returns the row put right.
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
        else:
            if len(row) != len(header) and realign:
                row = realign(header, row) or row
            if len(row) != len(header):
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


def _join_trusted_phones(records, _name):
    """Put the two trusted phone number columns together as one."""
    columns = ('Trusted Phone Numbers 1', 'Trusted Phone Numbers 2')
    joined = []
    for record in records:
        if any(name in record for name in columns):
            found = [record[name] for name in columns
                     if record.get(name, '').lower() not in _NO_VALUE]
            record = {name: value for name, value in record.items() if name not in columns}
            record['Trusted Phone Numbers'] = '\n'.join(found)
        joined.append(record)
    return joined


@artifact_processor
def applePrivacyAccountInformation(context):
    sources = []
    records = _records(context.get_files_found(), _ACCOUNT_INFORMATION, sources,
                       _join_trusted_phones)
    headers, data_list = _build(records, (
        ('Last Update Date', ('Last Update Date',), True),
        ('Last Password Change', ('Last Password Change Date',), True),
        ('Account Created', ('Create Date',), True),
        ('Apple Account', ('Apple Account',), False),
        ('First Name', ('First Name',), False),
        ('Last Name', ('Last Name',), False),
        ('Nickname', ('Nickname',), False),
        ('Emails', ('Emails',), False),
        ('Phones', ('Phones',), False),
        ('Trusted Phone Numbers', ('Trusted Phone Numbers',), False),
        ('Official Address', ('Official Address',), False),
        ('Mailing Address', ('Mailing Address',), False),
        ('Payment Type', ('Payment Type',), False),
        ('Language', ('Language',), False),
        ('Apple Account Number', ('Apple Account Number',), False),
    ), dropped=_ACCOUNT_SETTINGS)
    return headers, data_list, '\n'.join(sources)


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


def _note_source(sources, path):
    if path not in sources:
        sources.append(path)


def _folder(path, name):
    """Where a file sits: its folder, inside the zip it came from when there is one."""
    return (path if path.lower().endswith('.zip') else '', posixpath.dirname(name))


def _media_index(files_found):
    """Return {(folder, file name): items} for the photos and videos.

    An item is (found path, staged path, None), or (zip path, zip path, member). A zip can hold
    several files under one name.
    """
    index = {}
    for staged, path in _with_versions(files_found):
        if not path.lower().endswith('.zip'):
            name = path.replace('\\', '/')
            if _PHOTO_MEDIA.search(name):
                index.setdefault((_folder(path, name), posixpath.basename(name)), []).append(
                    (path, staged, None))
            continue
        try:
            with zipfile.ZipFile(staged) as archive:
                for member in archive.infolist():
                    name = member.filename
                    if not member.is_dir() and _PHOTO_MEDIA.search(name):
                        index.setdefault((_folder(path, name), posixpath.basename(name)), []).append(
                            (path, staged, member))
        except _READ_ERRORS as ex:
            logfunc(f'Could not read {os.path.basename(path)}: {type(ex).__name__}')
    return index


def _fingerprint(path):
    """Return a file's (size, CRC-32), the pair a zip records for its members."""
    size = crc = 0
    try:
        with open(path, 'rb') as handle:
            while block := handle.read(1 << 20):
                size, crc = size + len(block), zlib.crc32(block, crc)
    except OSError as ex:
        logfunc(f'Could not read {os.path.basename(path)}: {type(ex).__name__}')
        return path, None
    return size, crc


def _by_content(items):
    """Return {(size, CRC-32): item}, so copies of one photo count once."""
    found = {}
    for item in items:
        _, staged, member = item
        key = (member.file_size, member.CRC) if member else _fingerprint(staged)
        found.setdefault(key, item)
    return found


def _show_file(path, staged, name):
    """Check a file outside a zip in for the report and return its reference, or ''."""
    if staged == path:
        return check_in_media(path, name) or ''
    try:
        with open(staged, 'rb') as handle:
            return check_in_embedded_media(path, handle.read(), name) or ''
    except OSError as ex:
        logfunc(f'Could not read {os.path.basename(staged)}: {type(ex).__name__}')
    return ''


def _show_media(item, name, archives):
    """Check a photo or video in for the report and return its reference, or ''."""
    path, staged, member = item
    if member is None:
        return _show_file(path, staged, name)
    if member.file_size > _MEDIA_LIMIT:
        logfunc(f'{name} is over {_MEDIA_LIMIT // 1024 ** 2} MB inside {os.path.basename(path)} '
                'and is not shown; unpack the zip to show it')
        return ''
    try:
        if staged not in archives:
            archives[staged] = zipfile.ZipFile(staged)
        data = archives[staged].read(member)
    except _READ_ERRORS as ex:
        logfunc(f'Could not read {name} in {os.path.basename(path)}: {type(ex).__name__}')
        return ''
    return check_in_embedded_media(path, data, name) or ''


@artifact_processor
def applePrivacyPhotos(context):
    files_found = context.get_files_found()
    sources, details, albums = [], [], {}
    for path, name, text in _export_texts(files_found, _PHOTO_DETAILS):
        _note_source(sources, path)
        for _, records, _ in _tables(text):
            details.extend((_folder(path, name), record) for record in records)
    for path, name, text in _export_texts(files_found, _PHOTO_ALBUM, name_matters=True):
        _note_source(sources, path)
        album = os.path.splitext(posixpath.basename(name))[0]
        for _, records, _ in _tables(text):
            for record in records:
                names = albums.setdefault(record.get('Images', ''), [])
                if album not in names:
                    names.append(album)

    index = _media_index(files_found)
    by_name = {}
    for (_, name), items in index.items():
        by_name.setdefault(name, []).extend(items)
    contents = {name: _by_content(items) for name, items in by_name.items() if len(items) > 1}
    rows, shown = [], {}
    names = [record.get('imgName', '') for _, record in details]
    repeated = {name for name, count in Counter(names).items() if count > 1}
    for (folder, record), name in zip(details, names):
        # Another folder's file is used only when no other row has the name.
        items = index.get((folder, name)) or ([] if name in repeated else by_name.get(name, []))
        if len(items) > 1:
            items = list(_by_content(items).values())
        item = items[0] if len(items) == 1 else None
        if item is not None:
            shown.setdefault(name, []).append(item)
        rows.append((name, record, item))
    for name, items in by_name.items():
        if name in shown and name not in contents:
            continue
        used = _by_content(shown.get(name, []))
        left = contents.get(name) or _by_content(items)
        rows.extend((name, {'imgName': name}, item) for key, item in left.items() if key not in used)

    archives, records = {}, []
    try:
        for name, record, item in rows:
            if item is not None:
                _note_source(sources, item[0])
            records.append(('', {**record, 'Albums': ' | '.join(albums.get(name, ())),
                                 'Media': _show_media(item, name, archives) if item else ''}))
    finally:
        for archive in archives.values():
            archive.close()
    headers, data_list = _build(records, (
        ('Original Creation Date', ('originalCreationDate',), True),
        ('Import Date', ('importDate', 'Import Date'), True),
        ('Media', ('Media',), False),
        ('File Name', ('imgName',), False),
        ('Albums', ('Albums',), False),
        ('View Count (as stored)', ('viewCount',), False),
        ('Favorite', ('favorite',), False),
        ('Hidden', ('hidden',), False),
        ('Deleted', ('deleted',), False),
        ('File Checksum', ('fileChecksum',), False),
    ))
    headers = tuple(('Media', 'media') if header == 'Media' else header for header in headers)
    return headers, data_list, '\n'.join(sources)


def _year_first(records, _name):
    """Rewrite month first times with no zone as year first text, so they sort."""
    for record in records:
        for key in ('Created On', 'Modified On', 'Last Opened On'):
            match = _MONTH_FIRST.match(record.get(key, ''))
            if match:
                month, day, year, clock = match.groups()
                record[key] = f'{year}-{month}-{day} {clock}'
    return records


@artifact_processor
def applePrivacyDriveFiles(context):
    # A zip is read only when it is the input itself, where its members are found by name.
    sources = []
    records = _records(context.get_files_found(), _DRIVE_DETAILS, sources, _year_first)
    headers, data_list = _build(records, (
        ('Modified On (no zone stated)', ('Modified On',), False),
        ('Created On (no zone stated)', ('Created On',), False),
        ('Last Opened On (no zone stated)', ('Last Opened On',), False),
        ('Title', ('Title',), False),
        ('Type', ('Type',), False),
        ('Size (as stored)', ('Size',), False),
        ('Favourite', ('Favourite',), False),
        ('Base Hash', ('Base Hash',), False),
    ), nothing=_NO_ANSWER)
    return headers, data_list, '\n'.join(sources)


def _listed_notes(files_found):
    """Yield (path, zip it is in or '', full name, text bytes or None, fingerprint).

    These are the files of the Notes folder. The bytes are given for text files only.
    """
    for staged, path in _with_versions(files_found):
        name = path.replace('\\', '/')
        try:
            if _NOTE_FILE.search(name):
                data = None
                if name.lower().endswith('.txt'):
                    with open(staged, 'rb') as handle:
                        data = handle.read()
                yield path, '', name, data, _fingerprint(staged)
            elif name.lower().endswith('.zip'):
                with zipfile.ZipFile(staged) as archive:
                    for member in archive.infolist():
                        name = member.filename
                        if not member.is_dir() and _NOTE_FILE.search(name):
                            yield path, path, name, (
                                archive.read(member) if name.lower().endswith('.txt') else None
                            ), (member.file_size, member.CRC)
        except _READ_ERRORS as ex:
            logfunc(f'Could not read {posixpath.basename(name)}: {type(ex).__name__}')


def _note_files(files_found, sources):
    """Return {(location, note folder): (texts, other file names, files)} for the Notes folder.

    Files is a set of (file name, size, CRC-32), which tells a copy from another note.
    """
    notes = {}
    for path, container, name, data, fingerprint in _listed_notes(files_found):
        match = _NOTE_FILE.search(name)
        location = (container, posixpath.dirname(name[:match.start('note') - len('Notes/')]))
        texts, others, files = notes.setdefault((location, match.group('note')), ([], [], set()))
        _note_source(sources, path)
        file_name = posixpath.basename(name)
        files.add((file_name, *fingerprint))
        if data is None:
            others.append(file_name)
        else:
            texts.append(data.decode('utf-8-sig', 'replace').strip())
    return notes


@artifact_processor
def applePrivacyNotes(context):
    files_found, sources, details = context.get_files_found(), [], []
    for path, name, text in _export_texts(files_found, _NOTES_DETAILS):
        _note_source(sources, path)
        for _, records, _ in _tables(text):
            details.extend((_folder(path, name), record) for record in _year_first(records, name))
    notes = _note_files(files_found, sources)

    shown = {}

    def part_and_title(key):
        (_, folder), title = key
        return posixpath.basename(folder), title

    def with_files(record, key):
        texts, others, files = notes.pop(key)
        shown.setdefault(part_and_title(key), []).append(files)
        record['Text'] = '\n\n'.join(texts)
        if others:
            record["Other files in the note's folder"] = ', '.join(others)

    def is_copy(key):
        # Zipped and unpacked copies of one part only; another part's note is not a copy.
        return any(notes[key][2] <= files for files in shown.get(part_and_title(key), ()))
    titles = Counter(record.get('Title', '') for _, record in details)
    here = Counter((location, record.get('Title', '')) for location, record in details)
    unmatched = []
    for location, record in details:
        title = record.get('Title', '')
        if here[(location, title)] == 1 and (location, title) in notes:
            with_files(record, (location, title))
        elif titles[title] == 1:
            unmatched.append(record)
    for record in unmatched:
        keys = {frozenset(notes[key][2]): key for key in notes if key[1] == record.get('Title', '')}
        if len(keys) == 1:
            with_files(record, *keys.values())
    records = [('', record) for _, record in details]
    for key in list(notes):
        if is_copy(key):
            continue
        record = {'Title': key[1]}
        with_files(record, key)
        records.append(('', record))
    headers, data_list = _build(records, (
        ('Modified On (no zone stated)', ('Modified On',), False),
        ('Created On (no zone stated)', ('Created On',), False),
        ('Title', ('Title',), False),
        ('Text', ('Text',), False),
        ('Pinned', ('Pinned',), False),
        ('Deleted', ('Deleted',), False),
        ('Drawing/Handwriting', ('Drawing/Handwriting',), False),
    ))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyBookmarks(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _BOOKMARKS, sources), (
        ('Modified On', ('modifiedOn',), True),
        ('Title', ('Title', 'Name'), False),
        ('URL', ('URL',), False),
        ('Favorite', ('favorite',), False),
        ('Deleted', ('deleted',), False),
        ('File', None, False),
    ))
    return headers, data_list, '\n'.join(sources)


def _components(text, kinds):
    """Yield (kind, properties) for each vCard or iCalendar component of the given kinds.

    A property is (name, {parameter: values}, value, label group). Folded lines are joined, and
    the properties of a component inside another, such as an alarm, are left out.
    """
    stack, properties = [], []
    for line in re.sub(r'\r?\n[ \t]', '', text).splitlines():
        match = re.match(r'([^:;]+)((?:;(?:"[^"]*"|[^":])*)?):(.*)$', line)
        if not match:
            continue
        name, parameters, value = match.groups()
        group, _, name = name.rpartition('.')
        name = name.upper()
        if name == 'BEGIN':
            stack.append(value.strip().upper())
            if stack[-1] in kinds:
                properties = []
        elif name == 'END':
            if stack and stack.pop() in kinds:
                yield value.strip().upper(), properties
        elif stack and stack[-1] in kinds:
            found = {}
            for part in re.findall(r';((?:"[^"]*"|[^;"])*)', parameters):
                key, _, setting = part.partition('=')
                found.setdefault(key.upper(), []).extend(
                    item.strip('"') for item in re.findall(r'"[^"]*"|[^,]+', setting))
            properties.append((name, found, value, group))


def _unescape(value):
    """Undo the backslash escapes of a vCard or iCalendar text value."""
    return re.sub(r'\\(.)', lambda match: '\n' if match.group(1) in 'nN' else match.group(1),
                  value).strip()


def _parts(value):
    """Join the parts of a structured value, such as an address, that are not empty."""
    return ', '.join(part for part in map(_unescape, re.split(r'(?<!\\);', value)) if part)


_CARD_COLUMNS = {'TEL': 'Phone Numbers', 'EMAIL': 'Email Addresses', 'ADR': 'Addresses',
                 'ORG': 'Organization', 'FN': 'Name'}
_CARD_LEFT_OUT = {'N', 'VERSION', 'PRODID', 'REV', 'UID', 'PHOTO', 'X-ABLABEL', 'X-ABADR',
                  'X-IMAGETYPE', 'X-IMAGEHASH', 'X-ABSHOWAS', 'X-ADDRESSBOOKSERVER-KIND',
                  'X-ADDRESSBOOKSERVER-MEMBER'}


def _card_id(value):
    return value.strip().lower().rpartition(':')[2]


def _card_photo(properties, path, name):
    """Check a contact's photo in for the report and return its reference, or ''."""
    for key, parameters, value, _ in properties:
        encoding = [item.lower() for item in parameters.get('ENCODING', [])]
        if key != 'PHOTO' or not ('BASE64' in parameters or 'b' in encoding or 'base64' in encoding):
            continue
        try:
            data = base64.b64decode(re.sub(r'\s', '', value), validate=True)
        except ValueError:
            logfunc('A contact photo could not be decoded and is not shown')
            continue
        return check_in_embedded_media(path, data, name) or ''
    return ''


def _card_record(properties):
    """Return a contact card's values by column name."""
    labels = {group: re.sub(r'^_\$!<(.*)>!\$_$', r'\1', _unescape(value))
              for name, _, value, group in properties if name == 'X-ABLABEL' and group}
    values = {}
    for name, parameters, value, group in properties:
        if name in _CARD_LEFT_OUT:
            continue
        shown = _parts(value) if name in ('ADR', 'ORG') else _unescape(value)
        kinds = [kind for kind in parameters.get('TYPE', [])
                 if kind.lower() not in ('pref', 'voice', 'internet')]
        label = labels.get(group) or ', '.join(kinds)
        if shown:
            values.setdefault(_CARD_COLUMNS.get(name, name), []).append(
                f'{shown} ({label})' if label else shown)
    return {name: '\n'.join(found) for name, found in values.items()}


@artifact_processor
def applePrivacyContacts(context):
    sources, cards, groups = [], [], {}
    for path, _, text in _export_texts(context.get_files_found(), _CONTACT_CARD):
        _note_source(sources, path)
        for _, properties in _components(text, {'VCARD'}):
            single = {name: value for name, _, value, _ in properties}
            if single.get('X-ADDRESSBOOKSERVER-KIND', '').strip().lower() == 'group':
                for name, _, value, _ in properties:
                    if name == 'X-ADDRESSBOOKSERVER-MEMBER':
                        groups.setdefault(_card_id(value), []).append(_unescape(single.get('FN', '')))
            else:
                cards.append((path, single, properties))
    records = []
    for path, single, properties in cards:
        record = _card_record(properties)
        record['REV'] = single.get('REV', '')
        record['Groups'] = ' | '.join(groups.get(_card_id(single.get('UID', '')), ()))
        record['Photo'] = _card_photo(properties, path, record.get('Name', ''))
        records.append(('', record))
    headers, data_list = _build(records, (
        ('Revised', ('REV',), True),
        ('Name', ('Name',), False),
        ('Phone Numbers', ('Phone Numbers',), False),
        ('Email Addresses', ('Email Addresses',), False),
        ('Organization', ('Organization',), False),
        ('Addresses', ('Addresses',), False),
        ('Groups', ('Groups',), False),
        ('Photo', ('Photo',), False),
    ))
    headers = tuple(('Photo', 'media') if header == 'Photo' else header for header in headers)
    return headers, data_list, '\n'.join(sources)


def _calendar_time(parameters, value):
    """Return (UTC datetime or '', the value with its zone as stored)."""
    zone = parameters.get('TZID', [''])[0]
    stored = f'{value} {zone}'.strip()
    match = re.match(r'^(\d{8}T\d{6})(Z?)$', value.strip())
    try:
        if match and match.group(2):
            return datetime.strptime(match.group(1), '%Y%m%dT%H%M%S').replace(tzinfo=timezone.utc), stored
        if match and zone:
            moment = datetime.strptime(match.group(1), '%Y%m%dT%H%M%S')
            return pytz.timezone(zone).localize(moment).astimezone(timezone.utc), stored
    except (ValueError, OverflowError, pytz.UnknownTimeZoneError):
        logfunc('A calendar time could not be converted to UTC and is shown only as stored')
    return '', stored


# Event values left out of Other Fields: shown in a column, or bookkeeping of the format.
_EVENT_LEFT_OUT = {'SUMMARY', 'LOCATION', 'DESCRIPTION', 'ORGANIZER', 'STATUS', 'RRULE', 'DURATION',
                   'UID', 'DTSTAMP', 'SEQUENCE', 'TRANSP'}


def _person(parameters, value):
    """Return a calendar person as name, address and reply status."""
    address = parameters.get('EMAIL', [''])[0] or re.sub(r'^mailto:', '', value.strip(), flags=re.I)
    name = parameters.get('CN', [''])[0]
    shown = f'{name} <{address}>' if name and name != address else address
    status = parameters.get('PARTSTAT', [''])[0]
    return f'{shown} ({status})' if status else shown


@artifact_processor
def applePrivacyCalendar(context):
    sources, data_list = [], []
    for path, full_name, text in _export_texts(context.get_files_found(), _CALENDAR):
        _note_source(sources, path)
        calendar = os.path.splitext(posixpath.basename(full_name))[0]
        for kind, properties in _components(text, {'VEVENT', 'VTODO'}):
            times, texts, people = {}, {}, []
            for name, parameters, value, _ in properties:
                if name in ('DTSTART', 'DTEND', 'DUE', 'CREATED', 'LAST-MODIFIED'):
                    times[name] = _calendar_time(parameters, value)
                elif name == 'ORGANIZER':
                    texts[name] = _person(parameters, value)
                elif name == 'ATTENDEE':
                    people.append(_person(parameters, value))
                else:
                    shown = _unescape(value)
                    if 'TZID' in parameters:
                        shown = _calendar_time(parameters, value)[1]
                    texts[name] = '\n'.join(filter(None, (texts.get(name), shown)))
            start = times.get('DTSTART', ('', ''))
            end = times.get('DTEND') or times.get('DUE') or (
                '', f"duration {texts['DURATION']}" if texts.get('DURATION') else '')
            data_list.append((
                start[0], end[0], times.get('CREATED', ('', ''))[0],
                times.get('LAST-MODIFIED', ('', ''))[0], start[1], end[1],
                'Reminder' if kind == 'VTODO' else 'Event', texts.get('SUMMARY', ''),
                texts.get('LOCATION', ''), texts.get('DESCRIPTION', ''), texts.get('ORGANIZER', ''),
                '\n'.join(people), texts.get('STATUS', ''), texts.get('RRULE', ''), calendar,
                '\n'.join(f'{name}: {value}' for name, value in texts.items()
                          if value and name not in _EVENT_LEFT_OUT)))
    headers = (('Start', 'datetime'), ('End', 'datetime'), ('Created', 'datetime'),
               ('Last Modified', 'datetime'), 'Start as Stored', 'End as Stored', 'Type', 'Summary',
               'Location', 'Description', 'Organizer', 'Attendees', 'Status', 'Repeat Rule', 'Calendar',
               'Other Fields')
    if not any(row[-1] for row in data_list):
        headers, data_list = headers[:-1], [row[:-1] for row in data_list]
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyMessagingDevices(context):
    sources, data_list = [], []
    for path, name, text in _export_files(context.get_files_found(), _MESSAGING_DEVICES):
        try:
            content = json.loads(text)
            devices, handles = content['devices'], content.get('user-handles') or []
            rows = [(device.get('device-name', ''), device.get('hardware-version', ''),
                     device.get('os-version', ''), device.get('software-version', ''),
                     device.get('device-trust-level', ''),
                     '\n'.join(map(str, device.get('registrations') or [])),
                     '\n'.join(map(str, handles)),
                     device.get('user-trust-level') or content.get('user-trust-level') or '')
                    for device in devices]
        except (ValueError, KeyError, TypeError, AttributeError) as ex:
            logfunc(f'{name} is not in a known layout: {type(ex).__name__}')
            continue
        _note_source(sources, path)
        data_list.extend(rows)
    headers = ('Device Name', 'Hardware Version', 'OS Version', 'Software Version',
               'Device Trust Level', 'Services', 'User Handles', 'User Trust Level')
    if not any(row[-1] for row in data_list):
        headers, data_list = headers[:-1], [row[:-1] for row in data_list]
    return headers, data_list, '\n'.join(sources)


def _movie_header(data):
    """Return (created, modified, seconds) from an MPEG-4 file's movie header, or blanks."""
    def boxes(start, end):
        while start + 8 <= end:
            size, kind = struct.unpack_from('>I4s', data, start)
            body = start + 8
            if size == 1 and start + 16 <= end:
                size, body = struct.unpack_from('>Q', data, start + 8)[0], start + 16
            elif size == 0:
                size = end - start
            if size < body - start or start + size > end:
                return
            yield kind, body, start + size
            start += size
    for kind, start, end in boxes(0, len(data)):
        if kind != b'moov':
            continue
        for inner, body, stop in boxes(start, end):
            layout = '>QQIQ' if inner == b'mvhd' and data[body:body + 1] == b'\x01' else '>IIII'
            if inner != b'mvhd' or body + 4 + struct.calcsize(layout) > stop:
                continue
            created, modified, scale, length = struct.unpack_from(layout, data, body + 4)
            return (*(_from_1904(value) for value in (created, modified)),
                    round(length / scale, 1) if scale else '')
    return '', '', ''


def _from_1904(seconds):
    try:
        return datetime(1904, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds) if seconds else ''
    except OverflowError:
        return ''


@artifact_processor
def applePrivacyVoiceMemos(context):
    sources, data_list, seen = [], [], set()
    for staged, path in _with_versions(context.get_files_found()):
        for full_name, data in _path_contents(staged, _VOICE_MEMO, _FEATURES_ZIP, _MEDIA_LIMIT):
            name = os.path.basename(_OTHER_VERSION.sub('', full_name))
            key = (name, hashlib.sha256(data).digest())
            if key in seen:
                continue
            seen.add(key)
            _note_source(sources, path)
            if path.lower().endswith('.zip'):
                media = check_in_embedded_media(path, data, name)
            else:
                media = _show_file(path, staged, name)
            created, modified, seconds = _movie_header(data)
            data_list.append((created, modified, media or '', name, seconds))
    headers = (('Created', 'datetime'), ('Modified', 'datetime'), ('Recording', 'media'), 'File Name',
               'Length (seconds)')
    return headers, data_list, '\n'.join(sources)


def _join_services(header, row):
    """Return the row with its Services Enabled list put back in one value, or None.

    The file writes the list as "("a","b")", which reads as several values.
    """
    if 'Services Enabled' not in header or len(row) <= len(header):
        return None
    start = header.index('Services Enabled')
    end = len(row) - (len(header) - start - 1)
    if not row[start].lstrip().startswith('(') or not row[end - 1].rstrip(' "').endswith(')'):
        return None
    return [*row[:start], ','.join(row[start:end]), *row[end:]]


def _usage_records(files_found, tables, sources, inner_zip=_USAGE_ZIP):
    """Yield (table title, record) for the named tables of the iCloud usage data."""
    for path, name, text in _export_texts(files_found, _USAGE_DATA, inner_zip=inner_zip):
        # The file writes this title without quotes, so its commas would split it.
        text = re.sub(rf'^{_SAFARI_EVENTS}[ \r]*$', f'"{_SAFARI_EVENTS}"', text, flags=re.M)
        for title, records, misaligned in _tables(text, _join_services):
            if title not in tables:
                continue
            if misaligned:
                logfunc(f'{posixpath.basename(name)}: {misaligned} row(s) of {title} '
                        'do not match its heading line and are shown whole in Other Fields')
            if records:
                _note_source(sources, path)
            for record in records:
                yield title, record


def _pacific_to_utc(value):
    """Return a US Pacific wall time as UTC text, or '' when it has no single UTC time."""
    try:
        moment = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
        return _PACIFIC.localize(moment, is_dst=None).astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
    except (ValueError, OverflowError, pytz.InvalidTimeError):
        return ''


def _device_events(files_found, sources):
    for title, record in _usage_records(files_found, {_DEVICE_EVENTS, _DEVICE_SUMMARY}, sources):
        stored = record.get('Event Created Timestamp', '')
        record['Event Time'] = _pacific_to_utc(stored) if title == _DEVICE_SUMMARY else stored
        record['Services Enabled'] = ', '.join(
            part for part in (cell.strip(' "()') for cell in record.get('Services Enabled', '').split(','))
            if part)
        yield title, record


@artifact_processor
def applePrivacyDeviceEvents(context):
    sources = []
    headers, data_list = _build(_device_events(context.get_files_found(), sources), (
        ('Event Time', ('Event Time',), True),
        ('Time as Stored', ('Event Created Timestamp',), False),
        ('Event Type', ('Event Type',), False),
        ('City from IP Address', ('IP City',), False),
        ('Country from IP Address', ('IP Country Code',), False),
        ('IP Domain', ('IP Domain',), False),
        ('Device Model', ('Device Model',), False),
        ('Hardware Version', ('Hardware Version',), False),
        ('OS Version', ('OS Version',), False),
        ('UDID Number (as stored)', ('UDID Number',), False),
        ('Services Enabled', ('Services Enabled',), False),
        ('Table', None, False),
    ), show_rest=False)
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyKeychainEvents(context):
    sources = []
    records = _usage_records(context.get_files_found(), {'Keychain Feature Events'}, sources)
    headers, data_list = _build(records, (
        ('Last Event Time', ('Last Event Timestamp',), True),
        ('Event Type', ('Event Type',), False),
        ('Event Count', ('Event Count',), False),
        ('City from IP Address', ('IP City',), False),
        ('Country from IP Address', ('IP Country Code',), False),
        ('IP Domain', ('IP Domain',), False),
        ('Device Model', ('Device Model',), False),
        ('OS Version', ('OS Version',), False),
        ('Device GUID', ('Device GUID',), False),
        ('Device Status', ('Device Status',), False),
        ('Keychain Device Status', ('Keychain Device Status',), False),
    ), show_rest=False)
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyPrivateRelay(context):
    sources = []
    records = _usage_records(context.get_files_found(), {
        'Daily iCloud Private Relay Requests', 'Hourly iCloud Private Relay Requests'}, sources)
    headers, data_list = _build(records, (
        ('Request Time', ('Private Relay Request Timestamp',), True),
        ('City from IP Address', ('IP City',), False),
        ('Device Model', ('Device Model',), False),
        ('OS Version', ('OS Version',), False),
        ('Device GUID', ('Device GUID',), False),
        ('Subscriber Type', ('Subscriber Type',), False),
        ('Tokens Granted', ('Private Relay Tokens Granted',), False),
        ('Enablement Source', ('Enablement Source',), False),
        ('Table', None, False),
    ), show_rest=False)
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacySafariEvents(context):
    sources = []
    records = _usage_records(context.get_files_found(), {_SAFARI_EVENTS}, sources, _SAFARI_USAGE_ZIP)
    headers, data_list = _build(records, (
        ('Event Time', ('Event Created Timestamp',), True),
        ('City from IP Address', ('IP City',), False),
        ('Country from IP Address', ('IP Country Code',), False),
        ('IP Domain', ('IP Domain',), False),
        ('Event Type', ('Event Type',), False),
        ('Application', ('Application',), False),
        ('Device Model', ('Device Model',), False),
        ('OS Version', ('OS Version',), False),
        ('Device GUID', ('Device GUID',), False),
        ('Record ID', ('Event Record ID',), False),
    ), show_rest=False)
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacySafariEventsByHour(context):
    sources = []
    records = _usage_records(context.get_files_found(), {'Summary of Safari Records Events'}, sources, _SAFARI_USAGE_ZIP)
    headers, data_list = _build(records, (
        ('Event Hour', ('Event Hour',), True),
        ('Event Date (as stored)', ('Event Date',), False),
        ('City from IP Address', ('IP City',), False),
        ('Country from IP Address', ('IP Country Code',), False),
        ('Event Type', ('Event Type',), False),
        ('Application', ('Application',), False),
        ('Device Model', ('Device Model',), False),
        ('OS Version', ('OS Version',), False),
        ('Device GUID', ('Device GUID',), False),
        ('Record ID', ('Record ID',), False),
    ), show_rest=False)
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyEscrowEvents(context):
    sources = []
    records = _usage_records(context.get_files_found(), {
        'Escrow Events for Accounts with Two-Factor Authentication'}, sources)
    headers, data_list = _build(records, (
        ('Event Time', ('Event Created Timestamp',), True),
        ('Event Type', ('Event Type',), False),
        ('Event Status', ('Event Status',), False),
        ('Type Of Action', ('Type Of Action',), False),
        ('Device Model', ('Device Model',), False),
        ('Platform', ('Platform',), False),
        ('OS Version', ('OS Version',), False),
        ('Escrow Status', ('Escrow Status',), False),
        ('Remaining Attempts', ('Remaining Attempts',), False),
        ('Asset Identifier', ('Asset Identifier',), False),
    ), show_rest=False)
    return headers, data_list, '\n'.join(sources)
