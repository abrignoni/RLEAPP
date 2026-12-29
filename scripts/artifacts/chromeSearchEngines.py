__artifacts_v2__ = {
    "chromeSearchEngines": {
        "name": "Chrome Search Engines",
        "description": "Parses Google Chrome Search Engines from Takeout",
        "author": "@upintheairsheep & @KevinPagano3",
        "creation_date": "2023-08-17",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the Search Engines list of Chrome/SearchEngines.json and, in newer exports, "
                 "Chrome/Settings.json. The two dates are read as microseconds since 1601-01-01 UTC. A "
                 "stored date of 0 is shown as empty.",
        "paths": ('*/Chrome/SearchEngines.json', '*/Chrome/Settings.json'),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "mvs2021_takeout": "Google Takeout | 7 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 10 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    }
}

import json

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc


def _webkit_to_utc(stamp):
    # Chrome/WebKit epoch: microseconds since 1601-01-01 -> Unix seconds
    return convert_unix_ts_to_utc(int(stamp) / 1000000 - 11644473600) if stamp else ''


@artifact_processor
def chromeSearchEngines(context):
    data_list = []
    source_paths = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        source_paths.append(file_found)
        with open(file_found, encoding='utf-8') as f:
            data = json.load(f)

        for site in data.get('Search Engines', []):
            date_created = _webkit_to_utc(site.get('date_created'))
            last_modified = _webkit_to_utc(site.get('last_modified'))
            data_list.append((
                date_created, last_modified, site.get('short_name', ''), site.get('keyword', ''),
                site.get('url', ''), site.get('originating_url', ''), site.get('sync_guid', ''),
                site.get('favicon_url', ''), site.get('suggestions_url', ''), site.get('new_tab_url', ''),
                site.get('input_encodings', ''), site.get('safe_for_autoreplace', ''),
                site.get('prepopulate_id', ''), site.get('image_url_post_params', ''),
                site.get('is_active', ''), site.get('image_url', ''), site.get('starter_pack_id', '')))

    data_headers = (('Date Created', 'datetime'), ('Date Last Modified', 'datetime'),
                    '(Short) Name', 'Keyword', 'URL Syntax', 'API URL', 'Sync GUID', 'Favicon URL',
                    'Suggestions URL', 'New Tab URL', 'Input Encodings', 'Safe Autoreplace?',
                    'Pre-populate ID', 'Image URL Post Parameters', 'Is Active?', 'Image URL',
                    'Starter Pack ID')
    return data_headers, data_list, '\n'.join(source_paths)
