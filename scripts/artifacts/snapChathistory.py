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
                 "milliseconds that agrees with Created to the second. Media shows the files of a chat_media "
                 "folder whose name, after the first underscore and without the extension, equals an id in "
                 "Media IDs, the link two parsers of this export use "
                 "(https://github.com/uwuclxdy/exportsnap/blob/3506ac0950d4f936bb162ca1b00817e2689398d4/src/export/chat_media.rs#L9-L34, "
                 "https://github.com/RobyRew/chat-converter/blob/f972e15c43f8e3ae6fe6cda5ad1cdf204d1ec0d8/docs/formats/snapchat-export.md?plain=1#L13-L40). "
                 "A file in the same export folder as the chat_history.json is used first. Files in other "
                 "chat_media folders are used only when that export folder has no file with the id. Media is "
                 "blank when no file with the id is present; Media IDs still holds the id. The newer layout "
                 "was read on constructed records and files, not on a real export.",
        "paths": ('*/chat_history.json', '*/chat_media/*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation",
                "textColumn": "Text",
                "mediaColumn": "Media",
                "directionColumn": "Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Timestamp",
                "senderColumn": "Other Party",
                "sentMessageStaticLabel": "Local User"
            }
        },
    },
    "snapChatMedia": {
        "name": "Snapchat - Chat Media",
        "description": "Files in the chat_media folders of a Snapchat data archive, with the time, direction and "
                       "conversation of each chat message that names the file.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Snapchat",
        "notes": "One row per file in a chat_media folder, or one per message when several messages name the "
                 "file. Date (from file name) is the text before the first underscore of the file name, which "
                 "is a date in the names both parsers describe. What the date marks is not established here. "
                 "Message Timestamp (its Created value), Direction and Conversation come from the message in "
                 "chat_history.json whose Media IDs hold the file's id, and are blank when no message there "
                 "names the file. The link is described by two parsers of this export "
                 "(https://github.com/uwuclxdy/exportsnap/blob/3506ac0950d4f936bb162ca1b00817e2689398d4/src/export/chat_media.rs#L9-L34, "
                 "https://github.com/RobyRew/chat-converter/blob/f972e15c43f8e3ae6fe6cda5ad1cdf204d1ec0d8/docs/formats/snapchat-export.md?plain=1#L13-L40), "
                 "and both report files that no message names. A message in the same export folder is used "
                 "first. Messages in other export folders are used only when that one has no message naming "
                 "the file. The artifact was run on constructed files, not on a real export.",
        "paths": ('*/chat_history.json', '*/chat_media/*'),
        "output_types": "standard",
        "artifact_icon": "image",
    }
}

import json
import os
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, check_in_media, convert_unix_ts_to_utc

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


def _export_folder(path):
    """The folder of the export a file belongs to: the one that holds json/ or chat_media/."""
    folder = os.path.dirname(path)
    return os.path.dirname(folder) if os.path.basename(folder) in ('json', 'chat_media') else folder


def _media_id(path):
    """The id in a chat_media file name: 2024-01-02_b~Ab3.jpeg gives b~Ab3."""
    return os.path.splitext(os.path.basename(path))[0].partition('_')[2]


def _split(context):
    """The chat_history.json files and the chat_media files among the files found."""
    histories, media = [], []
    for path in dict.fromkeys(str(found) for found in context.get_files_found()):
        if os.path.basename(path).startswith('chat_history.json'):
            histories.append(path)
        elif os.path.basename(os.path.dirname(path)) == 'chat_media' and os.path.isfile(path):
            media.append(path)
    return histories, media


def _messages(histories):
    """(chat_history.json, top-level key, message, direction) for every message."""
    for path in histories:
        with open(path, encoding='utf-8') as fp:
            data = json.load(fp)
        for key, messages in data.items():
            for mess in messages:
                if 'IsSender' in mess:
                    direction = {True: 'Sent', False: 'Received'}.get(mess['IsSender'], '')
                else:
                    direction = 'Received' if mess.get('From') else 'Sent' if mess.get('To') else ''
                yield path, key, mess, direction


def _ids(mess):
    return list(dict.fromkeys(part.strip() for part in (mess.get('Media IDs') or '').split('|') if part.strip()))


def _nearest(entries, folder):
    """The entries of this export folder, or all of them when it has none. Entries are (folder, value)."""
    return [value for where, value in entries if where == folder] or [value for _, value in entries]


@artifact_processor
def snapChathistory(context):
    data_list = []
    histories, media_files = _split(context)
    by_id = {}
    for path in media_files:
        by_id.setdefault(_media_id(path), []).append((_export_folder(path), path))

    for history, key, mess, direction in _messages(histories):
        sender = mess.get('From') or ''
        if 'IsSender' in mess:
            # newer layout: the key is the conversation, and From is filled on sent messages too
            conversation, message_type = key, ''
            other_party = {'Sent': key, 'Received': sender}.get(direction, '')
            directionality = f'From: {sender}' if sender else ''
        else:
            recipient = mess.get('To') or ''
            other_party = sender or recipient
            conversation, message_type = other_party, key
            directionality = (f'From: {sender}' if sender else f'To: {recipient}' if recipient else '')
        refs = [check_in_media(path, os.path.basename(path)) for media_id in _ids(mess)
                for path in _nearest(by_id.get(media_id, []), _export_folder(history))]
        refs = [ref for ref in refs if ref]
        data_list.append((
            _snap_ts(mess.get('Created', '')),
            direction,
            other_party,
            mess.get('Text') or mess.get('Content') or '',
            refs[0] if len(refs) == 1 else refs or '',
            conversation,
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
        'Other Party',
        'Text',
        ('Media', 'media'),
        'Conversation',
        'Directionality',
        'Media Type',
        'Message Type',
        'Conversation Title',
        'Saved (IsSaved)',
        'Media IDs',
        ('Created(microseconds) (as stored)', 'number'),
    )
    return data_headers, data_list, '\n'.join(histories)


@artifact_processor
def snapChatMedia(context):
    data_list = []
    histories, media_files = _split(context)
    named = {}
    for history, key, mess, direction in _messages(histories):
        conversation = key if 'IsSender' in mess else mess.get('From') or mess.get('To') or ''
        for media_id in _ids(mess):
            named.setdefault(media_id, []).append(
                (_export_folder(history), (_snap_ts(mess.get('Created', '')), direction, conversation)))

    for path in sorted(media_files):
        name = os.path.basename(path)
        ref = check_in_media(path, name) or ''
        for timestamp, direction, conversation in _nearest(
                named.get(_media_id(path), []), _export_folder(path)) or [('', '', '')]:
            data_list.append((name.partition('_')[0], timestamp, direction, conversation, ref, name))

    data_headers = (
        'Date (from file name)',
        ('Message Timestamp', 'datetime'),
        'Direction',
        'Conversation',
        ('Media', 'media'),
        'File Name',
    )
    folders = list(dict.fromkeys(os.path.dirname(path) for path in sorted(media_files)))
    return data_headers, data_list, '\n'.join(folders + histories)
