__artifacts_v2__ = {
    "iNotes": {
        "name": "Apple Notes (iCloud Returns)",
        "description": "Apple Notes from an iCloud return (Notes/Metadata.txt) with note bodies "
                       "and attachments.",
        "author": "@AlexisBrignoni",
        "creation_date": "2023-02-02",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Timestamp Created and Timestamp Modified are the record's created and modified "
                 "timestamp values, read as Unix epoch values whose unit is taken from the size "
                 "of the number, and shown in UTC to the second. Attachments holds the matched "
                 "files whose path contains the Record Name and that sit inside the folder of "
                 "the record's Metadata.txt, the note body file included. A file inside a "
                 "deeper folder that has its own Metadata.txt belongs to that one instead. "
                 "Note is the text of the last such file whose path does not contain "
                 "'content'; a blank Note does not establish the note had no text. Source is "
                 "the path of the last matched file for the record; it is blank when no file "
                 "matched.",
        "paths": ('*/Notes/Metadata.txt', '*/Notes/*/**'),
        "output_types": "standard",
        "multiline_columns": ["Note"],
        "artifact_icon": "file-text",
    }
}

import json
import os

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, check_in_media
from scripts.record_media import RecordFolders


@artifact_processor
def iNotes(context):
    data_list = []
    source_paths = []
    files = [str(f) for f in context.get_files_found()]
    folders = RecordFolders([f for f in files if f.endswith('Metadata.txt')])
    for file_found in files:
        if not file_found.endswith('Metadata.txt'):
            continue
        source_paths.append(file_found)
        own_files = folders.files_for(files, file_found, held_only=True)
        with open(file_found, encoding='utf-8') as f:
            data = json.load(f)
        for record in data:
            recordname = record['recordName']
            created = record.get('created')
            created = convert_unix_ts_to_utc(created['timestamp']) if created else ''
            modified = record.get('modified')
            modified = convert_unix_ts_to_utc(modified['timestamp']) if modified else ''
            deleted = record.get('deleted')
            participants = record.get('participants')

            note_text = ''
            refs = []
            notapath = ''
            for match in own_files:
                if match.endswith('.DS_Store') or not os.path.isfile(match):
                    continue
                if recordname not in match:
                    continue
                ref = check_in_media(match, os.path.basename(match))
                if ref:
                    refs.append(ref)
                notapath = match
                # Test the evidence path, not the staged path, so the examiner's own
                # output folder name cannot decide which file holds the note body.
                if 'content' not in context.get_relative_path(match):
                    with open(match, encoding='utf-8', errors='backslashreplace') as g:
                        note_text = g.read()

            data_list.append((created, modified, note_text, recordname, refs,
                              '' if deleted is None else deleted,
                              '' if participants is None else str(participants),
                              context.get_relative_path(notapath)))

    data_headers = (('Timestamp Created', 'datetime'), ('Timestamp Modified', 'datetime'), 'Note',
                    'Record Name', ('Attachments', 'media'), 'Deleted?', 'Participants', 'Source')
    return data_headers, data_list, '\n'.join(source_paths)
