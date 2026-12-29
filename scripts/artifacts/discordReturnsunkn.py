__artifacts_v2__ = {
    "discordReturnsunkn": {
        "name": "Discord - Unknown Messages",
        "description": "Messages from the messages/unknown folder of a Discord law enforcement return "
                       "(messages/unknown/*.csv).",
        "author": "@AlexisBrignoni, @Snoop168, Claude",
        "creation_date": "2021-12-04",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Discord",
        "notes": "Columns are found by the names in the header row. The first row is read as the "
                 "header. When it does not name all seven columns used (ID, Channel ID, Author "
                 "ID, Timestamp, Username, Contents, Attachments), the file is read by position "
                 "in that order. No source was found for that order, so ID and Channel ID may be "
                 "swapped in such a file. Media is matched by the attachment ID in the "
                 "Attachments address, looked for in the first and the third part of the "
                 "attachment's file name, split at underscores. An empty Media cell beside an "
                 "Attachments value means no file was attached to the row: none was found, or "
                 "more than one file of the same name fit. Files of different names that hold "
                 "the same attachment ID are taken as one attachment, and one of them is shown. "
                 "A row with several attachments can show fewer files than addresses. When the "
                 "input has only one message file for this artifact, a matching file outside "
                 "that return's folder can be used. Account ID is the id value in the return's "
                 "user_metadata/user.json. It is the same on every row of a return, and tells "
                 "the returns apart when one message is in two of them. Direction compares "
                 "Author ID to it: Sent when they are the same, Received for any other author. "
                 "Both are empty when that file is missing, cannot be read or has no id, and "
                 "Direction is also empty when the row has no Author ID. The conversation view "
                 "does not use Direction, and LAVA draws every message in it on the received "
                 "side. A Timestamp with no time zone is read as UTC, and an all-digit one as a "
                 "Unix time with its unit taken from its size. The attachment names come from "
                 "user reports. A user ran the attachment matching added in December 2026 on a "
                 "real return and reported that attachments linked in the direct and server "
                 "messages. That report does not cover the unknown folder. No user report gives "
                 "the columns of the unknown files, or shows that their attachments link. That "
                 "return had no user_metadata folder, so Account ID and Direction are empty for "
                 "it. Sent and Received have been produced only on made-up files. The user.json "
                 "location and its id value come from code another user wrote for a real return. "
                 "No return is available as test data. This artifact was also run on made-up "
                 "files.",
        "paths": ('*/attachments/*.*', '*/messages/unknown/*.csv', '*/user_metadata/user.json'),
        "output_types": "standard",
        "artifact_icon": "help-circle",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Channel ID",
                "conversationLabelColumn": "Channel ID",
                "textColumn": "Contents",
                "timeColumn": "Timestamp",
                "senderColumn": "Username",
                "mediaColumn": "Media",
            }
        },
    }
}

from scripts.discord_returns import read_messages
from scripts.ilapfuncs import artifact_processor

# The order used for a file whose header row does not name every column.
UNNAMED = ('ID', 'Channel ID', 'Author ID', 'Timestamp', 'Username', 'Contents', 'Attachments')


@artifact_processor
def discordReturnsunkn(context):
    data_list, sources = read_messages(context, UNNAMED)
    data_headers = (('Timestamp', 'datetime'), 'Username', 'Channel ID', 'Contents', ('Media', 'media'),
                    'Attachments', 'Direction', 'Account ID', 'ID', 'Author ID')
    return data_headers, data_list, '\n'.join(sources)
