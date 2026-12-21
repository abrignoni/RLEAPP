__artifacts_v2__ = {
    "snapCalllogsN": {
        "name": "Snapchat - Call Logs",
        "description": "Call records parsed from a Snapchat law enforcement return "
                       "(call_logs.csv), one row per call, with the columns the file carries and the "
                       "usernames listed under the call.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-09",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Snapchat",
        "notes": "Participants (listed under the call) holds the usernames in the participant rows that "
                 "follow the call in the file, separated by commas, in file order. It is blank when no "
                 "participant rows were read for the call. A list under the call is read only when its header "
                 "row has a username column. The join and leave times are in Snapchat - Call Log "
                 "Participants. In the layout reported in abrignoni/RLEAPP issue 770, the one participant row "
                 "names a different username than call_creator_username, so the creator may not be listed. "
                 "The participant rows were read on a constructed file in that layout, not on a real return.",
        "paths": ('*/call_logs.csv',),
        "output_types": "standard",
        "artifact_icon": "phone",
    },
    "snapCallParticipants": {
        "name": "Snapchat - Call Log Participants",
        "description": "Participant rows listed under each call in a Snapchat law enforcement return "
                       "(call_logs.csv), one row per participant row, with the join and leave times.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Snapchat",
        "notes": "Joined Timestamp, Leave Timestamp and Username are the joined_timestamp, leave_timestamp "
                 "and username values of the participant row. The Call columns are the values of the last "
                 "call row before it in the file. A time that ends in UTC and is in one of the two formats "
                 "the module reads is shown as a UTC time. Any other value is shown as text, without its "
                 "leading or trailing spaces. The layout is the one reported in abrignoni/RLEAPP issue 770 "
                 "and was read on a constructed file, not on a real return.",
        "paths": ('*/call_logs.csv',),
        "output_types": "standard",
        "artifact_icon": "users",
    },
}

import csv
import os
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor

_DATETIME_COLUMNS = ('call_start', 'call_end')


def _snap_ts(value):
    # Return format: "Apr 06 2026 03:48:31 UTC" (some return sections use
    # "2026-04-06 03:48:31 UTC"). Non-UTC values are kept as plain text.
    value = (value or '').strip()
    if value.endswith(' UTC'):
        for fmt in ('%b %d %Y %H:%M:%S', '%Y-%m-%d %H:%M:%S'):
            try:
                return datetime.strptime(value[:-4], fmt).replace(tzinfo=timezone.utc)
            except ValueError:
                pass
    return value


def _read_calls(file_path):
    """[(call dict, [participant dict])] in file order.

    Each call is its own block: a row of '=' characters, the call header row, then the call row. A row of
    '-' characters starts the participant part: a label, a header row and one row per participant.
    Legend and label rows parse as a single cell, so a row with fewer than two cells is not data. Values
    are keyed by header name, never by position, so a column added later cannot shift the others."""
    calls = []
    part = None         # what the next rows belong to: 'call', 'participant' or nothing yet
    header = None
    in_block = False    # a call row was read since the last '=' row
    with open(file_path, 'r', newline='', encoding='utf-8') as f:
        for row in csv.reader(f, delimiter=',', quotechar='"', quoting=csv.QUOTE_ALL):
            if any(cell and set(cell) == {'='} for cell in row):
                part, header, in_block = 'call', None, False
            elif any(cell and set(cell) == {'-'} for cell in row):
                part, header = ('participant' if in_block else None), None
            elif part == 'call' and row and header is None:
                header = [name.strip().lower() for name in row]
            elif part and len(row) >= 2 and any(cell.strip() for cell in row):
                if header is None:
                    header = [name.strip().lower() for name in row]
                    if 'username' not in header:
                        part = None     # another kind of list: not read as participants
                elif part == 'call':
                    calls.append((dict(zip(header, row)), []))
                    in_block = True
                else:
                    calls[-1][1].append(dict(zip(header, row)))
    return calls


def _all_calls(context):
    """(calls of every call_logs.csv found, their paths joined by newlines)."""
    calls = []
    sources = []
    parsed = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found).startswith('call_logs.csv'):
            continue
        real_path = os.path.realpath(file_found)
        if real_path in parsed:
            continue
        parsed.add(real_path)
        sources.append(file_found)
        calls.extend(_read_calls(file_found))
    return calls, '\n'.join(sources)


@artifact_processor
def snapCalllogsN(context):
    calls, source_path = _all_calls(context)
    field_names = []
    for call, _ in calls:
        field_names.extend(name for name in call if name not in _DATETIME_COLUMNS and name not in field_names)
    data_headers = tuple([('Call_start', 'datetime'), ('Call_end', 'datetime')]
                         + [name.capitalize() for name in field_names]
                         + ['Participants (listed under the call)'])
    data_list = [[_snap_ts(call.get(name, '')) for name in _DATETIME_COLUMNS]
                 + [call.get(name, '') for name in field_names]
                 + [', '.join(person.get('username', '') for person in people)]
                 for call, people in calls]
    return data_headers, data_list, source_path


@artifact_processor
def snapCallParticipants(context):
    calls, source_path = _all_calls(context)
    data_headers = (('Joined Timestamp', 'datetime'), ('Leave Timestamp', 'datetime'), 'Username',
                    ('Call Start', 'datetime'), 'Call Type', 'Call Creator Username', 'Call ID')
    data_list = [(_snap_ts(person.get('joined_timestamp', '')), _snap_ts(person.get('leave_timestamp', '')),
                  person.get('username', ''), _snap_ts(call.get('call_start', '')), call.get('call_type', ''),
                  call.get('call_creator_username', ''), call.get('call_id', ''))
                 for call, people in calls for person in people]
    return data_headers, data_list, source_path
