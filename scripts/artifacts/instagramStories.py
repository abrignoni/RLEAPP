__artifacts_v2__ = {
    "instagramStories": {
        "name": "Instagram Archive - Stories",
        "description": "Parses stories and their media from an Instagram data archive (stories.json)",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-27",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "Media is looked up by the path the record names, in the folders from the JSON file up to its archive folder (the one above content, messages or the personal information folder, and above any your_..._activity folder) and no higher. If it is not there, a file elsewhere is used only when it is the one file found with that path and the folder the path starts from holds none of the JSON files this artifact reads. Such a file is not shown to belong to the record's archive.",
        "paths": ('*/content/stories.json', '*/media/stories/*'),
        "output_types": "standard",
        "artifact_icon": "brand-instagram",
    }
}

import os
import json

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, check_in_media
from scripts.instagram_media import ArchiveMedia


@artifact_processor
def instagramStories(context):
    data_list = []
    source_paths = set()
    files_found = [str(path) for path in context.get_files_found()]
    archive_media = ArchiveMedia(files_found, [
        path for path in files_found if os.path.basename(path).startswith('stories.json')])
    for file_found in files_found:
        if os.path.basename(file_found).startswith('stories.json'):
            source_paths.add(file_found)
            with open(file_found, 'r', encoding='utf-8') as fp:
                deserialized = json.load(fp)

            for x in deserialized['ig_stories']:
                title = x.get('title', '')
                uri = x.get('uri', '')
                timestamp = x.get('creation_timestamp', '')
                timestamp = convert_unix_ts_to_utc(timestamp) if timestamp else ''
                media_path = archive_media.find(uri, file_found) if uri else None
                media_ref = check_in_media(
                    media_path, title,
                    force_extension=os.path.splitext(uri)[1]) if media_path else None
                data_list.append((timestamp, title, media_ref, context.get_relative_path(file_found)))

    data_headers = (('Timestamp', 'datetime'), 'Title', ('Media', 'media'), 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))
