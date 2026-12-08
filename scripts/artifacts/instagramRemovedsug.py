__artifacts_v2__ = {
    "instagramRemovedsug": {  # This should match the function name exactly
        "name": "Instagram Archive - Removed Account Suggestions",
        "description": "Parses Instagram removed suggested accounts",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-30",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "The column headed Removed Account Suggestion holds the record's value as stored in relationships_dismissed_suggested_users, and the column headed Profile URL holds its href as stored.",
        "paths": ('*/followers_and_following/removed_suggestions.json'),
        "output_types": "standard",  # or ["html", "tsv", "timeline", "lava"]
        "artifact_icon": "brand-instagram",
    }
}

import os
import json

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc

@artifact_processor
def instagramRemovedsug(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = set()
    for file_found in files_found:
        file_found = str(file_found)
        
        filename = os.path.basename(file_found)
        
        if filename.startswith('removed_suggestions.json'):
            source_paths.add(file_found)
            
            with open(file_found, "r", encoding="utf-8") as fp:
                deserialized = json.load(fp)
        
            for x in deserialized['relationships_dismissed_suggested_users']:
                href = x['string_list_data'][0].get('href', '')
                value = x['string_list_data'][0].get('value', '')
                timestamp = x['string_list_data'][0].get('timestamp', '')
                timestamp = convert_unix_ts_to_utc(timestamp) if timestamp else ''
                
                data_list.append((timestamp, value, href, context.get_relative_path(file_found)))
    
    data_headers = (('Timestamp','datetime'),'Removed Account Suggestion', 'Profile URL', 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))