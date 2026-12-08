__artifacts_v2__ = {
    "get_fb_messages": {
        "name": "Facebook Messenger - Messages",
        "description": "Messages from a Facebook Messenger JSON export. Outgoing is set by "
                       "treating the first listed participant as the account owner, which the "
                       "export is not shown to state.",
        "author": "@C_Peter",
        "creation_date": "2026-06-01",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "Outgoing, Sender and Receiver depend on treating the first listed participant as "
                 "the account owner; the export is not shown to state which participant that is, so "
                 "confirm direction against the participants list. Attachment File shows the first "
                 "media item of a message that resolves to a file under the lookup described below. "
                 "Attachment URIs (as stored) lists the uri value of every media item that has a "
                 "non-empty text uri, one per line, in stored order, including a uri that contains "
                 "the text Failed to download media. A uri is "
                 "looked up from the folder of the message's JSON file upward, nearest first, "
                 "stopping below a folder that holds another Messenger JSON file. If no folder "
                 "there holds it, a file elsewhere is used only when it is the one found file "
                 "ending in that uri, and neither the folder the uri starts from nor any folder "
                 "under it holds a Messenger JSON file.",
        "paths": ('*/*.json','*/media/*',),
        "output_types": "standard",
        'artifact_icon': 'message',
        'data_views': {
            'conversation': {
                'conversationDiscriminatorColumn': 'Thread',
                'conversationLabelColumn': 'Thread',
                'textColumn': 'Message',
                'directionColumn': 'Outgoing',
                'directionSentValue': 1,
                'timeColumn': 'Timestamp',
                'senderColumn': 'Sender',
                'mediaColumn': 'Attachment File'
            }
        }
    }
}

import os
import datetime
import json
import posixpath
from scripts.ilapfuncs import artifact_processor, \
    check_in_media, logfunc


def _normal(path):
    return str(path).replace('\\', '/')


def _load_thread(path):
    """The Messenger thread a JSON file holds, or None when it is not one.

    The paths pattern matches every JSON in a return package, so only files with the
    Messenger export shape count.
    """
    with open(path, "r", encoding='utf-8') as fp:
        try:
            deserialized = json.load(fp)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return None
    if not isinstance(deserialized, dict):
        return None
    participants = deserialized.get('participants')
    messages = deserialized.get('messages')
    if not isinstance(participants, list) or not participants \
            or not isinstance(messages, list):
        return None
    return deserialized


def _media_path(by_name, thread_folders, uri, json_file):
    """The found file uri names for this JSON file, or None.

    Two exports in one input can hold the same uri. The file under the nearest folder
    above the JSON file wins, and the walk stops below a folder that holds another
    Messenger JSON file, since that folder belongs to another export. Failing that, a
    file elsewhere is used only when it is the one file whose path ends in the uri and
    no folder at or under the one the uri starts from holds a Messenger JSON file.
    """
    uri = posixpath.normpath(_normal(uri).lstrip('/'))
    folder = posixpath.dirname(_normal(json_file))
    # Leading ../ steps climb like the walk does, so they stop at the same boundary.
    parts = uri.split('/')
    while parts and parts[0] == '..':
        parts.pop(0)
        parent = posixpath.dirname(folder)
        if parent == folder or parent in thread_folders:
            folder = ''
            break
        folder = parent
    uri = '/'.join(part for part in parts if part != '.')
    first = True
    while folder and uri:
        if not first and folder in thread_folders:
            break
        first = False
        wanted = posixpath.join(folder, uri)
        match = by_name.get(posixpath.basename(wanted), {}).get(wanted)
        if match:
            return match
        parent = posixpath.dirname(folder)
        if parent == folder:
            break
        folder = parent
    # A uri that climbs out of its folder is matched by its end, the part after its
    # leading ../ steps.
    relative = uri
    named = by_name.get(posixpath.basename(relative), {}) if relative else {}
    elsewhere = [path for normal, path in named.items() if normal.endswith('/' + relative)]
    if len(elsewhere) == 1:
        start = _normal(elsewhere[0])[:-len(relative) - 1]
        if not any(folder == start or folder.startswith(start + '/') for folder in thread_folders):
            return elsewhere[0]
    if elsewhere:
        logfunc(f'No media taken for "{uri}": it is not under the JSON file\'s folders, '
                f'and {len(elsewhere)} files end in it')
    return None

@artifact_processor
def get_fb_messages(context):
    """Extracts chat messages from a Facebook Messenger JSON export"""
    files_found = [str(path) for path in context.get_files_found()]
    by_name = {}
    for path in files_found:
        by_name.setdefault(posixpath.basename(_normal(path)), {})[_normal(path)] = path
    thread_files = [path for path in files_found
                    if os.path.basename(path).endswith('.json') and _load_thread(path) is not None]
    thread_folders = {posixpath.dirname(_normal(path)) for path in thread_files}
    data_list = []
    source_paths = set()
    for file_found in thread_files:
        deserialized = _load_thread(file_found)
        if deserialized is not None:
            participants = deserialized['participants']
            messages = deserialized['messages']
            source_paths.add(file_found)
            owner = participants[0]
            without_owner = [p for p in participants if p != owner]
            without_owner = ", ".join(without_owner)

            thread = deserialized.get('threadName')

            for x in messages:
                sender_name = x.get('senderName', '')
                unsent = x.get('isUnsent', '')
                timestamp = x.get('timestamp', '')
                time_utc = datetime.datetime.fromtimestamp(timestamp/1000, tz=datetime.timezone.utc)
                message = x.get('text', '')
                media = x.get('media', None)
                attach_file = None
                media_uris = []
                for entry in media if isinstance(media, list) else []:
                    fpath = entry.get("uri") if isinstance(entry, dict) else None
                    if not isinstance(fpath, str) or not fpath:
                        continue
                    media_uris.append(fpath)
                    if attach_file is None and "Failed to download media" not in fpath:
                        media_path = _media_path(by_name, thread_folders, fpath, file_found)
                        attach_file = check_in_media(media_path, fpath) if media_path else None
                if sender_name == owner:
                    out = 1
                    receiver = without_owner
                else:
                    out = 0
                    without_sender = [p for p in participants if p != sender_name]
                    receiver = ", ".join(without_sender)
                data_list.append((time_utc, out, sender_name, thread, message, attach_file,
                                  '\n'.join(media_uris), receiver, unsent))

    data_headers = (('Timestamp', 'datetime'), "Outgoing", "Sender", "Thread", "Message", ('Attachment File', 'media'), "Attachment URIs (as stored)", "Receiver", "Unsent")

    return data_headers, data_list, '\n'.join(sorted(source_paths))
