__artifacts_v2__ = {
    "instagramRecentreq": {
        "name": "Instagram Archive - Recent Follow Req",
        "description": "Parses the relationships_permanent_follow_requests list of an Instagram data archive (recent_follow_requests.json)",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-27",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "The column headed Following holds the account value of each follow request "
                 "record as stored. The heading does not establish a follow relationship.",
        "paths": ('*/followers_and_following/recent_follow_requests.json'),
        "output_types": "standard",
        "artifact_icon": "brand-instagram",
    }
}

import os
import json

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc


@artifact_processor
def instagramRecentreq(context):
    data_list = []
    source_paths = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found).startswith('recent_follow_requests.json'):
            source_paths.add(file_found)
            with open(file_found, 'r', encoding='utf-8') as fp:
                deserialized = json.load(fp)

            for x in deserialized['relationships_permanent_follow_requests']:
                entry = x['string_list_data'][0]
                href = entry.get('href', '')
                value = entry.get('value', '')
                timestamp = entry.get('timestamp', '')
                timestamp = convert_unix_ts_to_utc(timestamp) if timestamp else ''
                data_list.append((timestamp, value, href, context.get_relative_path(file_found)))

    data_headers = (('Timestamp', 'datetime'), 'Following', 'Href', 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))
