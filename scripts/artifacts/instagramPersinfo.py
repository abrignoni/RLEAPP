__artifacts_v2__ = {
    "instagramPersinfo": {
        "name": "Instagram Archive - Personal Info",
        "description": "Parses the Profile Photo, Email, Phone Number, Gender, Date of birth and Website entries of personal_information.json in an Instagram data archive; other keys in the file are not reported",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-30",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "Media is looked up by the path the record names, in the folders from the JSON file up to its archive folder (the one above content, messages or the personal information folder, and above any your_..._activity folder) and no higher. If it is not there, a file elsewhere is used only when it is the one file found with that path and the folder the path starts from holds none of the JSON files this artifact reads. Such a file is not shown to belong to the record's archive.",
        "paths": ('*/*_information/personal_information.json', '*/media/other/*.jpg'),
        "output_types": "standard",  # or ["html", "tsv", "timeline", "lava"]
        "artifact_icon": "brand-instagram",
    }
}

import json
import os

from scripts.ilapfuncs import artifact_processor, check_in_media, convert_unix_ts_to_utc
from scripts.instagram_media import ArchiveMedia

def timestamp_check(timestamp):
    if timestamp:
        return convert_unix_ts_to_utc(timestamp)
    return ''

@artifact_processor
def instagramPersinfo(context):
    files_found = context.get_files_found()
    data_list = []
    sources = []
    archive_media = ArchiveMedia(files_found, [
        path for path in files_found if os.path.basename(str(path)).startswith('personal_information.json')])
    
    for file_found in files_found:
        file_found = str(file_found)
        
        filename = os.path.basename(file_found)
        if filename.startswith('personal_information.json'):
            sources.append(file_found)
            with open(file_found, "rb") as fp:
                deserialized = json.load(fp)
                for x in deserialized['profile_user']:
                    for key, values in x.items():
                        if key == 'media_map_data':
                            for a, b in values.items():
                                if a == 'Profile Photo':
                                    uri = b.get('uri', '')
                                    value = (b.get('title', ''))
                                    timestamp = timestamp_check(b.get('creation_timestamp', ''))
                                    media_item = ''
                                    media_path = archive_media.find(uri, file_found) if uri else None
                                    if media_path:
                                        sources.append(media_path)
                                        media_item = check_in_media(media_path, os.path.basename(uri))
                                    data_list.append((timestamp, a, value, media_item, '',
                                                      context.get_relative_path(file_found)))
                        elif key == 'string_map_data':
                            for a, b in values.items():
                                if a in ['Email','Phone Number','Gender','Date of birth','Website']:
                                    href = (b.get('href', ''))
                                    value = (b.get('value', ''))
                                    timestamp = timestamp_check(b.get('timestamp', ''))
                                    data_list.append((timestamp, a, value, '', href,
                                                      context.get_relative_path(file_found)))
                                                   
    data_headers = (('Timestamp', 'datetime'), 'Key', 'Value', ('Media', 'media'), 'HREF', 'Source File')
    #('HREF/URI','media'))
    source_files = "\n".join(context.get_relative_path(s) for s in dict.fromkeys(sources))
    return data_headers, data_list, source_files