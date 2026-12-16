"""Grindr law enforcement return (JSON layout).

A return is one folder (delivered as one zip) holding a ``<name>_report`` folder per section,
each with a ``<name>_report.json`` and, for chat, albums and profile media, the media files
named in it. Two returns parsed in one input are kept apart by the folder above the
``*_report`` folders, reported as Return Folder (with parent folders added when two returns
sit in folders of the same name).
"""

__artifacts_v2__ = {
    "grindrMessages": {
        "name": "Grindr Return - Messages",
        "description": "Chat messages from chat_report/chat_report.json of a Grindr law "
                       "enforcement return, one row per message, with the media file the "
                       "message names shown inline.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "The return records no identifier for a conversation or for the other party: "
                 "each conversation holds only its messages and isMuted, and each message names "
                 "its sender by display name. Conversation is therefore the folder and the "
                 "conversation's position in the file (1 = first), not an id from the provider. "
                 "Sender (display name) is reported as stored; a display name is not unique "
                 "and can change. A sender stored as null is shown as (null), an empty "
                 "sender as (empty) and a message with no sender key as (no sender key); the "
                 "three are kept apart, and a display name that reads like "
                 "one of them, such as (null), is shown inside one more pair of double quotes. A "
                 "sender that is not text (a number, true/false, a list or an object) is shown "
                 "as JSON, and a text sender that itself reads as JSON, such as 123 or true, is "
                 "shown as a JSON string in double quotes, so the number 123 and a display name "
                 "of 123 differ; so is a text sender holding a line break. A null sender can appear in a conversation that also holds the profile name, another "
                 "name, both or neither; the return does not say whose messages these are. "
                 "Sender = Profile Display Name compares the sender with "
                 "publicProfile.displayName in the same return's "
                 "law_enforcement_profile_report.json, as it stands in that file, and that file "
                 "is listed as a source; it is blank "
                 "when that file is absent or its displayName is absent or not text, and for a "
                 "message with no sender key, which has no value to compare. An empty sender "
                 "and an empty displayName compare as Yes. It is not a direction, and the Sender Names "
                 "artifact lists every sender value with its conversation and message counts. "
                 "The return records no direction, so the conversation view does not place "
                 "messages on a sent or received side. "
                 "Type is reported as stored. Text is body.text, or body.reply on records that "
                 "carry a reply and no text; a record carrying both has its reply in Other Body "
                 "Fields. A body that is not a JSON object is reported there as body=<value>, and a "
                 "body.file that is not text as file=<value>. A lat or lon that is not a "
                 "number, is not finite, or lies outside -90 to 90 for a latitude or -180 to "
                 "180 for a longitude, is left out of Latitude and Longitude and reported there as stored, "
                 "for example lat=\"43.5\". Latitude and Longitude are the coordinates a "
                 "message carries, which is what was sent; the return does not say they are "
                 "where the sender or the account was. They are also written to the KML export, "
                 "each point timed by its message. A record can hold null for type, sender, "
                 "body and retracted and carry only a reaction; it is reported as stored, with "
                 "the sender as (null) and the other three columns blank. Media is the file named in "
                 "body.file, looked up by exact name in the same return's chat_report folder; "
                 "Media File keeps the name when no such file exists. Album Name is the name "
                 "printed in the message; albums_report.json carries no album name, so the "
                 "message is not linked to an album there. Body fields not listed above are "
                 "reported as name=value in Other Body Fields, one per line with the value as "
                 "JSON (text in double quotes), and logged by name. Time is the "
                 "ISO 8601 value with a Z suffix, read as UTC; a value present in another form, "
                 "or not a valid date, is left blank and logged (the first such value per file "
                 "and field, in every Grindr artifact that reads times). A conversation or message entry that is not a JSON "
                 "object is logged and left out, and conversation positions still count it. "
                 "Retracted is reported as stored. Reactions is the stored list as JSON: an "
                 "empty list is shown as [], and the column is blank only when the message has "
                 "no reactions value or holds null. "
                 "Mute state is per conversation and is in the Conversations artifact. "
                 "Return Folder is the name of the folder holding the return's *_report "
                 "folders, or the input's name (a zip or tar without its extension, or the "
                 "folder) when the return is itself the input, with parent folders added when "
                 "two returns in one run share a name; "
                 "the JSON files do not carry the account's own profile id. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/chat_report/*', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "all",
        "artifact_icon": "messages",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation",
                "conversationLabelColumn": "Conversation",
                "textColumn": "Text",
                "timeColumn": "Time",
                "senderColumn": "Sender (display name)",
                "mediaColumn": "Media",
            }
        },
    },
    "grindrConversations": {
        "name": "Grindr Return - Conversations",
        "description": "One row per conversation in chat_report/chat_report.json of a Grindr "
                       "law enforcement return, with its mute state, message count, first and "
                       "last message times and the sender display names it holds.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "Conversation is the folder and the conversation's position in the file, the "
                 "same key the Messages artifact uses; the return carries no conversation or "
                 "counterparty id. Senders lists the distinct sender display names in the "
                 "conversation, in first-seen order, one per line; a null sender is listed as "
                 "(null), an empty one as (empty) and a message with no sender key as (no sender "
                 "key), and a name that reads like one of them is quoted "
                 "and a sender that is not text is shown as JSON, as in Messages. Messages is the number of message entries; "
                 "when some entries are not JSON objects it reads N of M read, and it is blank "
                 "when the conversation's messages value is not a list. Muted is isMuted as stored. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/chat_report/chat_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
    },
    "grindrSenderNames": {
        "name": "Grindr Return - Sender Names",
        "description": "Each distinct sender display name in chat_report/chat_report.json of a "
                       "Grindr law enforcement return, with how many conversations and messages "
                       "carry it and its first and last message times.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "Messages name their sender by display name only. Sender = Profile Display "
                 "Name compares the value with publicProfile.displayName in the same return, as "
                 "it stands in that file; two profiles can share a name and a profile can change "
                 "its name, so the comparison does not establish who sent a message; it is blank for "
                 "messages with no sender key and when the profile holds no text displayName. A null "
                 "sender is listed as (null), an empty one as (empty) and messages with no sender "
                 "key as (no sender key); they are separate rows. "
                 "Rows are counted by the stored value and its type. A display name that reads "
                 "like a placeholder, such as (null), is shown inside one more pair of double "
                 "quotes, and a sender that is not text is shown as JSON, as in Messages and "
                 "Conversations. The profile report used for the "
                 "comparison is listed as a source. "
                 "Rows are ordered by conversation count, then message count. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/chat_report/chat_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "grindrChatMedia": {
        "name": "Grindr Return - Chat Media",
        "description": "Media files of the chat section of a Grindr law enforcement return: "
                       "the files listed in mediaFiles of chat_report.json, the files named by "
                       "messages, and any other file in the chat_report folder.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "Media File Timestamp is mediaFiles[].timestampUTC, read as UTC; the provider "
                 "does not say what event it records. In mediaFiles and On Disk say whether the "
                 "name appears in mediaFiles and whether a file of that name is in the folder. "
                 "One row per mediaFiles entry, then one row for each name found only on disk or "
                 "only in a message. A name listed twice in mediaFiles gets two rows; the same name can be listed "
                 "twice with different timestamps. Messages Naming It "
                 "counts the messages whose body.file is that name; one file can be named by "
                 "several messages. Source File is chat_report.json for a name the JSON lists or a "
                 "message names, and the media file itself for a file found only on disk. "
                 "A name used by a message need not be listed in mediaFiles. A mediaFiles "
                 "entry with no file name is listed with a blank File Name and its timestamp, "
                 "and logged. When two files in the folder have the same name in the evidence, "
                 "a name the JSON uses is not linked to either (logged), and files named nowhere "
                 "get one row each. A file name in "
                 "mediaFiles that is not text is listed as JSON with its timestamp, not matched "
                 "to a file, and logged; one in a message body is logged and reported by "
                 "Messages. When "
                 "chat_report.json is missing or cannot be read, the chat media files on disk "
                 "are still listed, each with its own path as Source File, and In mediaFiles and "
                 "Messages Naming It are left blank, since neither can be known without the "
                 "JSON. In mediaFiles is blank, not No, when mediaFiles is absent, null or not a "
                 "list, or holds an entry that is not a JSON object; No is given only against a "
                 "list whose entries were all read, and Yes whenever the name was read from it. A key "
                 "name repeated anywhere in chat_report.json counts as entries not read, for "
                 "this column and the next, since only the last value of a repeated key is read. When conversations is "
                 "absent or some "
                 "conversation or message entries could not be read, Messages Naming It "
                 "is a lower bound from the messages that were read, shown as at least N, and "
                 "is blank, not 0, for a name none of them uses. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/chat_report/*', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "photo",
    },
    "grindrSavedPhrases": {
        "name": "Grindr Return - Saved Phrases",
        "description": "The prefsPhrases list of chat_report/chat_report.json in a Grindr law "
                       "enforcement return, one row per entry, as stored.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "The provider does not describe prefsPhrases; the name suggests phrases saved "
                 "for reuse in chat, which this artifact does not establish. Position is the "
                 "entry's place in the list (1 = first). The list carries no timestamps. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/chat_report/chat_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "quote",
    },
    "grindrLocations": {
        "name": "Grindr Return - Locations",
        "description": "Location records from location_report/location_report.json of a "
                       "Grindr law enforcement return: coordinates, city, state, country and "
                       "time.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "Timestamp is timestampUTC, read as UTC. City, State and Country are reported "
                 "as stored. The provider does not say how a location is obtained or how "
                 "precise it is; a record places the account's reported location, not a person "
                 "or device, at the coordinates. A lat or lon that is not a number, is not finite, or lies outside -90 to 90 "
                 "for a latitude or -180 to 180 for a longitude, or a "
                 "location that is not a JSON object, is left out of Latitude and Longitude, "
                 "shown in Coordinates Not Read (as stored), for example lat=\"43.5\", and "
                 "logged; that column is blank for every entry read normally. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/location_report/location_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "all",
        "artifact_icon": "map-pin",
    },
    "grindrLogins": {
        "name": "Grindr Return - Login Activity",
        "description": "Login records from login_report/login_report.json of a Grindr law "
                       "enforcement return, with IP address, source port, platform, app "
                       "version, user agent and device id.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "Timestamp is kept as text exactly as stored: the value carries no time zone "
                 "and the key does not name one, whereas the other times in the return that are "
                 "read as UTC end in Z. Confirm the zone with the provider before "
                 "using these times for IP attribution. Result, User Roles and Device ID are "
                 "reported as stored. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/login_report/login_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "login",
    },
    "grindrBlocksFaves": {
        "name": "Grindr Return - Blocks and Favorites",
        "description": "The four profile lists of blocks_and_faves_report.json in a Grindr law "
                       "enforcement return, one row per entry, with the list it came from.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "List (as stored) is the key of the list the entry came from: profilesBlocked, "
                 "blockedByProfiles, profilesFaved or favedByProfiles. The provider does not "
                 "define the lists further, and they carry no timestamps. Display Name is as "
                 "stored, with the same labels as the Sender column of Messages: a JSON null is "
                 "shown as (null), empty text as (empty), and the cell is blank only when the "
                 "entry has no displayName key. The notes list of the same file is in the "
                 "Profile Notes artifact. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/blocks_and_faves_report/blocks_and_faves_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "grindrProfileNotes": {
        "name": "Grindr Return - Profile Notes",
        "description": "The notes list of blocks_and_faves_report.json in a Grindr law "
                       "enforcement return: the counterparty profile id with the note, name and "
                       "phone number stored against it.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "All four fields are reported as stored. The entries carry no timestamps, and "
                 "the return does not say who entered the name or phone number. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/blocks_and_faves_report/blocks_and_faves_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "notes",
    },
    "grindrProfile": {
        "name": "Grindr Return - Profile",
        "description": "law_enforcement_profile_report.json of a Grindr law enforcement return "
                       "(publicProfile, testStatus and insights), one row per field.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "Field is the JSON path below the section, with list positions in brackets "
                 "counted from 1. Values are reported exactly as stored, dates and enum names "
                 "included; a list is shown as JSON, so its items stay apart and it never "
                 "reads like text, and an empty list or "
                 "object is reported as []/{} so it is visible. Kind is the JSON kind of the "
                 "stored value (text, number, true/false, null, list or object), so the text "
                 "false and the value false, or the text [] and an empty list, are told apart; "
                 "a null value has a blank Value and Kind null. A number with a fraction is shown as the "
                 "nearest value a double-precision number can hold, which differs from the "
                 "stored digits only past about 17 significant digits; such a number is logged. A key that is empty or holds a "
                 "dot or a bracket is written in Field as [\"key\"], so it cannot read like a path. lastTestedDateUTC can "
                 "hold a '+' sign and a five-digit year (ISO 8601 expanded year) and is not "
                 "converted. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "user",
    },
    "grindrProfilePhotos": {
        "name": "Grindr Return - Profile Photos",
        "description": "profilePhotos from media_report/media_report.json of a Grindr law "
                       "enforcement return, with the photo shown inline.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "Media is the file named in file, looked up by exact name in the same return. "
                 "Position, Has Face and Timestamp are reported as stored; timestampUTC can be "
                 "null, and its stored form is not documented, so it is kept as text. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/media_report/*', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "photo",
    },
    "grindrAlbums": {
        "name": "Grindr Return - Albums",
        "description": "Album images and videos from albums_report/albums_report.json of a "
                       "Grindr law enforcement return, with the file shown inline.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "An album carries no name or id in this file, so Album is its position in the "
                 "albums list (1 = first) and cannot be matched to the album names printed in "
                 "chat messages. Kind is albumImages or albumVideos. Timestamp is timestampUTC, "
                 "read as UTC. Media is the file named in filename, looked up by exact name in "
                 "the same return's albums_report folder. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/albums_report/*', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "photo",
    },
    "grindrPurchases": {
        "name": "Grindr Return - Purchases",
        "description": "Subscriptions and subscription transactions from "
                       "purchase_report/purchase_report.json of a Grindr law enforcement return.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "Record is the list the row came from. Time is createdTimeUTC for a "
                 "subscription and timeUTC for a transaction, read as UTC. Product, Type and "
                 "Purchase Platform are reported as stored. The layout of the consumable "
                 "lists of the same file is not known, so any entries in them are reported in "
                 "the Other Records artifact. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/purchase_report/purchase_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "credit-card",
    },
    "grindrRightNow": {
        "name": "Grindr Return - Right Now Posts",
        "description": "Right Now posts from right_now_report/right_now_report.json of a "
                       "Grindr law enforcement return, with coordinates, status, times and any "
                       "post media shown inline.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "One row per post; a post with several media items gets one row per item. "
                 "In the KML export a point is timed by Posted; when Posted is blank, the "
                 "shared KML writer times the point by the next time in the row (Expiration, "
                 "then Created, then Updated), so check the row before relying on that time. "
                 "Post is the post's position in the posts list of that file (1 = first), not an "
                 "id from the provider; rows with the same Return Folder and Post belong to one "
                 "post. A lat or lon that is not a number, is not finite, or lies outside -90 to 90 for a "
                 "latitude or -180 to 180 for a longitude, is left out of Latitude and Longitude, "
                 "shown in Coordinates Not Read (as stored) and logged. "
                 "Times are read as UTC from their Z suffix. Status, Share Location, Payment "
                 "Source and the media moderation fields are reported as stored. Media is "
                 "mediaName looked up by exact name in the same return's right_now_report "
                 "folder. "
                 "The layout of posts[].texts, posts[].shareFields and the requests list is not "
                 "known: Texts and Share Fields are the "
                 "stored JSON, and request entries are reported in the Other Records artifact. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/right_now_report/*', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "all",
        "artifact_icon": "map-pin",
    },
    "grindrBraze": {
        "name": "Grindr Return - Braze Data",
        "description": "brazeData from braze_report/braze_report.json of a Grindr law "
                       "enforcement return, one row per field, including its devices, apps and "
                       "coordinates.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "Field is the JSON path below brazeData, with list positions in brackets "
                 "counted from 1; a key that is empty or holds a dot or a bracket is written as "
                 "[\"key\"], so it cannot read like a path. Values are reported exactly as "
                 "stored; a list is shown as JSON. Kind is the JSON kind of the stored value "
                 "(text, number, true/false, null, list or object), so the text false and the "
                 "value false, or the text [] and an empty list, are told apart. Braze is a third-party "
                 "customer engagement service; the return does not say how these values were "
                 "collected. lastCoordinate and previousLastCoordinate are reported as the "
                 "stored list; the order of the values in it is not documented in the return. "
                 "brazeData can be null; a null brazeData is reported as a single row. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
    },
    "grindrAdminComments": {
        "name": "Grindr Return - Admin Comments",
        "description": "adminComments from admin_comments_report/admin_comments_report.json of "
                       "a Grindr law enforcement return.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "Created is kept as text exactly as stored: the value carries no time zone and "
                 "the key does not name one. Audit ID, Admin User ID and Comment are reported as "
                 "stored. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/admin_comments_report/admin_comments_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "message-report",
    },
    "grindrOtherRecords": {
        "name": "Grindr Return - Other Records",
        "description": "Entries of the Grindr return lists that no other artifact parses "
                       "(http_report latestIpAddresses, moderation_report flags, the purchase "
                       "consumable lists, Right Now requests, and any top-level key not "
                       "recognised), one row per entry as stored JSON.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "The layout of these lists is not known, so nothing here is interpreted: "
                 "Record is the entry as stored, serialised as JSON. A number with a fraction "
                 "is shown as the nearest value a double-precision number can hold, which "
                 "differs from the stored digits only past about 17 significant digits; such a "
                 "number is logged, and whole numbers are kept exactly. An empty "
                 "artifact does not mean the account had no such records; the Report Inventory "
                 "artifact shows each list and its count. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/*_report/*_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "file-unknown",
    },
    "grindrReportInventory": {
        "name": "Grindr Return - Report Inventory",
        "description": "The top-level keys of each *_report.json in a Grindr law enforcement "
                       "return, with its kind, entry count and the artifact that parses it.",
        "author": "@OneSixForensics, Claude",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Grindr",
        "notes": "A report that is not a JSON object, or is an object with no keys, gets one "
                 "(top level) row, and so does a report file that could not be read as JSON, "
                 "with Kind saying so, so a file that was supplied but unreadable is not taken "
                 "for one that is absent. A key name that is repeated inside one JSON object, at any depth, gets a "
                 "further row with Kind repeated key and Entries the number of earlier values: "
                 "only the last value of a repeated key is read, by every artifact, so the "
                 "earlier ones are not in any table. Entries is the length of a list, the number of keys of an object, and blank "
                 "for null or a plain value. A count of 0 records that the list was present and "
                 "empty in the return, not that the account had no such activity. Parsed By "
                 "names the artifact that reports the key, or Other Records for a list no other "
                 "artifact parses; a key that its artifact reads only as a list, but that holds "
                 "something else, null included, is shown as not parsed (not a list). Only folders whose name ends in _report and holds a JSON file "
                 "of the same name are read, and only in a folder that also holds "
                 "law_enforcement_profile_report/law_enforcement_profile_report.json holding a "
                 "publicProfile key or braze_report/braze_report.json holding a brazeData key "
                 "(null allowed); that test applies to every Grindr artifact, and a folder "
                 "left out because its marker file cannot be read or lacks the key is logged. "
                 "In every artifact, "
                 "list entries that are not JSON objects are logged and left out, and a file "
                 "name that is not text is shown as JSON and not looked up as media. "
                 "Source File names which file a row was read from, and Return Folder keeps two returns in one run apart.",
        "paths": ('*/*_report/*_report.json', '*/law_enforcement_profile_report/law_enforcement_profile_report.json', '*/braze_report/braze_report.json'),
        "output_types": "standard",
        "artifact_icon": "list",
    },
}

import json
import os
import re
from datetime import datetime, timezone
from decimal import Decimal

from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc

_MARKERS = {'law_enforcement_profile_report': 'publicProfile', 'braze_report': 'brazeData'}
_ISO_Z = re.compile(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z$')
_KNOWN_BODY_KEYS = {'text', 'reply', 'file', 'albumName', 'lat', 'lon'}

# (report, top-level key) -> the artifact that reports it. Anything else that is a list goes
# to Other Records; anything else at all is listed in the inventory as not parsed.
_PARSED_BY = {
    ('chat_report', 'conversations'): 'Messages, Conversations, Sender Names',
    ('chat_report', 'mediaFiles'): 'Chat Media',
    ('chat_report', 'prefsPhrases'): 'Saved Phrases',
    ('location_report', 'locations'): 'Locations',
    ('login_report', 'loginActivity'): 'Login Activity',
    ('blocks_and_faves_report', 'profilesBlocked'): 'Blocks and Favorites',
    ('blocks_and_faves_report', 'blockedByProfiles'): 'Blocks and Favorites',
    ('blocks_and_faves_report', 'profilesFaved'): 'Blocks and Favorites',
    ('blocks_and_faves_report', 'favedByProfiles'): 'Blocks and Favorites',
    ('blocks_and_faves_report', 'notes'): 'Profile Notes',
    ('law_enforcement_profile_report', 'publicProfile'): 'Profile',
    ('law_enforcement_profile_report', 'testStatus'): 'Profile',
    ('law_enforcement_profile_report', 'insights'): 'Profile',
    ('media_report', 'profilePhotos'): 'Profile Photos',
    ('albums_report', 'albums'): 'Albums',
    ('purchase_report', 'subscriptions'): 'Purchases',
    ('purchase_report', 'subscriptionTransactions'): 'Purchases',
    ('right_now_report', 'posts'): 'Right Now Posts',
    ('braze_report', 'brazeData'): 'Braze Data',
    ('admin_comments_report', 'adminComments'): 'Admin Comments',
}
# Keys whose artifact reports any value. Every other key in _PARSED_BY is read only as a list.
_ANY_SHAPE = {('law_enforcement_profile_report', 'publicProfile'),
              ('law_enforcement_profile_report', 'testStatus'),
              ('law_enforcement_profile_report', 'insights'),
              ('braze_report', 'brazeData')}


# ---------------------------------------------------------------------------
# Locating returns and files
# ---------------------------------------------------------------------------

def _parts(path):
    return re.split(r'[\\/]', str(path))


def _split(path):
    '''(return root, report folder, file name) for a file directly inside a *_report folder
    of a return, else None. The root is the full path above the report folder, so two
    returns in one input stay apart.'''
    parts = _parts(path)
    if len(parts) < 3 or not parts[-2].endswith('_report'):
        return None
    return '/'.join(parts[:-2]), parts[-2], parts[-1]


_LABELS = {}


def _norm(path):
    return re.sub(r'^//\?/', '', str(path).replace('\\', '/')).rstrip('/').lower()


def _input_name(context):
    '''The name of the input (a zip or tar without its extension, or a folder), or ''.'''
    seeker = context.get_seeker()
    source = (getattr(getattr(seeker, 'zip_file', None), 'filename', None)
              or getattr(getattr(seeker, 'tar_file', None), 'name', None))
    if source:
        return re.sub(r'(?i)\.(zip|tar|tgz|tar\.gz|gz)$', '', os.path.basename(str(source)))
    directory = getattr(seeker, 'directory', None)
    return os.path.basename(str(directory).rstrip('\\/')) if directory else ''


def _label_parts(root, data_folder):
    '''The folder names a label may use: those below the extraction folder when the root is
    inside it, so a label never shows where the examiner put the report.'''
    parts = root.split('/')
    base = data_folder.split('/') if data_folder else []
    if base and len(parts) > len(base) and [p.lower() for p in parts[:len(base)]] == base:
        return parts[len(base):]
    norm = _norm(root).split('/')
    if base and len(norm) > len(base) and norm[:len(base)] == base:
        return parts[-(len(norm) - len(base)):]
    return parts


def _set_labels(context, roots):
    '''Labels each return root by its folder name, adding parent folders until the label is
    unique among the roots of this run, so two returns in folders of the same name (two
    productions for one account) never share a label or a conversation key. A return that is
    itself the input (a zip, tar or folder holding the *_report folders at its top) sits
    directly in the extraction folder and is labelled with the input's name; that label is
    fixed first and the others are widened around it. Only folders below the extraction
    folder are used; labels still equal after that get (2), (3) and so on, in path order.'''
    _LABELS.clear()
    roots = sorted(roots)
    data_folder = _norm(context.get_data_folder() or '')
    input_name = _input_name(context)
    fixed = {root: input_name for root in roots
             if data_folder and input_name and _norm(root) == data_folder}
    others = [root for root in roots if root not in fixed]
    parts = {root: _label_parts(root, data_folder) for root in others}
    depth = {root: 1 for root in others}
    while True:
        labels = {root: '/'.join(parts[root][-depth[root]:]) for root in others}
        taken = {}
        for root, label in list(fixed.items()) + list(labels.items()):
            taken.setdefault(label, []).append(root)
        clashes = [r for group in taken.values() if len(group) > 1 for r in group
                   if r in depth and depth[r] < len(parts[r])]
        if not clashes:
            break
        for root in clashes:
            depth[root] += 1
    labels.update(fixed)
    used = set(labels.values())
    for label, group in sorted(taken.items()):
        number = 2
        for root in sorted(group, key=lambda r: (r not in fixed, r))[1:]:
            while f'{label} ({number})' in used:
                number += 1
            labels[root] = f'{label} ({number})'
            used.add(labels[root])
    _LABELS.update(labels)


def _folder(root):
    return _LABELS.get(root) or root.rsplit('/', 1)[-1]


_LOGGED = {'run': None, 'keys': set()}


def _log_once(context, key, message):
    '''Logs a message once per run, however many artifacts meet the same problem.'''
    run = context.get_report_folder()
    if _LOGGED['run'] != run:
        _LOGGED['run'] = run
        _LOGGED['keys'] = set()
    if key not in _LOGGED['keys']:
        _LOGGED['keys'].add(key)
        logfunc(message)


def _roots(context):
    '''The return roots: folders holding a law_enforcement_profile_report JSON object with a
    publicProfile key, or a braze_report JSON object with a brazeData key (null allowed).
    Other *_report folders are not read, so a folder of another provider's data laid out the
    same way adds nothing.'''
    roots = set()
    rejected = {}
    markers = {}
    for file_found in context.get_files_found():
        split = _split(file_found)
        if (split and split[1] in _MARKERS
                and _evidence_name(context, file_found) == f'{split[1]}.json'
                and os.path.isfile(str(file_found))):
            markers.setdefault((split[0], split[1]), []).append(str(file_found))
    for (root, folder), paths in markers.items():
        # Of several files of the marker's name in one folder, the one the artifacts read
        # (the first by path, as in _all_reports) is the one that decides.
        path = min(paths)
        data = _load(context, path, quiet=True, unread=_UNREAD)
        if isinstance(data, dict) and _MARKERS[folder] in data:
            roots.add(root)
        elif data is _UNREAD:
            rejected.setdefault(root, []).append((path, 'not read as JSON'))
        else:
            rejected.setdefault(root, []).append((path, f'has no {_MARKERS[folder]} key'))
    for root, problems in rejected.items():
        if root not in roots:
            for path, problem in problems:
                rel = context.get_relative_path(path)
                _log_once(context, ('marker', path),
                          f'{rel}: {problem}; the folder holding it is not read as a Grindr return')
    _set_labels(context, roots)
    return roots


def _report_json(context, report):
    '''Yields (root, path) for each <report>/<report>.json of a return, sorted by root. The
    name is the file's name in the evidence. When a folder holds more than one file of that
    name, the first by path is read and the rest are logged; Report Inventory lists them.'''
    for root, folder, path, first in _all_reports(context):
        if folder != report:
            continue
        if first:
            yield root, path
        else:
            _log_once(context, ('second report', path),
                      f'{context.get_relative_path(path)}: a second {report}.json in the same '
                      f'folder; not read (listed in Report Inventory)')


_UNREAD = object()
_REPEATED_KEYS = {}     # file path -> {key: number of earlier values not read}


def _load(context, path, quiet=False, unread=None):
    '''The decoded JSON of a file, or unread when it cannot be opened or decoded. Pass
    unread=_UNREAD to tell a file that could not be read from one that holds null.'''
    repeated = {}

    def pairs(items):
        found = {}
        for key, value in items:
            if key in found:
                repeated[key] = repeated.get(key, 0) + 1
            found[key] = value
        return found

    rounded = []

    def fraction(text):
        number = float(text)
        try:
            if Decimal(text) != Decimal(repr(number)):
                rounded.append(text)
        except ArithmeticError:
            rounded.append(text)
        return number

    try:
        with open(path, 'r', encoding='utf-8-sig') as fh:
            data = json.load(fh, object_pairs_hook=pairs, parse_float=fraction)
        _REPEATED_KEYS[str(path)] = repeated
        if rounded and not quiet:
            _log_once(context, ('rounded numbers', str(path)),
                      f'{context.get_relative_path(path)}: {len(rounded)} number'
                      f'{" has" if len(rounded) == 1 else "s have"} more digits than a '
                      f'double-precision number holds; shown as the nearest value it can hold')
        if repeated and not quiet:
            _log_once(context, ('repeated keys', str(path)),
                      f'{context.get_relative_path(path)}: {len(repeated)} key name'
                      f'{" is" if len(repeated) == 1 else "s are"} repeated inside one JSON '
                      f'object ({", ".join(json.dumps(k, ensure_ascii=False) for k in sorted(repeated))}); '
                      f'only the last value of a repeated key is read, and Report Inventory '
                      f'lists each one')
        return data
    except (OSError, ValueError, RecursionError) as ex:
        if not quiet:
            logfunc(f'{context.get_relative_path(path)}: not read as JSON ({type(ex).__name__})')
        return unread


def _indexed(rel, value, label):
    '''(position, item) for each JSON object in a list, positions counted from 1 over the whole
    list. Entries that are not objects, or a value that is not a list, are logged and left
    out rather than stopping the artifact.'''
    if value is None:
        return []
    if not isinstance(value, list):
        logfunc(f'{rel}: {label} is not a list ({type(value).__name__}); not read')
        return []
    items = [(pos, item) for pos, item in enumerate(value, 1) if isinstance(item, dict)]
    if len(items) != len(value):
        logfunc(f'{rel}: {len(value) - len(items)} {label} entr'
                f'{"y is" if len(value) - len(items) == 1 else "ies are"} not a JSON object; not read')
    return items


def _records(rel, value, label):
    return [item for _, item in _indexed(rel, value, label)]


def _evidence_name(context, path):
    '''The file's name as it is in the evidence. Extraction can change a name (a character
    Windows does not allow, or a second file of the same name), and the JSON names the
    original, so media is matched on the name the seeker recorded, when it recorded one.'''
    infos = getattr(context.get_seeker(), 'file_infos', None)
    info = infos.get(str(path)) if isinstance(infos, dict) else None
    source = getattr(info, 'source_path', None)
    return _parts(source)[-1] if isinstance(source, str) and source else _parts(path)[-1]


def _media_index(context):
    '''Maps (return root, file name) to the list of files of that name found in the return's
    *_report folders, leaving out each folder's own <folder>.json report. Keyed on the root so two returns never share a file, and on
    the name the file has in the evidence, not the name it was extracted under.'''
    index = {}
    roots = _roots(context)
    for file_found in context.get_files_found():
        split = _split(file_found)
        if not split or split[0] not in roots or not os.path.isfile(str(file_found)):
            continue
        name = _evidence_name(context, file_found)
        if name == f'{split[1]}.json' or split[2] == f'{split[1]}.json':
            continue
        index.setdefault((split[0], name), []).append(file_found)
    return index


def _media(index, root, name, report=None):
    '''Checks in the one file of that name in the return (in the given report folder when
    one is named). Returns '' when there is none or more than one, or when the name is not
    text (the stored value is still shown in the file name column).'''
    if not isinstance(name, str) or not name:
        return ''
    paths = index.get((root, name), [])
    if report:
        paths = [p for p in paths if _split(p)[1] == report]
    if len(paths) != 1:
        return ''
    return check_in_media(paths[0], name) or ''


def _profile_names(context):
    '''Maps return root to (publicProfile.displayName, path of the profile report it came
    from), for returns whose profile report holds a text display name, empty included.'''
    names = {}
    for root, path in _report_json(context, 'law_enforcement_profile_report'):
        data = _load(context, path)
        if isinstance(data, dict) and isinstance(data.get('publicProfile'), dict):
            name = data['publicProfile'].get('displayName')
            if isinstance(name, str):
                names[root] = (name, path)
    return names


# ---------------------------------------------------------------------------
# Values
# ---------------------------------------------------------------------------

def _utc(value, context, rel, field):
    '''An aware UTC datetime for an ISO 8601 value ending in Z, else ''. A value that is
    present but not such a time, or not a real date, is logged once per file and field.'''
    if value is None or value == '':
        return ''
    if isinstance(value, str) and _ISO_Z.match(value):
        try:
            return datetime.fromisoformat(value[:-1]).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    _log_once(context, ('time', rel, field),
              f'{rel}: {field} value {value!r} is not an ISO 8601 UTC time ending in Z, or not '
              f'a valid date; left blank (logged for the first such value in this field only)')
    return ''


def _stored(value):
    '''A value as stored, for a text column: None is blank, booleans and numbers as written
    in JSON, text as is, and a list or an object as JSON, so a list never reads like text
    and its items stay apart.'''
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (int, float, str)):
        return value
    return json.dumps(value, ensure_ascii=False)


def _flatten(value, path, rows):
    '''Appends (path, value as stored, kind) for every plain value below value, keeping empty lists
    and objects as visible [] / {} rows. List positions are counted from 1. A key that is
    empty or holds a dot or a bracket is written as ["key"], so it cannot read like a path.'''
    if isinstance(value, dict):
        if not value:
            rows.append((path, '{}', 'object'))
        for key, sub in value.items():
            if not key or re.search(r'[.\[\]]', key):
                _flatten(sub, f'{path}[{json.dumps(key, ensure_ascii=False)}]', rows)
            else:
                _flatten(sub, f'{path}.{key}' if path else key, rows)
    elif isinstance(value, list) and any(isinstance(v, (dict, list)) for v in value):
        for pos, sub in enumerate(value, 1):
            _flatten(sub, f'{path}[{pos}]', rows)
    else:
        rows.append((path, _stored(value), _kind(value)))


def _kind(value):
    '''The JSON kind of a stored value, for the Kind column beside a value shown as text.'''
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'true/false'
    if isinstance(value, (int, float)):
        return 'number'
    if isinstance(value, str):
        return 'text'
    return 'list' if isinstance(value, list) else 'object'


_PLACEHOLDER = re.compile(r'^"*\((?:null|empty|no sender key)\)"*$')
_NO_SENDER = object()


def _sender_key(value):
    '''A key that keeps sender values apart by stored value and type: a missing sender key,
    null, text, numbers and true/false each differ, and lists and objects go by their JSON.'''
    if value is _NO_SENDER:
        return ('missing', None)
    if value is None or isinstance(value, (str, int, float, bool)):
        return (type(value).__name__, value)
    return (type(value).__name__, json.dumps(value, ensure_ascii=False, sort_keys=True))


def _reads_as_json(text):
    try:
        json.loads(text)
    except (ValueError, RecursionError):
        return False
    return True


def _sender(value):
    '''A sender as stored, with a missing sender key, null and the empty string kept apart. A name that reads like
    one of the placeholders, such as a display name of (null), is shown inside one more pair
    of double quotes, so it never looks like a null or empty sender. A sender that is not
    text (a number, true/false, a list or an object) is shown as JSON, and so is a text
    sender that itself reads as JSON (123, true, [1]): as a JSON string, in double quotes,
    so the number 123 and a display name of 123 get different labels. A text sender holding
    a line break is shown the same way, since Conversations lists senders one per line.'''
    if value is _NO_SENDER:
        return '(no sender key)'
    if value is None:
        return '(null)'
    if value == '':
        return '(empty)'
    if isinstance(value, str):
        if _PLACEHOLDER.match(value):
            return f'"{value}"'
        if _reads_as_json(value) or '\n' in value or '\r' in value:
            return json.dumps(value, ensure_ascii=False)
        return value
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _name(value):
    '''A file name as stored: text as is, None blank, anything else as JSON so a list or
    object never reads like a plain name.'''
    if value is None:
        return ''
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


_COORD_LIMIT = {'lat': 90, 'lon': 180}


def _coord(key, value):
    '''A lat or lon value when it is a finite number inside the range for that coordinate
    (-90 to 90 for lat, -180 to 180 for lon), else blank. A bool is not a number here.'''
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return ''
    # NaN compares false and an infinity is past any limit, so neither needs its own test,
    # and an integer too large for a float is compared as an integer.
    return value if abs(value) <= _COORD_LIMIT[key] else ''


def _read_count(read, stored):
    '''The Messages cell of Conversations: the number of entries when every one was read,
    "<read> of <entries> read" when some were not, and blank when the value is not a list.'''
    if not isinstance(stored, list):
        return ''
    return read if read == len(stored) else f'{read} of {len(stored)} read'


def _field_line(key, value):
    '''name=value for Other Body Fields, with the value as JSON, so a line break inside a
    value cannot read like a second field and null, text and numbers stay apart. A name
    holding =, a quote or a line break is written as JSON too.'''
    name = json.dumps(key, ensure_ascii=False) if re.search(r'[="\r\n]', key) or not key else key
    return f'{name}={json.dumps(value, ensure_ascii=False)}'


def _unread_coords(holder):
    '''lat and lon of a JSON object that are present but not usable coordinates, as stored,
    one per line (lat="43.5"), so a coordinate left out of Latitude or Longitude is still shown.'''
    return '\n'.join(f'{key}={json.dumps(holder[key], ensure_ascii=False)}' for key in ('lat', 'lon')
                     if holder.get(key) is not None and _coord(key, holder[key]) == '')


# ---------------------------------------------------------------------------
# Artifacts
# ---------------------------------------------------------------------------

@artifact_processor
def grindrMessages(context):
    data_list = []
    sources = []
    index = _media_index(context)
    names = _profile_names(context)
    for root, path in _report_json(context, 'chat_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        own = names[root][0] if root in names else None
        if root in names:
            sources.append(names[root][1])
        unknown = set()
        for conv_pos, conv in _indexed(rel, data.get('conversations'), 'conversations'):
            conv_key = f'{_folder(root)} #{conv_pos}'
            for msg in _records(rel, conv.get('messages'), 'messages'):
                raw_body = msg.get('body')
                body = raw_body if isinstance(raw_body, dict) else {}
                sender = msg.get('sender', _NO_SENDER)
                if own is not None and sender is not _NO_SENDER:
                    same = 'Yes' if sender == own else 'No'
                else:
                    same = ''
                text = body.get('text') if body.get('text') is not None else body.get('reply')
                file_name = body.get('file') if isinstance(body.get('file'), str) else ''
                other = []
                if raw_body is not None and not isinstance(raw_body, dict):
                    unknown.add('body (not a JSON object)')
                    other.append(_field_line('body', raw_body))
                for key, value in body.items():
                    if (key not in _KNOWN_BODY_KEYS
                            or (key == 'reply' and body.get('text') is not None)
                            or (key == 'file' and value is not None and not isinstance(value, str))
                            or (key in ('lat', 'lon') and value is not None and _coord(key, value) == '')):
                        unknown.add(key)
                        other.append(_field_line(key, value))
                data_list.append((
                    _utc(msg.get('time'), context, rel, 'messages[].time'), _sender(sender),
                    conv_key, _stored(text),
                    _media(index, root, file_name, 'chat_report'), same, _folder(root),
                    _stored(msg.get('type')), _stored(body.get('albumName')), file_name,
                    _coord('lat', body.get('lat')), _coord('lon', body.get('lon')), '\n'.join(other),
                    _stored(msg.get('reactions')), _stored(msg.get('retracted')), rel))
        if unknown:
            logfunc(f'{rel}: message body fields reported in Other Body Fields: '
                    f'{", ".join(sorted(unknown))}')

    data_headers = (('Time', 'datetime'), 'Sender (display name)', 'Conversation', 'Text',
                    ('Media', 'media'), 'Sender = Profile Display Name', 'Return Folder', 'Type',
                    'Album Name', 'Media File', ('Latitude', 'latitude'),
                    ('Longitude', 'longitude'), 'Other Body Fields', 'Reactions', 'Retracted',
                    'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrConversations(context):
    data_list = []
    sources = []
    for root, path in _report_json(context, 'chat_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        for conv_pos, conv in _indexed(rel, data.get('conversations'), 'conversations'):
            messages = _records(rel, conv.get('messages'), 'messages')
            times = [t for t in (_utc(m.get('time'), context, rel, 'messages[].time')
                                 for m in messages) if t]
            senders = []
            raw_seen = set()
            for msg in messages:
                raw = msg.get('sender', _NO_SENDER)
                if _sender_key(raw) not in raw_seen:
                    raw_seen.add(_sender_key(raw))
                    senders.append(_sender(raw))
            data_list.append((min(times) if times else '', max(times) if times else '',
                              _folder(root), f'{_folder(root)} #{conv_pos}',
                              _stored(conv.get('isMuted')),
                              _read_count(len(messages), conv.get('messages')),
                              '\n'.join(senders),
                              rel))
    data_headers = (('First Message', 'datetime'), ('Last Message', 'datetime'), 'Return Folder',
                    'Conversation', 'Muted', 'Messages', 'Senders', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrSenderNames(context):
    data_list = []
    sources = []
    names = _profile_names(context)
    for root, path in _report_json(context, 'chat_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        if root in names:
            sources.append(names[root][1])
        rel = context.get_relative_path(path)
        stats = {}
        for conv in _records(rel, data.get('conversations'), 'conversations'):
            seen = set()
            for msg in _records(rel, conv.get('messages'), 'messages'):
                name = msg.get('sender', _NO_SENDER)
                key = _sender_key(name)
                entry = stats.setdefault(key, {'convs': 0, 'msgs': 0, 'times': [], 'raw': name})
                entry['msgs'] += 1
                stamp = _utc(msg.get('time'), context, rel, 'messages[].time')
                if stamp:
                    entry['times'].append(stamp)
                if key not in seen:
                    seen.add(key)
                    entry['convs'] += 1
        for key, entry in sorted(stats.items(), key=lambda kv: (-kv[1]['convs'], -kv[1]['msgs'], str(kv[0]))):
            label = _sender(entry['raw'])
            if root in names and entry['raw'] is not _NO_SENDER:
                same = 'Yes' if entry['raw'] == names[root][0] else 'No'
            else:
                same = ''
            times = entry['times']
            data_list.append((min(times) if times else '', max(times) if times else '',
                              _folder(root), label, same, entry['convs'], entry['msgs'], rel))
    data_headers = (('First Message', 'datetime'), ('Last Message', 'datetime'), 'Return Folder',
                    'Sender (display name)', 'Sender = Profile Display Name', 'Conversations',
                    'Messages', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrChatMedia(context):
    data_list = []
    sources = []
    index = _media_index(context)
    reports = dict(_report_json(context, 'chat_report'))
    media_roots = {r for (r, _), paths in index.items()
                   if any(_split(p)[1] == 'chat_report' for p in paths)}
    for root in sorted(set(reports) | media_roots):
        path = reports.get(root)
        data = _load(context, path) if path else None
        rel = context.get_relative_path(path) if isinstance(data, dict) else ''
        if isinstance(data, dict):
            sources.append(path)
        else:
            data = {}
            logfunc(f'{_folder(root)}: no readable chat_report.json; chat media files on disk '
                    f'are listed without mediaFiles or message names')
        listed = []
        nameless = []
        missing = 0
        bad_names = 0
        for entry in _records(rel, data.get('mediaFiles'), 'mediaFiles'):
            name = entry.get('file')
            if isinstance(name, str) and name:
                listed.append((name, entry.get('timestampUTC')))
            elif name not in (None, ''):
                bad_names += 1
                nameless.append((entry.get('timestampUTC'), _name(name)))
            else:
                missing += 1
                nameless.append((entry.get('timestampUTC'), ''))
        named = {}
        for conv in _records(rel, data.get('conversations'), 'conversations'):
            for msg in _records(rel, conv.get('messages'), 'messages'):
                body = msg.get('body')
                name = body.get('file') if isinstance(body, dict) else None
                if isinstance(name, str) and name:
                    named[name] = named.get(name, 0) + 1
                elif name not in (None, ''):
                    bad_names += 1
        if bad_names:
            logfunc(f'{rel}: {bad_names} file name{"" if bad_names == 1 else "s"} in mediaFiles '
                    f'or message bodies {"is" if bad_names == 1 else "are"} not text; not matched '
                    f'to a file (a mediaFiles entry is listed with its value as JSON, and '
                    f'Messages reports a message\'s value in Other Body Fields)')
        on_disk = {name for (r, name), paths in index.items()
                   if r == root and any(_split(p)[1] == 'chat_report' for p in paths)}
        listed_names = {name for name, _ in listed}
        # A repeated key means values the file holds were not read, so nothing is complete.
        whole = bool(rel) and not _REPEATED_KEYS.get(str(path))
        know_listed = whole and isinstance(data.get('mediaFiles'), list) and all(
            isinstance(entry, dict) for entry in data['mediaFiles'])
        convs = data.get('conversations')
        all_read = whole and isinstance(convs, list) and all(
            isinstance(c, dict) and isinstance(c.get('messages'), list)
            and all(isinstance(m, dict) for m in c['messages']) for c in convs)
        if missing:
            logfunc(f'{rel}: {missing} mediaFiles entr{"y has" if missing == 1 else "ies have"} '
                    f'no file name; listed with a blank File Name')
        for stamp, shown in nameless:
            data_list.append((_utc(stamp, context, rel, 'mediaFiles[].timestampUTC'),
                              _folder(root), '', shown, 'Yes', '', '', rel))
        rows = listed + [(name, None) for name in sorted((set(named) | on_disk) - listed_names)]
        shared = set()
        for name, stamp in rows:
            disk_paths = [p for p in index.get((root, name), []) if _split(p)[1] == 'chat_report']
            from_json = name in listed_names or name in named
            if len(disk_paths) > 1:
                shared.add(name)
            if not from_json and len(disk_paths) > 1:
                for disk_path in disk_paths:
                    sources.append(str(disk_path))
                    data_list.append(('', _folder(root), check_in_media(disk_path, name) or '', name,
                                      'No' if know_listed else '', 'Yes', 0 if all_read else '',
                                      context.get_relative_path(disk_path)))
                continue
            if not from_json and disk_paths:
                sources.append(str(disk_paths[0]))
            data_list.append((_utc(stamp, context, rel, 'mediaFiles[].timestampUTC'),
                              _folder(root), _media(index, root, name, 'chat_report'), name,
                              'Yes' if name in listed_names else 'No' if know_listed else '',
                              'Yes' if disk_paths else 'No',
                              named.get(name, 0) if all_read
                              else f'at least {named[name]}' if name in named else '',
                              rel if from_json or not disk_paths
                              else context.get_relative_path(disk_paths[0])))
        if shared:
            logfunc(f'{rel or _folder(root)}: {len(shared)} chat media file name'
                    f'{" is" if len(shared) == 1 else "s are"} held by more than one file in the '
                    f'folder; a name the JSON uses is not linked to either, and files named '
                    f'nowhere are listed one row each')
    data_headers = (('Media File Timestamp', 'datetime'), 'Return Folder', ('Media', 'media'),
                    'File Name', 'In mediaFiles', 'On Disk', 'Messages Naming It', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrSavedPhrases(context):
    data_list = []
    sources = []
    for root, path in _report_json(context, 'chat_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        phrases = data.get('prefsPhrases')
        if phrases is not None and not isinstance(phrases, list):
            logfunc(f'{rel}: prefsPhrases is not a list ({type(phrases).__name__}); not read')
            phrases = []
        for pos, phrase in enumerate(phrases or [], 1):
            data_list.append((_folder(root), pos, _stored(phrase), rel))
    data_headers = ('Return Folder', 'Position', 'Phrase', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrLocations(context):
    data_list = []
    sources = []
    for root, path in _report_json(context, 'location_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        unread = 0
        for rec in _records(rel, data.get('locations'), 'locations'):
            raw_loc = rec.get('location')
            loc = raw_loc if isinstance(raw_loc, dict) else {}
            not_read = _unread_coords(loc)
            if raw_loc is not None and not isinstance(raw_loc, dict):
                not_read = f'location={json.dumps(raw_loc, ensure_ascii=False)}'
            unread += bool(not_read)
            data_list.append((_utc(rec.get('timestampUTC'), context, rel, 'locations[].timestampUTC'),
                              _folder(root), _coord('lat', loc.get('lat')),
                              _coord('lon', loc.get('lon')), _stored(loc.get('city')),
                              _stored(loc.get('state')), _stored(loc.get('country')),
                              not_read, rel))
        if unread:
            logfunc(f'{rel}: {unread} location entr{"y has" if unread == 1 else "ies have"} a '
                    f'lat, lon or location that is not in the expected form; shown in '
                    f'Coordinates Not Read (as stored)')
    data_headers = (('Timestamp', 'datetime'), 'Return Folder', ('Latitude', 'latitude'),
                    ('Longitude', 'longitude'), 'City', 'State', 'Country',
                    'Coordinates Not Read (as stored)', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrLogins(context):
    data_list = []
    sources = []
    for root, path in _report_json(context, 'login_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        for rec in _records(rel, data.get('loginActivity'), 'loginActivity'):
            data_list.append((_stored(rec.get('timestamp')), _folder(root), _stored(rec.get('result')),
                              _stored(rec.get('ipAddress')), _stored(rec.get('clientSourcePort')),
                              _stored(rec.get('platform')), _stored(rec.get('platformVersion')),
                              _stored(rec.get('appVersion')), _stored(rec.get('userAgent')),
                              _stored(rec.get('deviceId')), _stored(rec.get('locale')),
                              _stored(rec.get('userRoles')), rel))
    data_headers = ('Timestamp (as stored, no zone)', 'Return Folder', 'Result', 'IP Address',
                    'Client Source Port', 'Platform', 'Platform Version', 'App Version',
                    'User Agent', 'Device ID', 'Locale', 'User Roles', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrBlocksFaves(context):
    data_list = []
    sources = []
    for root, path in _report_json(context, 'blocks_and_faves_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        for key in ('profilesBlocked', 'blockedByProfiles', 'profilesFaved', 'favedByProfiles'):
            for rec in _records(rel, data.get(key), key):
                data_list.append((_folder(root), key, _stored(rec.get('profileId')),
                                  _sender(rec['displayName']) if 'displayName' in rec else '', rel))
    data_headers = ('Return Folder', 'List (as stored)', 'Profile ID', 'Display Name', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrProfileNotes(context):
    data_list = []
    sources = []
    for root, path in _report_json(context, 'blocks_and_faves_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        for rec in _records(rel, data.get('notes'), 'notes'):
            data_list.append((_folder(root), _stored(rec.get('counterpartyId')),
                              _stored(rec.get('name')), _stored(rec.get('phoneNumber')),
                              _stored(rec.get('notes')), rel))
    data_headers = ('Return Folder', 'Counterparty Profile ID', 'Name', 'Phone Number', 'Note',
                    'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrProfile(context):
    data_list = []
    sources = []
    for root, path in _report_json(context, 'law_enforcement_profile_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        for section in ('publicProfile', 'testStatus', 'insights'):
            if section not in data:
                continue
            rows = []
            _flatten(data[section], '', rows)
            for field, value, kind in rows:
                data_list.append((_folder(root), section, field or '(value)', value, kind, rel))
    data_headers = ('Return Folder', 'Section', 'Field', 'Value', 'Kind', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrProfilePhotos(context):
    data_list = []
    sources = []
    index = _media_index(context)
    for root, path in _report_json(context, 'media_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        for rec in _records(rel, data.get('profilePhotos'), 'profilePhotos'):
            name = rec.get('file')
            data_list.append((_folder(root), _stored(rec.get('position')),
                              _media(index, root, name, 'media_report'), _name(name),
                              _stored(rec.get('hasFace')), _stored(rec.get('timestampUTC')), rel))
    data_headers = ('Return Folder', 'Position', ('Media', 'media'), 'File Name',
                    'Has Face (as stored)', 'Timestamp (as stored)', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrAlbums(context):
    data_list = []
    sources = []
    index = _media_index(context)
    for root, path in _report_json(context, 'albums_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        for album_pos, album in _indexed(rel, data.get('albums'), 'albums'):
            for kind in ('albumImages', 'albumVideos'):
                for rec in _records(rel, album.get(kind), kind):
                    name = rec.get('filename')
                    data_list.append((_utc(rec.get('timestampUTC'), context, rel,
                                           f'albums[].{kind}[].timestampUTC'),
                                      _folder(root), album_pos, kind,
                                      _media(index, root, name, 'albums_report'), _name(name), rel))
    data_headers = (('Timestamp', 'datetime'), 'Return Folder', 'Album', 'Kind', ('Media', 'media'),
                    'File Name', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrPurchases(context):
    data_list = []
    sources = []
    for root, path in _report_json(context, 'purchase_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        for rec in _records(rel, data.get('subscriptions'), 'subscriptions'):
            data_list.append((_utc(rec.get('createdTimeUTC'), context, rel,
                                   'subscriptions[].createdTimeUTC'),
                              _utc(rec.get('expiresTimeUTC'), context, rel,
                                   'subscriptions[].expiresTimeUTC'),
                              _folder(root), 'subscriptions', _stored(rec.get('product')), '',
                              _stored(rec.get('autoRenewEnabled')), '', rel))
        for rec in _records(rel, data.get('subscriptionTransactions'), 'subscriptionTransactions'):
            data_list.append((_utc(rec.get('timeUTC'), context, rel,
                                   'subscriptionTransactions[].timeUTC'),
                              '', _folder(root), 'subscriptionTransactions',
                              _stored(rec.get('product')), _stored(rec.get('type')), '',
                              _stored(rec.get('purchasePlatform')), rel))
    data_headers = (('Time', 'datetime'), ('Expires', 'datetime'), 'Return Folder', 'Record',
                    'Product', 'Type', 'Auto Renew Enabled', 'Purchase Platform', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrRightNow(context):
    data_list = []
    sources = []
    index = _media_index(context)
    for root, path in _report_json(context, 'right_now_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        unread = 0
        for post_pos, post in _indexed(rel, data.get('posts'), 'posts'):
            not_read = _unread_coords(post)
            unread += bool(not_read)
            base = tuple(_utc(post.get(key), context, rel, f'posts[].{key}')
                         for key in ('posted', 'expiration', 'createdAt', 'updatedAt')) + (
                    _folder(root), post_pos,
                    _stored(post.get('postStatus')), _stored(post.get('hosting')),
                    _stored(post.get('shareLocation')), _stored(post.get('locationRadius')),
                    _coord('lat', post.get('lat')), _coord('lon', post.get('lon')), _stored(post.get('isDiscreet')),
                    _stored(post.get('paymentSource')),
                    json.dumps(post.get('texts'), ensure_ascii=False) if post.get('texts') is not None else '',
                    json.dumps(post.get('shareFields'), ensure_ascii=False) if post.get('shareFields') is not None else '')
            media = _records(rel, post.get('media'), 'posts[].media') or [{}]
            for item in media:
                name = item.get('mediaName')
                data_list.append(base + (_media(index, root, name, 'right_now_report'), _name(name),
                                         _stored(item.get('moderationStatus')),
                                         _stored(item.get('automatedModeration')),
                                         _stored(item.get('isNsfw')), _stored(item.get('source')),
                                         not_read, rel))
        if unread:
            logfunc(f'{rel}: {unread} post{" has" if unread == 1 else "s have"} a lat or lon '
                    f'that is not a usable coordinate; shown in Coordinates Not Read (as stored)')
    data_headers = (('Posted', 'datetime'), ('Expiration', 'datetime'), ('Created', 'datetime'),
                    ('Updated', 'datetime'), 'Return Folder', 'Post', 'Post Status', 'Hosting',
                    'Share Location', 'Location Radius', ('Latitude', 'latitude'),
                    ('Longitude', 'longitude'), 'Is Discreet', 'Payment Source',
                    'Texts (as stored)', 'Share Fields (as stored)', ('Media', 'media'),
                    'Media Name', 'Media Moderation Status', 'Automated Moderation',
                    'Media isNsfw (as stored)', 'Media Source',
                    'Coordinates Not Read (as stored)', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrBraze(context):
    data_list = []
    sources = []
    for root, path in _report_json(context, 'braze_report'):
        data = _load(context, path)
        if not isinstance(data, dict) or 'brazeData' not in data:
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        if data['brazeData'] is None:
            data_list.append((_folder(root), 'brazeData', 'null', 'null', rel))
            continue
        rows = []
        _flatten(data['brazeData'], '', rows)
        for field, value, kind in rows:
            data_list.append((_folder(root), field, value, kind, rel))
    data_headers = ('Return Folder', 'Field', 'Value', 'Kind', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrAdminComments(context):
    data_list = []
    sources = []
    for root, path in _report_json(context, 'admin_comments_report'):
        data = _load(context, path)
        if not isinstance(data, dict):
            continue
        sources.append(path)
        rel = context.get_relative_path(path)
        for rec in _records(rel, data.get('adminComments'), 'adminComments'):
            data_list.append((_stored(rec.get('createdAt')), _folder(root), _stored(rec.get('auditId')),
                              _stored(rec.get('adminUserId')), _stored(rec.get('comment')), rel))
    data_headers = ('Created (as stored, no zone)', 'Return Folder', 'Audit ID', 'Admin User ID',
                    'Comment', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


def _all_reports(context):
    '''Yields (root, report folder, path, first) for every <x>_report/<x>_report.json, sorted.
    The name is the file's name in the evidence; first is False for a second file of that
    name in one folder.'''
    found = set()
    roots = _roots(context)
    for file_found in context.get_files_found():
        split = _split(file_found)
        if (split and split[0] in roots and os.path.isfile(str(file_found))
                and _evidence_name(context, file_found) == f'{split[1]}.json'):
            found.add((split[0], split[1], str(file_found)))
    seen = set()
    for root, folder, path in sorted(found):
        yield root, folder, path, (root, folder) not in seen
        seen.add((root, folder))


@artifact_processor
def grindrOtherRecords(context):
    data_list = []
    sources = []
    for root, report, path, first in _all_reports(context):
        data = _load(context, path) if first else None
        if not isinstance(data, dict):
            continue
        rel = context.get_relative_path(path)
        read = False
        for key, value in data.items():
            if (report, key) in _PARSED_BY or not isinstance(value, list):
                continue
            read = True
            for pos, entry in enumerate(value, 1):
                data_list.append((_folder(root), report, key, pos,
                                  json.dumps(entry, ensure_ascii=False), rel))
        if read:
            sources.append(path)
    data_headers = ('Return Folder', 'Report', 'Key', 'Position', 'Record (as stored)', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def grindrReportInventory(context):
    data_list = []
    sources = []
    for root, report, path, first in _all_reports(context):
        data = _load(context, path, unread=_UNREAD)
        sources.append(path)
        rel = context.get_relative_path(path)
        if data is _UNREAD:
            data_list.append((_folder(root), report, '(top level)', 'not read as JSON', '',
                              'not parsed (file could not be read)', rel))
            continue
        if not isinstance(data, dict) or not data or not first:
            if isinstance(data, (list, dict)):
                kind, count = ('list' if isinstance(data, list) else 'object'), len(data)
            else:
                kind, count = 'null' if data is None else type(data).__name__, ''
            data_list.append((_folder(root), report, '(top level)', kind, count,
                              'not parsed' if first else 'not parsed (second file of this name)', rel))
            continue
        for key, value in data.items():
            if isinstance(value, list):
                kind, count = 'list', len(value)
            elif isinstance(value, dict):
                kind, count = 'object', len(value)
            else:
                kind, count = 'null' if value is None else type(value).__name__, ''
            if (report, key) in _PARSED_BY:
                parsed = _PARSED_BY[(report, key)]
                if (report, key) not in _ANY_SHAPE and not isinstance(value, list):
                    parsed = 'not parsed (not a list)'
            elif isinstance(value, list):
                parsed = 'Other Records'
            else:
                parsed = 'not parsed'
            data_list.append((_folder(root), report, key, kind, count, parsed, rel))
        for key, extra in sorted(_REPEATED_KEYS.get(str(path), {}).items()):
            data_list.append((_folder(root), report, key, 'repeated key', extra,
                              'not parsed (earlier value of a repeated key)', rel))
    data_headers = ('Return Folder', 'Report', 'Key', 'Kind', 'Entries', 'Parsed By', 'Source File')
    return data_headers, data_list, '\n'.join(sources)
