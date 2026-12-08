__artifacts_v2__ = {
    "instagramInfotoadv": {
        "name": "Instagram Archive - Info Submitted to Adv",
        "description": "Parses information submitted to advertisers from an Instagram data archive",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-21",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "",
        "paths": ("*/ads_and_businesses/information_you've_submitted_to_advertisers.json"),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "brand-instagram",
    }
}

import os
import json

from scripts.ilapfuncs import artifact_processor


@artifact_processor
def instagramInfotoadv(context):
    data_list = []
    source_paths = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found).startswith("information_you've_submitted_to_advertisers.json"):
            source_paths.add(file_found)
            with open(file_found, 'r', encoding='utf-8') as fp:
                deserialized = json.load(fp)

            for x in deserialized['ig_lead_gen_info']:
                label = x.get('label', '')
                value = x.get('value', '')
                data_list.append((label, value, context.get_relative_path(file_found)))

    data_headers = ('Label', 'Value', 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))
