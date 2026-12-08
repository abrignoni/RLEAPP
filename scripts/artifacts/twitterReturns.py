__artifacts_v2__ = {
    "tweets": {
        "name": "Tweets",
        "description": "Tweets from the tweets file of a Twitter return, with time, text, the "
                       "first matched file in the tweets media folder whose name contains the tweet "
                       "id (one file per row, even when more exist), tweet id, edit info, the "
                       "retweeted value as stored and entities.",
        "author": "@AlexisBrignoni",
        "creation_date": "2025-06-23",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "X (Twitter, Grok)",
        "notes": "",
        "paths": ('*/*_tweets_media/*.*','*/*-tweets*.txt',),
        "output_types": "standard",
        "artifact_icon": "brand-twitter",
    },
    "deltweets": {
        "name": "Deleted Tweets",
        "description": "Deleted tweets from the deleted-tweets file of a Twitter return, with "
                       "time, text, the first matched file in the deleted tweets media folder whose "
                       "name contains the tweet id (one file per row, even when more exist), tweet "
                       "id, edit info, the retweeted value as stored and entities.",
        "author": "@AlexisBrignoni",
        "creation_date": "2025-06-24",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "X (Twitter, Grok)",
        "notes": "",
        "paths": ('*/*_deleted_tweets_media/*.*','*/*deleted-tweets*.txt',),
        "output_types": "standard",
        "artifact_icon": "brand-twitter",
    },
    "dmtwitter": {
        "name": "Twitter DMs",
        "description": "Direct messages from the direct-messages file of a Twitter return, with "
                       "time, sender and recipient ids, text, conversation id, media URLs and "
                       "reactions.",
        "author": "@AlexisBrignoni",
        "creation_date": "2025-06-25",
        "last_update_date": "2025-06-25",
        "requirements": "none",
        "category": "X (Twitter, Grok)",
        "notes": "",
        "paths": ('*/*_direct_messages_media/*.*','*/*direct-messages*.txt',),
        "output_types": "standard",
        "artifact_icon": "brand-twitter",
    },
    "deleteddmtwitter": {
        "name": "Deleted Twitter DMs",
        "description": "Deleted direct messages from the deleted-direct-messages file of a "
                       "Twitter return, with time, sender and recipient ids, text, the first "
                       "matched file in the deleted direct messages media folder whose name "
                       "contains the message id (one file per row, even when more exist), "
                       "conversation id, media URLs and reactions.",
        "author": "@AlexisBrignoni",
        "creation_date": "2025-07-01",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "X (Twitter, Grok)",
        "notes": "",
        "paths": ('*/*_deleted_direct_messages_media/*.*','*/*-deleted-direct-messages*.txt',),
        "output_types": "standard",
        "artifact_icon": "brand-twitter",
    },
    "blocktwitter": {
        "name": "Blocked Twitter",
        "description": "Accounts listed in the block file of a Twitter return, with the account "
                       "id and user link.",
        "author": "@AlexisBrignoni",
        "creation_date": "2025-07-02",
        "last_update_date": "2025-07-02",
        "requirements": "none",
        "category": "X (Twitter, Grok)",
        "notes": "",
        "paths": ('*/*-block*.txt',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "brand-twitter",
    }
}

    
import os
from datetime import datetime, timezone
import json
from pathlib import Path

from scripts.ilapfuncs import artifact_processor, check_in_media

def _media_for(files_found, ident, folder_suffix):
    """Return the first matched file in a media folder whose name contains ident.

    Only the file name is tested, never the folders above it.
    """
    if not ident:
        return ''
    ident = str(ident)
    for candidate in files_found:
        candidate = str(candidate)
        media_path = Path(candidate)
        if media_path.name.startswith('.') or not os.path.isfile(candidate):
            continue
        folder = media_path.parent.name
        if not folder.endswith(folder_suffix):
            continue
        if folder_suffix == '_tweets_media' and folder.endswith('_deleted_tweets_media'):
            continue
        if ident in media_path.name:
            return check_in_media(candidate, media_path.name)
    return ''


def load_json_from_signed_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    # Find where the actual JSON starts
    json_start_index = 0
    for i, line in enumerate(lines):
        if line.strip() == '':
            # Blank line separates headers from the message
            json_start_index = i + 1
            break
        
    # Now join the lines that contain the JSON body
    json_lines = []
    for line in lines[json_start_index:]:
        if line.startswith("-----BEGIN PGP SIGNATURE-----"):
            break  # Stop at the start of the PGP signature block
        json_lines.append(line)
        
    json_str = ''.join(json_lines)
    return json.loads(json_str)

@artifact_processor
def tweets(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = set()
    
    for file_found in files_found:
        file_found = str(file_found)
        
        filename = os.path.basename(file_found)
        
        if '-' in filename:
            lastpart = filename.split('-')[1]
        else:
            lastpart = ''
        
        if filename.startswith('.'):
            pass
            
        elif lastpart.startswith('tweets'):
            source_paths.add(file_found)
            #logfunc(file_found)
            filenametweets = file_found
            data = load_json_from_signed_file(filenametweets)
            
            for items in data:
            
                timestamp = (items['tweet'].get('created_at'))
                
                dt = datetime.strptime(timestamp, "%a %b %d %H:%M:%S %z %Y")
                dt_utc = dt.astimezone(timezone.utc)
                timestamp = dt_utc
                
                idstr = (items['tweet'].get('id_str'))
                fulltext = (items['tweet'].get('full_text'))
                #source = (items['tweet'].get('source'))
                tweetid = (items['tweet'].get('id'))
                
                initial = str((items['tweet']['edit_info']['initial']))
                retweeted = (items['tweet'].get('retweeted'))
                
                entities = (items['tweet'].get('entities'))
            
                media_item = _media_for(files_found, idstr, '_tweets_media')
                
                data_list.append((timestamp, idstr, fulltext, media_item, tweetid,
                                    initial, retweeted, entities, filename))
            
    data_headers = (('Timestamp', 'datetime'), 'ID Str', 'Full Text', ('Image', 'media'),
                'Tweet ID', 'Edit Info Initial', 'Retweeted', 'Entities', 'File Source')
    
    return data_headers, data_list, '\n'.join(sorted(source_paths))

@artifact_processor
def deltweets(context):
    files_found = context.get_files_found()
    #artifact_info = inspect.stack()[0]
    data_list = []
    source_paths = set()
    
    for file_found in files_found:
        file_found = str(file_found)
        
        filename = os.path.basename(file_found)
        
        if '-' in filename:
            lastpart = filename.split('-',1)[1]
        else:
            lastpart = ''
            
        if filename.startswith('.'):
            pass
            
        elif lastpart.startswith('deleted-tweets'):
            source_paths.add(file_found)
            #logfunc(file_found)
            filenametweets = file_found
            data = load_json_from_signed_file(filenametweets)
            
            for items in data:
                
                timestamp = (items['tweet'].get('created_at'))
                
                dt = datetime.strptime(timestamp, "%a %b %d %H:%M:%S %z %Y")
                dt_utc = dt.astimezone(timezone.utc)
                timestamp = dt_utc
                
                idstr = (items['tweet'].get('id_str'))
                fulltext = (items['tweet'].get('full_text'))
                #source = (items['tweet'].get('source'))
                tweetid = (items['tweet'].get('id'))
                
                initial = str((items['tweet']['edit_info']['initial']))
                retweeted = (items['tweet'].get('retweeted'))
                
                entities = (items['tweet'].get('entities'))
                
                media_item = _media_for(files_found, idstr, '_deleted_tweets_media')

                data_list.append((timestamp, idstr, fulltext, media_item, tweetid,
                                    initial, retweeted, entities, filename))
                
    data_headers = (('Timestamp', 'datetime'), 'ID Str', 'Full Text', ('Image', 'media'),
                'Tweet ID', 'Edit Info Initial', 'Retweeted', 'Entities', 'File Source')
    
    return data_headers, data_list, '\n'.join(sorted(source_paths))

    
@artifact_processor
def dmtwitter(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = set()

    for file_found in files_found:
        file_found = str(file_found)

        filename = os.path.basename(file_found)

        if '-' in filename:
            lastpart = filename.split('-',1)[1]
        else:
            lastpart = ''

        if filename.startswith('.'):
            pass

        elif lastpart.startswith('direct-messages'):
            source_paths.add(file_found)
            #logfunc(file_found)
            filenametweets = file_found
            data = load_json_from_signed_file(filenametweets)

            for items in data:
                convid = items['dmConversation']['conversationId']
                messages = items['dmConversation']['messages']
                #senderid = items['dmConversation']['messages']['messageCreate']['senderId']
                
                
                for message in messages:
                    senderid = message['messageCreate']['senderId']
                    recipientid = message['messageCreate']['recipientId']
                    text = message['messageCreate']['text']
                    timestamp = message['messageCreate']['createdAt']
                    timestamp = datetime.strptime(timestamp, '%Y-%m-%dT%H:%M:%S.%fZ').replace(tzinfo=timezone.utc)
                    mediaurls = message['messageCreate']['mediaUrls']
                    reactions = message['messageCreate']['reactions']
                    data_list.append((timestamp,senderid,recipientid,text,convid,mediaurls,reactions,filename))

    data_headers = (('Timestamp', 'datetime'),'Sender ID','Recipient ID','Text','Conversation ID','Media URLs','Reactions','File Source')

    return data_headers, data_list, '\n'.join(sorted(source_paths))

@artifact_processor
def deleteddmtwitter(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = set()
    
    for file_found in files_found:
        file_found = str(file_found)
        
        filename = os.path.basename(file_found)
        
        if '-' in filename:
            lastpart = filename.split('-',1)[1]
        else:
            lastpart = ''
            
        if filename.startswith('.'):
            pass
            
        elif lastpart.startswith('deleted-direct-messages'):
            source_paths.add(file_found)
            #logfunc(file_found)
            filenametweets = file_found
            data = load_json_from_signed_file(filenametweets)
            
            for items in data:
                convid = items['dmConversation']['conversationId']
                messages = items['dmConversation']['messages']
                #senderid = items['dmConversation']['messages']['messageCreate']['senderId']
                
                
                for message in messages:
                    idstr = message['messageCreate']['id']
                    senderid = message['messageCreate']['senderId']
                    recipientid = message['messageCreate']['recipientId']
                    text = message['messageCreate']['text']
                    timestamp = message['messageCreate']['createdAt']
                    timestamp = datetime.strptime(timestamp, '%Y-%m-%dT%H:%M:%S.%fZ').replace(tzinfo=timezone.utc)
                    mediaurls = message['messageCreate']['mediaUrls']
                    reactions = message['messageCreate']['reactions']
                    
                    media_item = _media_for(files_found, idstr, '_deleted_direct_messages_media')

                    data_list.append((timestamp,senderid,recipientid,text,media_item,convid,mediaurls,reactions,filename))
                    
    data_headers = (('Timestamp', 'datetime'),'Sender ID','Recipient ID','Text',('Image', 'media'),'Conversation ID','Media URLs','Reactions','File Source')
    
    return data_headers, data_list, '\n'.join(sorted(source_paths))

@artifact_processor
def blocktwitter(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = set()
    
    for file_found in files_found:
        file_found = str(file_found)
        
        filename = os.path.basename(file_found)
        
        if '-' in filename:
            lastpart = filename.split('-',1)[1]
        else:
            lastpart = ''
            
        if filename.startswith('.'):
            pass
            
        elif lastpart.startswith('block'):
            source_paths.add(file_found)
            #logfunc(file_found)
            filenametweets = file_found
            data = load_json_from_signed_file(filenametweets)
            
            for items in data:
                accountid = items['blocking']['accountId']
                userlink = items['blocking']['userLink']
                
                data_list.append((accountid,userlink,filename))
    
    data_headers = ('Account ID','User Link','File Source')
    
    return data_headers, data_list, '\n'.join(sorted(source_paths))
