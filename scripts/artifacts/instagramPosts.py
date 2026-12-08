__artifacts_v2__ = {
    "instagramPosts": {
        "name": "Instagram Archive - Posts",
        "description": "Parses posts, post media, and EXIF/GPS metadata from an Instagram data archive (posts_1.json)",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-21",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "Media is looked up by the path the record names, in the folders from the JSON file up to its archive folder (the one above content, messages or the personal information folder, and above any your_..._activity folder) and no higher. If it is not there, a file elsewhere is used only when it is the one file found with that path and the folder the path starts from holds none of the JSON files this artifact reads. Such a file is not shown to belong to the record's archive.",
        "paths": ('*/content/posts_1.json', '*/media/*'),
        "output_types": ['html', 'tsv', 'timeline', 'lava', 'kml'],
        "artifact_icon": "brand-instagram",
    }
}

import os
import json

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, check_in_media
from scripts.instagram_media import ArchiveMedia


@artifact_processor
def instagramPosts(context):
    data_list = []
    source_paths = set()
    files_found = [str(path) for path in context.get_files_found()]
    archive_media = ArchiveMedia(files_found, [
        path for path in files_found if os.path.basename(path).startswith('posts_1.json')])
    for file_found in files_found:
        if os.path.basename(file_found).startswith('posts_1.json'):
            source_paths.add(file_found)
            with open(file_found, 'r', encoding='utf-8') as fp:
                deserialized = json.load(fp)

            for post in deserialized:
                for media_item in post.get('media', []):
                    title = media_item.get('title', '')
                    uri = media_item.get('uri', '')
                    timestamp = media_item.get('creation_timestamp', '')
                    timestamp = convert_unix_ts_to_utc(timestamp) if timestamp else ''
                    media_path = archive_media.find(uri, file_found) if uri else None
                    media_ref = check_in_media(
                        media_path, title,
                        force_extension=os.path.splitext(uri)[1]) if media_path else None

                    deviceid = sourcetype = scenecapturetype = ''
                    software = datetimeexif = latitude = longitude = ''
                    metadata = media_item.get('media_metadata') or {}
                    for meta in metadata.values():
                        exif_list = meta.get('exif_data') or []
                        if exif_list:
                            exif = exif_list[0]
                            deviceid = exif.get('device_id', '')
                            sourcetype = exif.get('source_type', '')
                            scenecapturetype = exif.get('scene_capture_type', '')
                            software = exif.get('software', '')
                            datetimeexif = exif.get('date_time_original', '')
                            latitude = exif.get('latitude', '')
                            longitude = exif.get('longitude', '')

                    data_list.append((timestamp, datetimeexif, title, media_ref, uri, latitude, longitude,
                                      deviceid, sourcetype, scenecapturetype, software,
                                      context.get_relative_path(file_found)))

    data_headers = (('Timestamp', 'datetime'), 'Date Time EXIF', 'Title', ('Content', 'media'), 'URI',
                    'Latitude', 'Longitude', 'Device ID', 'Source Type',
                    'Scene Capture type', 'Software', 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))
