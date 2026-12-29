__artifacts_v2__ = {
    "discordReturnsdms": {
        "name": "Discord - Direct Messages",
        "description": "Direct messages from a Discord law enforcement return "
                       "(messages/dms/*.csv).",
        "author": "@AlexisBrignoni, @Snoop168, Claude",
        "creation_date": "2021-12-04",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Discord",
        "notes": "Columns are found by the names in the header row. The first row is read as the "
                 "header. When it does not name all seven columns used (Channel ID, ID, Author "
                 "ID, Timestamp, Username, Contents, Attachments), the file is read by position "
                 "in that order. That order was not checked for such a file. Media is matched by "
                 "the attachment ID in the Attachments address, looked for in the first and the "
                 "third part of the attachment's file name, split at underscores. An empty Media "
                 "cell beside an Attachments value means no file was attached to the row: none "
                 "was found, or more than one file of the same name fit. Files of different "
                 "names that hold the same attachment ID are taken as one attachment, and one of "
                 "them is shown. A row with several attachments can show fewer files than "
                 "addresses. When the input has only one message file for this artifact, a "
                 "matching file outside that return's folder can be used. Account ID is the id "
                 "value in the return's user_metadata/user.json. It is the same on every row of "
                 "a return, and tells the returns apart when one message is in two of them. "
                 "Direction compares Author ID to it: Sent when they are the same, Received for "
                 "any other author. Both are empty when that file is missing, cannot be read or "
                 "has no id, and Direction is also empty when the row has no Author ID. The "
                 "conversation view does not use Direction, and LAVA draws every message in it "
                 "on the received side. A Timestamp with no time zone is read as UTC, and an "
                 "all-digit one as a Unix time with its unit taken from its size. The columns "
                 "and the attachment names come from user reports. A user ran the attachment "
                 "matching added in December 2026 on a real return and reported that attachments "
                 "linked in the direct messages. That return had no user_metadata folder, so "
                 "Account ID and Direction are empty for it. Sent and Received have been "
                 "produced only on made-up files. The user.json location and its id value come "
                 "from code another user wrote for a real return. No return is available as test "
                 "data. This artifact was also run on made-up files.",
        "paths": ('*/attachments/*.*', '*/messages/dms/*.csv', '*/user_metadata/user.json'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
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


@artifact_processor
def discordReturnsdms(context):
    data_list, sources = read_messages(context)
    data_headers = (('Timestamp', 'datetime'), 'Username', 'Channel ID', 'Contents', ('Media', 'media'),
                    'Attachments', 'Direction', 'Account ID', 'ID', 'Author ID')
    return data_headers, data_list, '\n'.join(sources)
