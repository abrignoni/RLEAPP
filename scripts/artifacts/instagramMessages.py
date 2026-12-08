__artifacts_v2__ = {
    "instagramMessages": {  # This should match the function name exactly
        "name": "Instagram Archive - Messages",
        "description": "Parses Instagram messages from each thread's message_1.json in an Instagram data archive",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-30",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "Only message_1.json of each thread folder is read; check the folder for "
                 "further message_N.json files. Media is looked up by the path the record names, in the folders from the JSON file up to its archive folder (the one above content, messages or the personal information folder, and above any your_..._activity folder) and no higher. If it is not there, a file elsewhere is used only when it is the one file found with that path and the folder the path starts from holds none of the JSON files this artifact reads. Such a file is not shown to belong to the record's archive.",
        "paths": ('*/messages/inbox/*'),
        "output_types": "standard",  # or ["html", "tsv", "timeline", "lava"]
        "artifact_icon": "brand-instagram",
        "html_columns": ['Media','Reactions'],
    }
}

import os
import json

from scripts.ilapfuncs import artifact_processor, utf8_in_extended_ascii, check_in_media, convert_unix_ts_to_utc
from scripts.html_safe import esc
from scripts.instagram_media import ArchiveMedia

@artifact_processor
def instagramMessages(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = set()
    archive_media = ArchiveMedia(files_found, [
        path for path in files_found if os.path.basename(str(path)).startswith('message_1.json')
        and 'your_facebook_activity' not in str(path).replace('\\', '/')])
    for file_found in files_found:
        file_found = str(file_found)

        filename = os.path.basename(file_found)

        # The Facebook "Download Your Information" export uses the same
        # messages/inbox layout, under your_facebook_activity. Those threads
        # belong to the Facebook Archive module, so skip them here rather than
        # reporting Facebook messages under the Instagram category.
        if 'your_facebook_activity' in file_found.replace('\\', '/'):
            continue

        if filename.startswith('message_1.json'):
            source_paths.add(file_found)

            with open(file_found, "r", encoding="utf-8") as fp:
                deserialized = json.load(fp)
        
            participants = deserialized.get('participants')
            names = ''
            for name in participants:
                names = names + f'{name["name"]}, '
            names = names.strip()[:-1]
            names = utf8_in_extended_ascii(names)[1]
            
            for x in deserialized['messages']:
                agregator_reac = ''
                media_items = []
                share_info = ''
                
                sender_name = x.get('sender_name', '')
                sender_name = utf8_in_extended_ascii(sender_name)[1]
                
                timestamp = x.get('timestamp_ms', '')
                
                share = x.get('share','')
                if share:
                    link = share.get('link','')
                    share_text = share.get('share_text','')
                    share_text = utf8_in_extended_ascii(share_text)[1]
                    content_owner = share.get('original_content_owner', '')
                    content_owner = utf8_in_extended_ascii(content_owner)[1]
                    share_info = f'Shared: {link}'
                    if share_text:
                        share_info = share_info + f'\nShared Text: {share_text}'
                    if content_owner:
                        share_info = share_info + f'\nOriginal Content Owner: {content_owner}'
                    
                
                reactions = x.get('reactions', '')
                if reactions:
                    counter = 0
                    agregator_reac = agregator_reac + ('<table>')
                    for reac in reactions:
                        if counter == 0:
                            agregator_reac = agregator_reac +('<tr>')
                        reaction = reac.get('reaction', '')
                        reaction = utf8_in_extended_ascii(reaction)[1]
                        actor = reac.get('actor', '')
                        actor = utf8_in_extended_ascii(actor)[1]
                            
                        counter = counter + 1
                        agregator_reac = agregator_reac + f'<td>{esc(reaction)}<br>{esc(actor)}</td>'
                        #hacer uno que no tenga html
                        if counter == 2:
                            counter = 0
                            agregator_reac = agregator_reac + ('</tr>')
                    if counter == 1:
                        agregator_reac = agregator_reac + ('</tr>')
                    agregator_reac = agregator_reac + ('</table><br>')
                
                timestamp = convert_unix_ts_to_utc(timestamp) if timestamp else ''
                content = x.get('content', '' )
                content = utf8_in_extended_ascii(content)[1]
                if share_info:
                    content = (content + '\n' + share_info).strip()
                msg_type = x.get('type', '')
                is_unsent = x.get('is_unsent', '')
                
                photos = x.get('photos', '')
                if photos:
                    for pics in photos:
                        uri = pics.get('uri', '')
                        media_path = archive_media.find(uri, file_found) if uri else None
                        if media_path:
                            ref = check_in_media(media_path, os.path.basename(uri))
                            if ref:
                                media_items.append(ref)
                
                videos = x.get('videos', '')
                if videos:
                    for vids in videos:
                        uri = vids.get('uri', '')
                        media_path = archive_media.find(uri, file_found) if uri else None
                        if media_path:
                            ref = check_in_media(media_path, os.path.basename(uri))
                            if ref:
                                media_items.append(ref)
                        
                data_list.append((timestamp, names, sender_name, content, media_items, agregator_reac, is_unsent, msg_type, context.get_relative_path(file_found)))
    
    data_headers = (('Timestamp','datetime'), 'Participants', 'Sender', 'Content', ('Media','media'), 'Reactions', 'Is unsent', 'Type','Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))