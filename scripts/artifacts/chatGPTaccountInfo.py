__artifacts_v2__ = {
    "chatGPTaccountInfo": {
        "name": "ChatGPT User Information",
        "description": "Account information for the ChatGPT user (user ID, email "
                       "address, ChatGPT Plus status and phone number), parsed from "
                       "the user.json file of a ChatGPT data export.",
        "author": "@upintheairsheep2",
        "creation_date": "2023-08-02",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "OpenAI (ChatGPT)",
        "notes": "A Discord data package also holds a file named user.json. A row is written only when the "
                 "object has the id and email fields and at least one of chatgpt_plus_user, phone_number and "
                 "birth_year. This is a test of field names, not proof that the file came from ChatGPT. No "
                 "ChatGPT export was available to test it on. A user.json that holds no such object is "
                 "skipped and named in the run log.",
        "paths": ('*/user.json',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "mvs2024_discord": "Discord data package | 0 rows",
        },
    }
}

import json
import os

from scripts.ilapfuncs import artifact_processor, logfunc


def _is_chatgpt_account(account):
    return (isinstance(account, dict) and 'id' in account and 'email' in account
            and any(key in account for key in ('chatgpt_plus_user', 'phone_number', 'birth_year')))


@artifact_processor
def chatGPTaccountInfo(context):
    data_list = []
    source_path = ''
    parsed = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) != 'user.json':
            continue
        real_path = os.path.realpath(file_found)
        if real_path in parsed:
            continue
        parsed.add(real_path)
        with open(file_found, encoding='utf-8', mode='r') as f:
            data = json.load(f)

        # user.json holds a single JSON object; accept a list of them too.
        accounts = data if isinstance(data, list) else [data]
        accounts = [account for account in accounts if _is_chatgpt_account(account)]
        if not accounts:
            logfunc(f'ChatGPT User Information: {context.get_relative_path(file_found)} '
                    'does not have the fields of a ChatGPT account, skipped')
            continue
        source_path = file_found
        for account in accounts:
            data_list.append((
                account.get('id', ''),
                account.get('email', ''),
                account.get('chatgpt_plus_user', ''),
                account.get('phone_number', ''),
            ))

    data_headers = (
        'User ID',
        'User Email Address',
        'Does this user use ChatGPT Plus?',
        ('User Phone Number', 'phonenumber'),
    )
    return data_headers, data_list, context.get_relative_path(source_path)
