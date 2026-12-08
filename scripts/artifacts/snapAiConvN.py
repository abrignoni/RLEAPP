__artifacts_v2__ = {
    "snapAiConvN": {
        "name": "Snapchat - My AI Conversations",
        "description": "Rows of ai_conversations.csv from a Snapchat law enforcement return, with "
                       "the columns the file carries, plus Media and Source File.",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-07-09",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Snapchat",
        "notes": "Each media file belongs to the deepest folder holding a Snapchat return CSV (one of the five these artifacts read) that holds it, or, when no such folder holds it, to the one such folder sharing the most leading folders with it (a tie gives it to none). A record shows only media of its own CSV's folder, the first match by media id, a file inside that folder before one outside it. A file outside every such folder can come from another return that has none of these CSVs.",
        "paths": ('*/ai_conversations.csv', '*/*.*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
    }
}

import csv
import os
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, check_in_media
from scripts.snap_media import SnapMedia

_DATETIME_COLUMNS = ('timestamp',)


def _snap_ts(value):
    # Return format: "2026-03-30 20:41:22 UTC" (some return sections use
    # "Mar 30 2026 20:41:22 UTC"). Non-UTC values are kept as plain text.
    value = (value or '').strip()
    if value.endswith(' UTC'):
        for fmt in ('%Y-%m-%d %H:%M:%S', '%b %d %Y %H:%M:%S'):
            try:
                return datetime.strptime(value[:-4], fmt).replace(tzinfo=timezone.utc)
            except ValueError:
                pass
    return value


def _read_sections(file_path):
    # The file holds a quoted multi-line legend, a row of '=' characters, a
    # header row, then data rows. Legend rows parse as a single cell, so rows
    # with fewer than two cells are not data.
    sections = []
    rows = None
    pending_header = False
    with open(file_path, 'r', newline='', encoding='utf-8') as f:
        for row in csv.reader(f, delimiter=',', quotechar='"', quoting=csv.QUOTE_ALL):
            if any(cell and set(cell) == {'='} for cell in row):
                pending_header = True
                rows = None
            elif pending_header and row:
                rows = []
                sections.append((row, rows))
                pending_header = False
            elif rows is not None and len(row) >= 2:
                rows.append(row)
    return sections


@artifact_processor
def snapAiConvN(context):
    # Columns are mapped by header name, never by position, so fields added in
    # future return versions cannot misalign the output.
    files_found = [str(f) for f in context.get_files_found()]

    # Media files in the return are named by media_id (see snapConvN). Key the
    # lookup by full name, name-without-extension, and the media_v4 "b~<id>"
    # token so any return layout links. Note: My AI returns seen so far carry a
    # different media_id form (e.g. "snap_<id>") and shipped no matching media,
    # so this path is present for completeness but not yet exercised by data.
    snap_media = SnapMedia(files_found)

    checked_in = {}

    def _media_refs(media_field, record_path):
        refs = []
        for token in (t.strip() for t in (media_field or '').split(';')):
            path = snap_media.find(token, record_path) if token else None
            if not token or not path:
                continue
            if path not in checked_in:
                checked_in[path] = check_in_media(path, os.path.basename(path))
            if checked_in[path]:
                refs.append(checked_in[path])
        return refs

    field_names = []
    records = []
    source_paths = []
    parsed = set()
    for file_found in files_found:
        if not os.path.basename(file_found).startswith('ai_conversations.csv'):
            continue
        real_path = os.path.realpath(file_found)
        if real_path in parsed:
            continue
        parsed.add(real_path)
        source_paths.append(file_found)
        for header, rows in _read_sections(file_found):
            header = [h.strip().lower() for h in header]
            for name in header:
                if name not in _DATETIME_COLUMNS and name not in field_names:
                    field_names.append(name)
            for raw in rows:
                if not any(cell.strip() for cell in raw):
                    continue
                values = dict(zip(header, raw))
                source_file = context.get_relative_path(file_found)
                timestamps = [_snap_ts(values.pop(name, '')) for name in _DATETIME_COLUMNS]
                records.append((source_file, timestamps, values, _media_refs(values.get('media_id', ''), file_found)))

    # Media is placed right after Timestamp for readability.
    data_headers = tuple([('Timestamp', 'datetime'), ('Media', 'media')]
                         + [name.capitalize() for name in field_names] + ['Source File'])
    # A single media reference is emitted as a bare id (what the LAVA viewer
    # resolves); a list is kept only when a record links more than one file.
    data_list = [timestamps + [(refs[0] if len(refs) == 1 else refs) if refs else '']
                 + [values.get(name, '') for name in field_names] + [source_file]
                 for source_file, timestamps, values, refs in records]

    return data_headers, data_list, '\n'.join(source_paths)
