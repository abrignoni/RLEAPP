__artifacts_v2__ = {
    "takeoutGooglePhotos": {
        "name": "Google Photos",
        "description": "Photos and videos in the Google Photos folder of a Google Takeout: the picture, when it "
                       "was taken, when it was created in Google Photos, its location, and the device folder "
                       "recorded for it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "One row per item file (.json) in the Google Photos folder, and one per picture or video "
                 "that has none. Timestamp is Google's photoTakenTime and Created in Google Photos is its "
                 "creationTime, both stored in UTC. A wrong clock in the camera can give a wrong Timestamp. "
                 "Last Modified is photoLastModifiedTime or modificationTime, whichever the item has. What "
                 "change it marks is not established. Latitude, Longitude and Altitude are Google's geoData. "
                 "They were equal to its geoDataExif on all 306 items checked, and 86 of them had a location. "
                 "They are empty when Google stores 0 for both. Device Folder is the folder name Google "
                 "stores for a mobile upload. It can match the name of an app, but it does not show which app "
                 "or person made the picture. Media is the file in the same folder that matches the item's "
                 "title and the number in the name of its .json file. Google shortens long names and adds a "
                 "missing extension; such a file is used when only one fits, and otherwise Media is empty. "
                 "Pictures with no .json file, such as edited copies, have only their file name and folder: "
                 "10 in the exports checked. Folder can be a year, a date or an album. An item in an album "
                 "can be in the export twice, and each copy is a row. Upload Device Type can hold one value "
                 "on every row, and Description and App can be empty on every row. Album files, comments and "
                 "memory titles are not read.",
        "paths": ('*/Google Photos/*/*',),
        "output_types": "all",
        "artifact_icon": "photo",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 251 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 62 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 3 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
}

import json
import os
import re
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _json(context, file_found, label):
    """The content of a JSON file, or None, named in the log, when it cannot be read."""
    try:
        with open(file_found, encoding='utf-8') as source:
            return json.load(source)
    except (OSError, ValueError) as error:
        logfunc(f'{label}: {context.get_relative_path(file_found)} not read: {type(error).__name__}')
        return None


def _time(value):
    """The time in a {'timestamp': seconds} value."""
    seconds = (value or {}).get('timestamp')
    return _EPOCH + timedelta(seconds=int(seconds)) if seconds else ''


def _media_path(file_found, title, files):
    """The exported picture or video of an item, or None.

    Items with the same title in a folder are exported as name.jpg(1).json beside name(1).jpg. A long name is
    cut, extension included, and a title with no extension is given one."""
    folder = os.path.dirname(file_found)
    stem = os.path.basename(file_found)[:-len('.json')]
    numbered = re.fullmatch(r'(.*)(\(\d+\))', stem)
    number = numbered[2] if numbered else ''
    name, extension = os.path.splitext(numbered[1] if numbered else '')
    for name in ((f'{name}{number}{extension}',) if numbered else (title, stem)):
        if os.path.join(folder, name) in files:
            return os.path.join(folder, name)
    title_stem, title_extension = os.path.splitext(title)
    near = []
    for path in files:
        name, extension = os.path.splitext(os.path.basename(path))
        if os.path.dirname(path) != folder or extension == '.json' or not name.endswith(number):
            continue
        name = name[:len(name) - len(number)]
        if name == title or (extension == title_extension and len(name) > 40 and title_stem.startswith(name)):
            near.append(path)
    return near[0] if len(near) == 1 else None


@artifact_processor
def takeoutGooglePhotos(context):
    data_list = []
    sources = []
    files = {str(path) for path in context.get_files_found()
             if os.path.isfile(path) and not os.path.basename(path).startswith('.')}
    shown = set()
    for file_found in sorted(files):
        if not file_found.endswith('.json'):
            continue
        item = _json(context, file_found, 'Google Photos')
        if not isinstance(item, dict) or 'photoTakenTime' not in item:
            continue
        sources.append(file_found)
        folder = os.path.dirname(file_found)
        media = _media_path(file_found, item.get('title', ''), files)
        shown.add(media)
        place = item.get('geoData') or {}
        # Google writes 0 for both when an item has no location.
        located = bool(place.get('latitude') or place.get('longitude'))
        upload = (item.get('googlePhotosOrigin') or {}).get('mobileUpload') or {}
        data_list.append((
            _time(item['photoTakenTime']), _time(item.get('creationTime')),
            _time(item.get('photoLastModifiedTime') or item.get('modificationTime')), item.get('title', ''),
            check_in_media(media, os.path.basename(media)) if media else '',
            *((place['latitude'], place['longitude'], place.get('altitude', '')) if located else ('', '', '')),
            item.get('description', ''), (upload.get('deviceFolder') or {}).get('localFolderName', ''),
            upload.get('deviceType', ''), (item.get('appSource') or {}).get('androidPackageName', ''),
            item.get('imageViews', ''), os.path.basename(folder), item.get('url', '')))

    for path in sorted(files - shown):
        if not path.endswith(('.json', '.html')):
            sources.append(path)
            data_list.append(('', '', '', os.path.basename(path), check_in_media(path, os.path.basename(path)),
                              *[''] * 8, os.path.basename(os.path.dirname(path)), ''))

    data_headers = (('Timestamp', 'datetime'), ('Created in Google Photos', 'datetime'), ('Last Modified', 'datetime'),
                    'Title', ('Media', 'media'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
                    ('Altitude', 'number'), 'Description', 'Device Folder', 'Upload Device Type', 'App', ('Views', 'number'),
                    'Folder', 'Link')
    return data_headers, data_list, '\n'.join(sources)
