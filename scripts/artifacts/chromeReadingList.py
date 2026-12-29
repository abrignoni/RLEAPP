__artifacts_v2__ = {
    "chromeReadingList": {
        "name": "Chrome Reading List",
        "description": "Parses Google Chrome reading list from Takeout",
        "author": "@KevinPagano3",
        "creation_date": "2023-08-24",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads Chrome/ReadingList.html and, in newer exports, Chrome/Reading List.html. The four "
                 "Reading List.html files checked held no entries, and no ReadingList.html was available, so "
                 "the layout of an entry and its added time were not seen.",
        "paths": ('*/Chrome/ReadingList.html', '*/Chrome/Reading List.html'),
        "output_types": "standard",
        "artifact_icon": "list",
        "sample_data": {
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    }
}

import bs4

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc


@artifact_processor
def chromeReadingList(context):
    data_list = []
    source_paths = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        source_paths.append(file_found)
        with open(file_found, encoding='utf-8') as fp:
            soup = bs4.BeautifulSoup(fp.read(), 'html.parser')

        for i in soup.find_all('dt'):
            n = i.find_next()
            add_date = n.get('add_date', '')
            add_date = convert_unix_ts_to_utc(add_date) if add_date else ''
            data_list.append((add_date, n.text, n.get('href', '')))

    data_headers = (('Added Timestamp', 'datetime'), 'Title', 'URL')
    return data_headers, data_list, '\n'.join(source_paths)
