__artifacts_v2__ = {
    "instagramProfchanges": {
        "name": "Instagram Archive - Profile Changes",
        "description": "Parses profile changes from an Instagram data archive (profile_changes.json)",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-20",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "",
        "paths": ('*/account_information/profile_changes.json',
                  '*/personal_information/profile_changes.json'),
        "output_types": ['html', 'tsv', 'lava'],
        "html_columns": ["Items"],
        "artifact_icon": "brand-instagram",
    }
}

import os
import json

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc
from scripts.html_safe import esc


@artifact_processor
def instagramProfchanges(context):
    data_list = []
    source_paths = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found).startswith('profile_changes.json'):
            source_paths.add(file_found)
            with open(file_found, 'r', encoding='utf-8') as fp:
                deserialized = json.load(fp)

            for x in deserialized['profile_profile_change']:
                if not x.get('title'):
                    continue
                title = x.get('title', '')
                aggregator = ''
                for section in ('media_map_data', 'string_map_data'):
                    block = x.get(section)
                    if not block:
                        continue
                    for y, z in block.items():
                        for c, d in z.items():
                            if d and 'timestamp' in c:
                                d = convert_unix_ts_to_utc(d)
                            aggregator += f'{esc(y)} - {esc(c)} - {esc(d)} <br>'
                data_list.append((title, aggregator, context.get_relative_path(file_found)))

    data_headers = ('Title', 'Items', 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))
