__artifacts_v2__ = {
    "instagramDevices": {  # This should match the function name exactly
        "name": "Instagram Archive - Devices",
        "description": "Parses device records (last login time, device ID and user agent) from an Instagram data archive (devices.json)",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-08-30",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "",
        "paths": ('*/device_information/devices.json'),
        "output_types": "standard",  # or ["html", "tsv", "timeline", "lava"]
        "artifact_icon": "brand-instagram",
    }
}

import os
import json

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc

@artifact_processor
def instagramDevices(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = set()
    
    for file_found in files_found:
        file_found = str(file_found)
        
        filename = os.path.basename(file_found)
    
        if filename.startswith('devices.json'):
            source_paths.add(file_found)
            with open(file_found, "rb") as fp:
                deserialized = json.load(fp)
            
            devices = (deserialized['devices_devices'])
            for x in devices:
                if 'Device ID' in x['string_map_data']:
                    deviceid = (x['string_map_data']['Device ID'].get('value', ''))
                else:
                    deviceid = ''
                timestamp = (x['string_map_data']['Last Login'].get('timestamp', ''))
                timestamp = convert_unix_ts_to_utc(timestamp) if timestamp else ''
                useragent = (x['string_map_data']['User Agent'].get('value', ''))
                    
                data_list.append((timestamp, deviceid, useragent, context.get_relative_path(file_found)))
    
    data_headers = (('Last Login Timestamp', 'datetime'), 'Device ID', 'User Agent', 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))