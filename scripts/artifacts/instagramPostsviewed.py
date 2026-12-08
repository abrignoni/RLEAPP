__artifacts_v2__ = {
    "instagramPostsviewed": {
        "name": "Instagram Archive - Posts Viewed",
        "description": "Parses the provider's posts viewed list (impressions_history_posts_seen) from an Instagram data archive (posts_viewed.json); the label is the provider's",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-27",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "",
        "paths": ('*/ads_and_content/posts_viewed.json'),
        "output_types": "standard",
        "artifact_icon": "brand-instagram",
    }
}

import os
import json

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc


@artifact_processor
def instagramPostsviewed(context):
    data_list = []
    source_paths = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found).startswith('posts_viewed.json'):
            source_paths.add(file_found)
            with open(file_found, 'r', encoding='utf-8') as fp:
                deserialized = json.load(fp)

            for x in deserialized['impressions_history_posts_seen']:
                author = x['string_map_data']['Author'].get('value', '')
                timestamp = x['string_map_data']['Time'].get('timestamp', '')
                timestamp = convert_unix_ts_to_utc(timestamp) if timestamp else ''
                data_list.append((timestamp, author, context.get_relative_path(file_found)))

    data_headers = (('Timestamp', 'datetime'), 'Author', 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))
