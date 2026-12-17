__artifacts_v2__ = {
    "takeoutAccessLogActivities": {
        "name": "Google Access Log Activities",
        "description": "Rows of the Takeout Access Log Activity file whose name begins 'Activities - A list of Google services accessed by'.",
        "author": "@KevinPagano3, @AlexisBrignoni, Codex",
        "creation_date": "2021-09-25",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Google",
        "notes": "Timestamp holds a UTC value only where the stored text states Z, an offset or UTC; "
                 "Timestamp (as stored) holds the text as stored.",
        "paths": ('*/Access Log Activity/Activities*.csv',),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "takeoutAccessLogDevices": {
        "name": "Google Access Log Devices",
        "description": "Rows of the Takeout Access Log Activity file whose name begins 'Devices - A list of devices'.",
        "author": "@KevinPagano3, @AlexisBrignoni, Codex",
        "creation_date": "2021-09-25",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Google",
        "notes": "Each time column holds a UTC value only where the stored text states Z, an "
                 "offset or UTC; the matching (as stored) column holds the text as stored. Old-format last country and activity time are read after their labels in "
                 "the free-text field. First Activity and Device Last Location Timestamp are "
                 "blank for that layout. A zone-less or unparseable timestamp leaves its time column blank.",
        "paths": ('*/Access Log Activity/Devices*.csv',),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
    }
}

import csv
import os
import re
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, ipgen


def _iso_to_utc(value):
    """Return (UTC datetime or None, stored text) for an ISO 8601 value.

    The datetime is set only when the text states Z, an offset or a UTC suffix; zone-less or
    unparseable text leaves it None and appears only in the stored column."""
    if not value:
        return None, '' if value is None else value
    stored = value if isinstance(value, str) else str(value)
    text = stored.strip()
    if text.endswith(' UTC'):
        text = text[:-4].rstrip() + '+00:00'
    try:
        dt = datetime.fromisoformat(text.replace('Z', '+00:00'))
    except ValueError:
        return None, stored
    return (None if dt.tzinfo is None else dt.astimezone(timezone.utc)), stored


def _expand(headers, rows, time_indexes, order):
    """Reorder columns and split each time column into a datetime column and its stored text."""
    out_headers = []
    for i in order:
        if i in time_indexes:
            out_headers.extend(((headers[i], 'datetime'), f'{headers[i]} (as stored)'))
        else:
            out_headers.append(headers[i])
    out_rows = []
    for row in rows:
        out = []
        for i in order:
            if i in time_indexes:
                out.extend(row[i])
            else:
                out.append(row[i])
        out_rows.append(tuple(out))
    return tuple(out_headers), out_rows


@artifact_processor
def takeoutAccessLogActivities(context):
    data_list = []
    ip_list = []
    source_path = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found).startswith('Activities - A list of Google services accessed by'):
            continue
        source_path = file_found
        with open(file_found, encoding='utf-8') as f:
            reader = csv.reader(f, delimiter=',')
            header_row = next(reader, [])
            is_new = 'Referer Product Name' in header_row   # was a no-op 'flag == True' in the original
            for item in reader:
                if len(item) < (16 if is_new else 13):
                    continue
                if is_new:
                    referer_product, referer_sub = item[11], item[12]
                    activity_type, gmail_channel, android_webview = item[13], item[14], item[15]
                else:
                    referer_product = referer_sub = android_webview = ''
                    activity_type, gmail_channel = item[11], item[12]
                data_list.append((*_iso_to_utc(item[1]), item[2], item[3], item[4], item[5], item[6],
                                  item[7], item[8], item[9], item[10], referer_product, referer_sub,
                                  activity_type, gmail_channel, android_webview, item[0]))
                if item[2]:
                    ip_list.append((item[2], 'Google Access Log Activities',
                                    'Takeout_Ipaddress_logins', '', None))

    if ip_list:
        ipgen(context.get_report_folder(), ip_list)

    data_headers = (('Timestamp', 'datetime'), 'Timestamp (as stored)', 'IP Address', 'Proxied Host IP Address',
                    'Is Non-routable IP Address', 'Activity Country', 'Activity Region',
                    'Activity City', 'User Agent String', 'Product Name', 'Sub-Product Name',
                    'Referer Product Name', 'Referer Sub-Product Name', 'Activity Type',
                    'Gmail Access Channel', 'Android Webview Package Name', 'GAIA ID')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def takeoutAccessLogDevices(context):
    data_list = []
    source_path = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found).startswith('Devices - A list of devices'):
            continue
        source_path = file_found
        with open(file_found, encoding='utf-8') as f:
            reader = csv.reader(f, delimiter=',')
            header_row = next(reader, [])
            is_new = 'Country' in header_row   # was a no-op 'flag == True' in the original
            for item in reader:
                if len(item) < 9:
                    continue
                if is_new:
                    data_list.append((_iso_to_utc(item[7]), _iso_to_utc(item[8]), item[1], item[2],
                                      item[3], item[4], '', item[5], _iso_to_utc(item[6]), item[0]))
                else:
                    last_loc = item[7]
                    country = re.search(r'Country ISO:\s*([^\s,;]+)', last_loc)
                    activity = re.search(r'Last Activity Time:\s*(.*?)(?=\n|\s+[A-Za-z ]+:|$)', last_loc)
                    last_country = country.group(1).strip() if country else ''
                    last_activity = activity.group(1).strip() if activity else ''
                    data_list.append(((None, ''), _iso_to_utc(last_activity), item[0], item[1], item[5],
                                      item[3], item[4], last_country, (None, ''), item[8]))

    data_headers = ('First Activity Timestamp', 'Last Activity Timestamp',
                    'Device Type', 'Device Brand', 'Device Model', 'Device OS', 'OS Version',
                    'Device Last Country', 'Device Last Location Timestamp', 'GAIA ID')
    order = [1, 0, 8] + [i for i in range(len(data_headers)) if i not in [0, 1, 8]]
    data_headers, data_list = _expand(data_headers, data_list, {0, 1, 8}, order)
    return data_headers, data_list, context.get_relative_path(source_path)
