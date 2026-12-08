__artifacts_v2__ = {
    "snapRepconN": {
        "name": "Snapchat - Reported Conversations",
        "description": "Reported conversations parsed from a Snapchat law enforcement return (reported_conversations.csv).",
        "author": "@AlexisBrignoni",
        "creation_date": "2024-06-13",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Snapchat",
        "notes": "Media is matched by file name across the whole input, so run one return per input. With two returns in one input, a row can show a same-named file from the other return.",
        "paths": ('*/reported_conversations.csv', '*/*.*'),
        "output_types": "standard",
        "artifact_icon": "flag",
    }
}

import csv
import os
import re
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, check_in_media

_MONTHS = {'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
           'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}


def _snap_ts(value):
    # Older returns: "Wed Aug 19 12:00:00 UTC 2021"; newer returns: "2026-04-11 04:02:00 UTC".
    value = (value or '').strip()
    if value.endswith(' UTC'):
        try:
            return datetime.strptime(value[:-4], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    parts = value.split(' ')
    try:
        return datetime(int(parts[5]), _MONTHS[parts[1]], int(parts[2]),
                        *(int(x) for x in parts[3].split(':')), tzinfo=timezone.utc)
    except (IndexError, KeyError, ValueError):
        return value


def _read_sections(file_path):
    # The file holds one or more sections, each made of a quoted multi-line
    # legend, a row of '=' characters, a header row, then data rows. Legend
    # rows parse as a single cell, so rows with fewer than two cells are not data.
    sections = []
    rows = None
    pending_header = False
    with open(file_path, 'r', newline='', encoding='utf-8') as f:
        for row in csv.reader(f, delimiter=',', quotechar='"', quoting=csv.QUOTE_ALL):
            if any(cell and set(cell) == {'='} for cell in row):
                pending_header = True
                rows = None
            elif pending_header:
                rows = []
                sections.append((row, rows))
                pending_header = False
            elif rows is not None and len(row) >= 2:
                rows.append(row)
    return sections


def _column(name):
    if name == 'message_timestamp':
        return ('Message_timestamp', 'datetime')
    return name.capitalize()


@artifact_processor
def snapRepconN(context):
    files_found = [str(f) for f in context.get_files_found()]

    # Media files in the return are named by media_id (with or without an extension).
    media_lookup = {}
    for path in files_found:
        name = os.path.basename(path)
        if name.lower().endswith('.csv'):
            continue
        media_lookup.setdefault(name, path)
        media_lookup.setdefault(os.path.splitext(name)[0], path)
        # Newer returns name media "<type>~media_v4~...~b~<id>~v4.<ext>" and the
        # CSV media_id column holds only the "b~<id>" token; key by it too.
        token = re.search(r'~(b~[^~]+)~v4', name)
        if token:
            media_lookup.setdefault(token.group(1), path)

    checked_in = {}

    def _media_refs(media_field):
        refs = []
        for token in (t.strip() for t in (media_field or '').split(';')):
            token = token.split(':')[-1].strip()  # values may come as "media_type:media_id"
            path = media_lookup.get(token)
            if not token or not path:
                continue
            if path not in checked_in:
                checked_in[path] = check_in_media(path, os.path.basename(path))
            if checked_in[path]:
                refs.append(checked_in[path])
        return refs

    # Columns are mapped by header name, never by position (the layout changes across
    # return versions). Known fields are pre-seeded to keep a stable column order;
    # any new fields Snapchat adds are appended as they appear.
    field_names = ['reporter_user_id', 'reason', 'context', 'reported_user_id',
                   'reported_profile_type', 'conversation_id', 'reported_message_id',
                   'message_timestamp', 'message_id', 'sender_user_id', 'sender_username',
                   'text', 'media_id', 'reply_to_message_id', 'message_type']
    records = []
    source_path = ''
    parsed = set()
    for file_found in files_found:
        if not os.path.basename(file_found).startswith('reported_conversations.csv'):
            continue
        real_path = os.path.realpath(file_found)
        if real_path in parsed:  # the same file can match more than one search pattern
            continue
        parsed.add(real_path)
        source_path = file_found
        for header, rows in _read_sections(file_found):
            header = [h.strip().lower() for h in header]
            for name in header:
                if name != 'timestamp' and name not in field_names:
                    field_names.append(name)
            for raw in rows:
                if not any(cell.strip() for cell in raw):
                    continue
                values = dict(zip(header, raw))
                timestamp = _snap_ts(values.pop('timestamp', ''))
                if values.get('message_timestamp'):
                    values['message_timestamp'] = _snap_ts(values['message_timestamp'])
                records.append((timestamp, values, _media_refs(values.get('media_id', ''))))

    # Media is placed right after Timestamp for readability.
    data_headers = tuple([('Timestamp', 'datetime'), ('Media', 'media')]
                         + [_column(name) for name in field_names])
    # A single media reference is emitted as a bare id (what the LAVA viewer
    # resolves); a list is kept only when a record links more than one file.
    data_list = [[timestamp, (refs[0] if len(refs) == 1 else refs) if refs else '']
                 + [values.get(name, '') for name in field_names]
                 for timestamp, values, refs in records]

    return data_headers, data_list, context.get_relative_path(source_path)
