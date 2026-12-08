__artifacts_v2__ = {
    "instagramPrivacychange": {
        "name": "Instagram Archive - Privacy Change",
        "description": "Parses account privacy changes from an Instagram data archive (account_privacy_changes.json)",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-27",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "",
        "paths": ('*/login_and_account_creation/account_privacy_changes.json'),
        "output_types": "standard",
        "artifact_icon": "brand-instagram",
    }
}

import os
import json

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc


@artifact_processor
def instagramPrivacychange(context):
    data_list = []
    source_paths = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found).startswith('account_privacy_changes.json'):
            source_paths.add(file_found)
            with open(file_found, 'r', encoding='utf-8') as fp:
                deserialized = json.load(fp)

            for x in deserialized['account_history_account_privacy_history']:
                title = x.get('title', '')
                timestamp = x['string_map_data']['Time'].get('timestamp', '')
                timestamp = convert_unix_ts_to_utc(timestamp) if timestamp else ''
                data_list.append((timestamp, title, context.get_relative_path(file_found)))

    data_headers = (('Timestamp', 'datetime'), 'Title', 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))
