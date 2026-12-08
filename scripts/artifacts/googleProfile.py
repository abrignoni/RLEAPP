__artifacts_v2__ = {
    "googleProfile": {
        "name": "Google Profile",
        "description": "Parses Google profile information from Takeout",
        "author": "@KevinPagano3",
        "creation_date": "2021-08-23",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Google",
        "notes": "Profile Pic is the first ProfilePhoto.jpg found in the folder of the Profile.json or below it; a photo inside a deeper folder that has its own Profile.json belongs to that one instead. A photo outside that folder is not shown, so a Profile.json with no photo in or below its folder has an empty Profile Pic.",
        "paths": ('*/Profile/Profile.json', '*/Profile/ProfilePhoto.jpg'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
    }
}

import json
import os

from scripts.ilapfuncs import artifact_processor, check_in_media
from scripts.record_media import RecordFolders


@artifact_processor
def googleProfile(context):
    data_list = []
    source_paths = []
    files_found = [str(file_found) for file_found in context.get_files_found()]
    photos = [path for path in files_found if os.path.basename(path) == 'ProfilePhoto.jpg']
    folders = RecordFolders(
        [path for path in files_found if os.path.basename(path) == 'Profile.json'])

    for file_found in files_found:
        if os.path.basename(file_found) != 'Profile.json':
            continue
        source_paths.append(file_found)
        photo = folders.pick(photos, file_found, held_only=True)
        photo_ref = check_in_media(photo, 'ProfilePhoto.jpg') if photo else None
        with open(file_found, encoding='utf-8') as f:
            data = json.load(f)

        name = data.get('name', {}).get('formattedName', '')
        display_name = data.get('displayName', '')
        birthday = data.get('birthday', '')
        gender = data.get('gender', {}).get('type', '') if data.get('gender') else ''
        emails = '; '.join(e.get('value', '') for e in data.get('emails', []))
        data_list.append((name, display_name, emails, birthday, gender, photo_ref,
                          context.get_relative_path(file_found)))

    data_headers = ('Name', 'Display Name', 'Email Address(s)', 'Birthday', 'Gender',
                    ('Profile Pic', 'media'), 'Source File')
    return data_headers, data_list, '\n'.join(source_paths)
