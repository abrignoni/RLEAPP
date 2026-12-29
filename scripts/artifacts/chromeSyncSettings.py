"""Chrome sync settings from a Google Takeout, for RLEAPP.

Author: @AlexisBrignoni, Claude.
"""

__artifacts_v2__ = {
    "chromeSyncSettings": {
        "name": "Chrome Sync Settings",
        "description": "Entries from the Chrome/SyncSettings.json file of a Google Takeout, or the "
                       "Chrome/Settings.json file of a newer one, each with the section it sits in. Entries stored "
                       "as a name and a value fill those columns. Any other entry is shown as its JSON.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-14",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads each Chrome/SyncSettings.json a Takeout holds and, in newer exports, each "
                 "Chrome/Settings.json. Each file is a JSON object whose top-level keys are sections. A "
                 "Search Engines section is left out here; Chrome Search Engines reads it from Settings.json. "
                 "Every other top-level section that is a list is read, including any a later Takeout adds. A "
                 "section that is not a list is counted in the run log and skipped. One row is written per "
                 "entry. Section is the top-level key it came from. When the entry has name and value fields, "
                 "they fill Name and Value; a Priority Preferences entry holds them one level down, under its "
                 "preference key, and they are read from there. In every file checked those values were JSON "
                 "strings, so a value that is itself a JSON object or array is kept as the string the export "
                 "holds, and a string setting keeps its quotes. A value that is not a JSON string is written "
                 "as its JSON text, re-serialised by the parser. Any other entry is written with an empty "
                 "Name and its own JSON in Value, and is counted in the run log. That was the case for 44 of "
                 "61 rows on mvs2025_takeout_20241129 and 7 of 21 on mvs2021_takeout. Source File names the "
                 "file each row came from. The name SyncSettings.json suggests Chrome settings synced to the "
                 "Google account; what Google puts in either file is not sourced here. These are Takeout "
                 "export files, not a reading of a Chrome profile on a device. Chrome/Extensions.json is not "
                 "read here; Chrome Extensions reads its Extensions key. No section, name or value is given a "
                 "meaning here.",
        "paths": ('*/Chrome/SyncSettings.json', '*/Chrome/Settings.json'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 10 rows (Preferences; Apps, App Settings and Themes empty)",
            "mvs2020_takeout": "Google Takeout | 5 rows",
            "mvs2021_takeout": "Google Takeout | 21 rows",
            "mvs2022_takeout": "Google Takeout | 6 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 61 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 4 rows",
            "mvs2026_takeout_personal": "Google Takeout | 1 row",
            "mvs2026_takeout_work": "Google Takeout | 1 row",
        },
    }
}

import json
import os
from collections import Counter

from scripts.ilapfuncs import artifact_processor, logfunc


def _read(path):
    with open(path, encoding='utf-8') as handle:
        return json.load(handle)


@artifact_processor
def chromeSyncSettings(context):
    data_headers = ('Section', 'Name', 'Value', 'Source File')
    data_list = []
    read = []
    problems = Counter()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) not in ('SyncSettings.json', 'Settings.json'):
            continue
        try:
            data = _read(file_found)
        except (OSError, ValueError):
            problems['settings files that could not be read as JSON'] += 1
            continue
        if not isinstance(data, dict):
            problems['settings files whose top level is not an object'] += 1
            continue
        relative = context.get_relative_path(file_found)
        wrote = False
        for section, entries in data.items():
            if section == 'Search Engines':
                continue
            if not isinstance(entries, list):
                problems[f'{section} sections whose value is not a list, skipped'] += 1
                continue
            for entry in entries:
                if isinstance(entry, dict) and isinstance(entry.get('preference'), dict):
                    entry = entry['preference']
                if isinstance(entry, dict) and 'name' in entry and 'value' in entry:
                    name = entry['name']
                    value = entry['value']
                    if not isinstance(value, str):
                        value = json.dumps(value, ensure_ascii=False)
                else:
                    name = ''
                    value = json.dumps(entry, ensure_ascii=False)
                    problems[f'{section} entries not in name/value form'] += 1
                data_list.append((section, name, value, relative))
                wrote = True
        if wrote:
            read.append(file_found)
    if problems:
        logfunc('Chrome Sync Settings: '
                + ', '.join(f'{count} {kind}' for kind, count in sorted(problems.items())))
    return data_headers, data_list, '\n'.join(read)
