__artifacts_v2__ = {
    "snapChathistory": {
        "name": "Snapchat - Chat History",
        "description": "Chat history from a Snapchat data archive (chat_history.json).",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2022-04-05",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Snapchat",
        "notes": "Two layouts are read, told apart row by row. In the older one Message Type is the top-level "
                 "key the message is listed under, Conversation repeats Other Party, and Direction is "
                 "derived: Received when it has a From value, Sent when it has only a To value, blank when it "
                 "has neither. In the newer one, reported in abrignoni/RLEAPP issue 535, the message carries "
                 "IsSender, and Direction is Sent where that is true and Received where it is false (blank "
                 "for any other value), because From can hold a name on sent messages too. There Conversation "
                 "is the top-level key the message is listed under, which two parsers of this export read as "
                 "the other person's username in a one-to-one chat, and one of them as a uuid in a group "
                 "(https://github.com/uwuclxdy/exportsnap/blob/3506ac0950d4f936bb162ca1b00817e2689398d4/src/export/schema.rs#L255-L260, "
                 "https://github.com/RobyRew/chat-converter/blob/f972e15c43f8e3ae6fe6cda5ad1cdf204d1ec0d8/docs/formats/snapchat-export.md?plain=1#L20-L31). "
                 "The authors of this module found no description of the file published by Snapchat. Other "
                 "Party is the From value of a received message; on a sent one it is the To value in the "
                 "older layout and the Conversation in the newer one, which in a group is the group's key and "
                 "not a person. In the newer layout Directionality shows the From value on sent messages too, "
                 "and Message Type is blank. Text is the Text value, or Content where there is no Text. "
                 "Created(microseconds) is shown as stored: in the record in issue 535 it is a count of "
                 "milliseconds that agrees with Created to the second. The newer layout was read on "
                 "constructed records, not on a real export.",
        "paths": ('*/chat_history.json',),
        "output_types": "standard",
        "artifact_icon": "message",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation",
                "textColumn": "Text",
                "directionColumn": "Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Timestamp",
                "senderColumn": "Other Party",
                "sentMessageStaticLabel": "Local User"
            }
        },
    }
}

import json
import os
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc

_MONTHS = {'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
           'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}


def _snap_ts(value):
    # Snapchat archive timestamps vary: ISO ('2021-08-19 12:00:00 UTC'), epoch, or
    # the return-style 'Wed Aug 19 12:00:00 UTC 2021'. Best-effort to aware UTC, else raw.
    value = (value or '').strip()
    if not value:
        return value
    cleaned = value.replace(' UTC', '').strip()
    if cleaned.isdigit():
        return convert_unix_ts_to_utc(int(cleaned))
    try:
        dt = datetime.fromisoformat(cleaned.replace('Z', '+00:00'))
        return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    except ValueError:
        pass
    try:
        parts = value.split(' ')
        return datetime(int(parts[-1]), _MONTHS[parts[1]], int(parts[2]),
                        *(int(x) for x in parts[3].split(':')), tzinfo=timezone.utc)
    except (IndexError, KeyError, ValueError):
        return value


@artifact_processor
def snapChathistory(context):
    data_list = []
    source_paths = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found).startswith('chat_history.json'):
            continue
        source_paths.append(file_found)
        with open(file_found, encoding='utf-8') as fp:
            data = json.load(fp)

        for key, messages in data.items():
            for mess in messages:
                sender = mess.get('From') or ''
                if 'IsSender' in mess:
                    # newer layout: the key is the conversation, and From is filled on sent messages too
                    direction = {True: 'Sent', False: 'Received'}.get(mess['IsSender'], '')
                    conversation, message_type = key, ''
                    other_party = {'Sent': key, 'Received': sender}.get(direction, '')
                    directionality = f'From: {sender}' if sender else ''
                else:
                    recipient = mess.get('To') or ''
                    direction = 'Received' if sender else 'Sent' if recipient else ''
                    other_party = sender or recipient
                    conversation, message_type = other_party, key
                    directionality = (f'From: {sender}' if sender else f'To: {recipient}' if recipient else '')
                data_list.append((
                    _snap_ts(mess.get('Created', '')),
                    direction,
                    conversation,
                    other_party,
                    mess.get('Text') or mess.get('Content') or '',
                    directionality,
                    mess.get('Media Type', ''),
                    message_type,
                    mess.get('Conversation Title') or '',
                    {True: 'Yes', False: 'No'}.get(mess.get('IsSaved'), ''),
                    mess.get('Media IDs') or '',
                    mess.get('Created(microseconds)', ''),
                ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'Direction',
        'Conversation',
        'Other Party',
        'Text',
        'Directionality',
        'Media Type',
        'Message Type',
        'Conversation Title',
        'Saved (IsSaved)',
        'Media IDs',
        ('Created(microseconds) (as stored)', 'number'),
    )
    return data_headers, data_list, '\n'.join(source_paths)
