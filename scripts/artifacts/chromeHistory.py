__artifacts_v2__ = {
    "chromeHistory": {
        "name": "Chrome Web History",
        "description": "Parses Google Chrome History from Takeout",
        "author": "@KevinPagano3",
        "creation_date": "2021-08-20",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads Chrome/BrowserHistory.json and, in newer exports, Chrome/History.json. Two of the "
                 "four History.json files checked had entries, 146 in all. None had a page_transition field, "
                 "so Page Transition is empty for them. They had a page_transition_qualifier field instead, "
                 "which held the same value on every entry and is not reported. The Session list in "
                 "History.json is not read.",
        "paths": ('*/Chrome/BrowserHistory.json', '*/Chrome/History.json'),
        "output_types": "standard",
        "artifact_icon": "brand-chrome",
        "sample_data": {
            "mvs2020_takeout": "Google Takeout | 161 rows",
            "mvs2021_takeout": "Google Takeout | 222 rows",
            "mvs2022_takeout": "Google Takeout | 40 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 143 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 3 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    }
}

import json
import os

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc


@artifact_processor
def chromeHistory(context):
    data_list = []
    source_paths = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) not in ('BrowserHistory.json', 'History.json'):
            continue
        source_paths.append(file_found)
        with open(file_found, encoding='utf-8') as f:
            data = json.load(f)

        for site in data.get('Browser History', []):
            timestamp = site.get('time_usec', '')
            timestamp = convert_unix_ts_to_utc(timestamp) if timestamp else ''
            data_list.append((timestamp, site.get('title', ''), site.get('url', ''),
                              site.get('page_transition', '')))

    data_headers = (('Timestamp', 'datetime'), 'Webpage Title', 'URL', 'Page Transition')
    return data_headers, data_list, '\n'.join(source_paths)
