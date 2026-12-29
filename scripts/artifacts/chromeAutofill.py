__artifacts_v2__ = {
    "chromeAutofill": {
        "name": "Chrome Autofill",
        "description": "Parses Google Chrome Autofill value information from Takeout",
        "author": "@upintheairsheep & @KevinPagano3",
        "creation_date": "2023-08-18",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the Autofill list of Chrome/Autofill.json and, in newer exports, Chrome/Addresses and "
                 "more.json. The Autofill Profile list, which holds names and addresses, and the Contact Info "
                 "list are not read.",
        "paths": ('*/Chrome/Autofill.json', '*/Chrome/Addresses and more.json'),
        "output_types": "standard",
        "artifact_icon": "pencil-minus",
        "sample_data": {
            "mvs2025_takeout_20241129": "Google Takeout | 7 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    }
}

import json
import os

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc


@artifact_processor
def chromeAutofill(context):
    data_list = []
    source_paths = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) not in ('Autofill.json', 'Addresses and more.json'):
            continue
        source_paths.append(file_found)
        with open(file_found, encoding='utf-8') as f:
            data = json.load(f)

        for site in data.get('Autofill', []):
            name = site.get('name', '')
            value = site.get('value', '')
            for stamp in site.get('usage_timestamp', []):
                # Chrome/WebKit epoch: microseconds since 1601-01-01 -> Unix seconds
                timestamp = (int(stamp) / 1000000) - 11644473600 if stamp else ''
                timestamp = convert_unix_ts_to_utc(timestamp) if timestamp else ''
                data_list.append((timestamp, name, value))

    data_headers = (('Usage Timestamp', 'datetime'), 'Field Type', 'Typed Value')
    return data_headers, data_list, '\n'.join(source_paths)
