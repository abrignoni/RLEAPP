__artifacts_v2__ = {
    "chrome_omnibox": {
        "name": "Chrome - Omnibox",
        "description": "Parses Google Chrome Omnibox / typed URL value information from Takeout",
        "author": "@stark4n6",
        "creation_date": "2023-08-24",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the Typed Url list of Chrome/Omnibox.json and, in newer exports, Chrome/History.json. "
                 "That list was empty in the four History.json files checked, and no Omnibox.json was "
                 "available, so no entry was seen. Only one file is read, the older name first.",
        "paths": ("*/Chrome/Omnibox.json", "*/Chrome/History.json"),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "chrome_reading_list": {
        "name": "Chrome - Reading List",
        "description": "Parses Google Chrome reading list from Takeout",
        "author": "@stark4n6",
        "creation_date": "2023-08-24",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "Reads Chrome/ReadingList.html and, in newer exports, Chrome/Reading List.html. The four "
                 "Reading List.html files checked held no entries, and no ReadingList.html was available, so "
                 "the layout of an entry and its added time were not seen. Only one file is read, the older "
                 "name first.",
        "paths": ("*/Chrome/ReadingList.html", "*/Chrome/Reading List.html"),
        "output_types": "standard",
        "artifact_icon": "list",
        "sample_data": {
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "chrome_search_engines": {
        "name": "Chrome - Search Engines",
        "description": "Parses Google Chrome Search Engines from Takeout",
        "author": "@stark4n6 & @upintheairsheep",
        "creation_date": "2023-08-17",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the Search Engines list of Chrome/SearchEngines.json and, in newer exports, "
                 "Chrome/Settings.json. The two dates are read as microseconds since 1601-01-01 UTC. A "
                 "stored date of 0 is shown as empty. Only one file is read, the older name first.",
        "paths": ("*/Chrome/SearchEngines.json", "*/Chrome/Settings.json"),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "mvs2021_takeout": "Google Takeout | 7 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 10 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "chrome_bookmarks": {
        "name": "Chrome - Bookmarks",
        "description": "Parses Google Chrome bookmarks from Takeout",
        "author": "@stark4n6",
        "creation_date": "2023-08-21",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "",
        "paths": "*/Chrome/Bookmarks.html",
        "output_types": "standard",
        "artifact_icon": "star",
    },
    "chrome_device_info": {
        "name": "Chrome - Device Info",
        "description": "Parses Google Chrome synced device information from Takeout",
        "author": "@stark4n6",
        "creation_date": "2023-08-24",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "",
        "paths": "*/Chrome/Device Information.json",
        "output_types": "standard",
        "artifact_icon": "device-mobile",
    },
    "chrome_extensions": {
        "name": "Chrome - Extensions",
        "description": "Parses Google Chrome Extensions from Takeout",
        "author": "@stark4n6",
        "creation_date": "2021-08-24",
        "last_update_date": "2026-06-22",
        "requirements": "none",
        "category": "Google",
        "notes": "",
        "paths": "*/Chrome/Extensions.json",
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "tool",
    },
    "chrome_history": {
        "name": "Chrome - History",
        "description": "Parses Google Chrome History from Takeout",
        "author": "@stark4n6",
        "creation_date": "2021-08-20",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads Chrome/BrowserHistory.json and, in newer exports, Chrome/History.json. Two of the "
                 "four History.json files checked had entries, 146 in all. None had a page_transition field, "
                 "so Page Transition is empty for them. They had a page_transition_qualifier field instead, "
                 "which held the same value on every entry and is not reported. The Session list in "
                 "History.json is not read. Only one file is read, the older name first.",
        "paths": ("*/Chrome/BrowserHistory.json", "*/Chrome/History.json"),
        "output_types": "standard",
        "artifact_icon": "brand-chrome",
        "sample_data": {
            "mvs2020_takeout": "Google Takeout | 161 rows",
            "mvs2021_takeout": "Google Takeout | 222 rows",
            "mvs2022_takeout": "Google Takeout | 40 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 143 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 3 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "chrome_os_settings": {
        "name": "Chrome - OS Settings",
        "description": "Preference names with the gender value and birth year stored in each OS "
                       "Priority Preference entry from the Chrome OS Settings.json of a Google "
                       "Takeout.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2023-08-18",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Google",
        "notes": "A priority preference whose value is JSON but not a JSON object, a true/false or number setting for "
                 "example, has neither field and is left out here; Chrome OS Preferences lists every "
                 "preference. User Gender (as stored) projects the decoded preference JSON's gender value without an enum "
                 "interpretation. A missing gender or birth_year reads as an empty value. "
                 "User Birth Year is the stored birth_year value; no event timestamp is inferred. Only the first "
                 "matching OS Settings.json is read. Original artifact contributions: @stark4n6 and @upintheairsheep.",
        "paths": "*/Chrome/OS Settings.json",
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
    },
    "chrome_arc_packages": {
        "name": "Chrome - ARC Packages",
        "description": "Android (ARC) package entries listed for a Chrome OS device, from the "
                       "Chrome OS Settings.json of a Google Takeout, with package name, version, "
                       "last backup time and Android id.",
        "author": "@stark4n6 & @upintheairsheep",
        "creation_date": "2023-08-18",
        "last_update_date": "2026-06-22",
        "requirements": "none",
        "category": "Google",
        "notes": "",
        "paths": "*/Chrome/OS Settings.json",
        "output_types": "standard",
        "artifact_icon": "package",
    },
    "chrome_autofill": {
        "name": "Chrome - Autofill",
        "description": "Parses Google Chrome Autofill value information from Takeout",
        "author": "@stark4n6 & @upintheairsheep",
        "creation_date": "2023-08-18",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the Autofill list of Chrome/Autofill.json and, in newer exports, Chrome/Addresses and "
                 "more.json. The Autofill Profile list, which holds names and addresses, and the Contact Info "
                 "list are not read. Only one file is read, the older name first.",
        "paths": ("*/Chrome/Autofill.json", "*/Chrome/Addresses and more.json"),
        "output_types": "standard",
        "artifact_icon": "pencil-minus",
        "sample_data": {
            "mvs2025_takeout_20241129": "Google Takeout | 7 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
}

import bs4
import datetime
import json
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_in_seconds, get_file_path

@artifact_processor
def chrome_omnibox(context):
    files_found = context.get_files_found()
    data_list = []
    file_found = get_file_path(files_found, 'Omnibox.json') or get_file_path(files_found, 'History.json')

    with open(file_found, encoding = 'utf-8', mode = 'r') as f:
        data = json.loads(f.read())
    
    if 'Typed Url' in data:
        for site in data['Typed Url']:
            visit_ts = site['visits']
            hidden = site['hidden']
            title = site['title']
            url = site['url']
            #count = len(visit_ts)

            for stamp in visit_ts:
                timestamp = datetime.datetime.fromtimestamp((int(stamp)/1000000)-11644473600, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')

                data_list.append((timestamp, title, url, hidden))

    data_headers = (('Visit Timestamp','datetime'),'Title','URL','Hidden')
    return data_headers, data_list, file_found

@artifact_processor    
def chrome_reading_list(context):
    files_found = context.get_files_found()
    data_list = []
    file_found = get_file_path(files_found, 'ReadingList.html') or get_file_path(files_found, 'Reading List.html')

    with open(file_found, encoding='utf-8') as fp:
        soup = bs4.BeautifulSoup(fp.read(), 'html.parser')
        
    dt = soup.find_all('dt')
    
    for i in dt:
        n = i.find_next()
        url = n.get('href','')
        title = n.text
        add_date = n.get('add_date','')
        add_date = datetime.datetime.fromtimestamp(int(add_date)/1000000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
            
        data_list.append((add_date,title,url))
        
    data_headers = (('Added Timestamp','datetime'),'Title','URL')
    return data_headers, data_list, file_found
    
@artifact_processor
def chrome_search_engines(context):
    files_found = context.get_files_found()
    data_list = []
    file_found = get_file_path(files_found, 'SearchEngines.json') or get_file_path(files_found, 'Settings.json')

    with open(file_found, encoding = 'utf-8', mode = 'r') as f:
        data = json.loads(f.read())

    for site in data['Search Engines']:
        sEng_date = site.get('date_created','')
        if sEng_date == 0:
            sEng_date = ''
        else:
            sEng_date = datetime.datetime.fromtimestamp(int(sEng_date)/1000000-11644473600, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')
        sEng_lastModified = site.get('last_modified','')
        if sEng_lastModified == 0:
            sEng_lastModified = ''
        else:
            sEng_lastModified = datetime.datetime.fromtimestamp(int(sEng_lastModified)/1000000-11644473600, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')
        sEng_suggestions_url = site.get('suggestions_url','')
        sEng_favicon_url = site.get('favicon_url','')
        sEng_safeAreplace = site.get('safe_for_autoreplace','')
        sEng_url = site.get('url','')
        sEng_ntpurl = site.get('new_tab_url','')
        sEng_originUrl = site.get('originating_url','')
        sEng_syncGUID = site.get('sync_guid','')
        sEng_shortName = site.get('short_name','')
        sEng_kWord = site.get('keyword','')
        sEng_inputEnc = site.get('input_encodings','')
        sEng_prePopID = site.get('prepopulate_id','')
        sEng_imageurlpostparams = site.get('image_url_post_params','')
        sEng_isActive = site.get('is_active','')
        sEng_imageurl = site.get('image_url','')
        sEng_starterpackID = site.get('starter_pack_id','')

        data_list.append((sEng_date, sEng_lastModified, sEng_shortName, sEng_kWord, sEng_url, sEng_originUrl, sEng_syncGUID, sEng_favicon_url, sEng_suggestions_url, sEng_ntpurl, sEng_inputEnc, sEng_safeAreplace, sEng_prePopID, sEng_imageurlpostparams, sEng_isActive, sEng_imageurl, sEng_starterpackID))

    data_headers = (('Date Created','datetime'),('Date Last Modified','datetime'),'(Short) Name','Keyword','URL Syntax','API URL', 'Sync GUID', 'Favicon URL', 'Suggestions URL', 'New Tab URL', 'Input Encodings', 'Safe Autoreplace?', 'Pre-populate ID', 'Image URL Post Parameters', 'Is Active?', 'Image URL', 'Starter Pack ID')
    return data_headers, data_list, file_found

@artifact_processor
def chrome_bookmarks(context):
    files_found = context.get_files_found()
    data_list = []
    file_found = get_file_path(files_found, 'Bookmarks.html')

    with open(file_found, encoding='utf-8') as fp:
        soup = bs4.BeautifulSoup(fp.read(), 'html.parser')
        
    dt = soup.find_all('dt')
    
    add_date = ''
    last_modified = ''
    title = ''
    url = ''
    folder_name = ''
    
    for i in dt:
        n = i.find_next()
        if n.name == 'h3':
            folder_name = n.text
            title = n.text
            add_date = n.get('add_date','')
            if add_date == '0' or len(add_date) == 0:
                add_date = ''
            else:
                if len(add_date) == 13:
                    add_date = datetime.datetime.fromtimestamp(int(add_date)/1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')  
                else:
                    add_date = datetime.datetime.fromtimestamp((int(add_date)/1000000)-11644473600, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
            
            last_modified = n.get('last_modified','')
            if last_modified == '0' or len(last_modified) == 0:
                last_modified = ''
            else:    
                last_modified = datetime.datetime.fromtimestamp(convert_unix_ts_in_seconds(last_modified), datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
            
            data_list.append((add_date,last_modified,title,'',''))
            add_date = ''
            last_modified = ''
            title = ''
            continue
        else:
            url = n.get('href','')
            title = n.text
            add_date = n.get('add_date','')
            if len(add_date) == 13:
                add_date = datetime.datetime.fromtimestamp(int(add_date)/1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')  
            else:
                add_date = datetime.datetime.fromtimestamp((int(add_date)/1000000)-11644473600, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
            last_modified = n.get('last_modified','')
            if last_modified == '0' or len(last_modified) == 0:
                last_modified = ''
            else:    
                last_modified = datetime.datetime.fromtimestamp(convert_unix_ts_in_seconds(last_modified), datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')  
            
            data_list.append((add_date,last_modified,title,url,folder_name))

    data_headers = (('Added Timestamp','datetime'),('Last Modified','datetime'),'Title','URL','Parent Folder Name')
    return data_headers, data_list, file_found

@artifact_processor
def chrome_device_info(context):
    files_found = context.get_files_found()
    data_list = []
    file_found = get_file_path(files_found, 'Device Information.json')

    with open(file_found, encoding = 'utf-8', mode = 'r') as f:
        data = json.loads(f.read())

    if 'Device Info' in data:
        for device in data['Device Info']:
            last_updated_timestamp = device.get('last_updated_timestamp','')
            if last_updated_timestamp:
                last_updated_timestamp = datetime.datetime.fromtimestamp(int(last_updated_timestamp)/1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
            
            manufacturer = device.get('manufacturer','')
            model = device.get('model','')
            client_name = device.get('client_name','')
            os_type = device.get('os_type','')[8:]
            device_type = device.get('device_type','')[5:]
            chrome_version = device.get('chrome_version','')
            sync_user_agent = device.get('sync_user_agent','')
            signin_scoped_device_id = device.get('signin_scoped_device_id','')
            
            data_list.append((last_updated_timestamp,manufacturer,model,client_name,os_type,device_type,chrome_version,sync_user_agent,signin_scoped_device_id))

    data_headers = (('Last Updated Timestamp','datetime'),'Manufacturer','Model','Client Name','OS Type','Device Type','Chrome Version','User Agent','Device ID')
    return data_headers, data_list, file_found

@artifact_processor
def chrome_extensions(context):
    files_found = context.get_files_found()
    data_list = []
    file_found = get_file_path(files_found, 'Extensions.json')

    with open(file_found, encoding = 'utf-8', mode = 'r') as f:
        data = json.loads(f.read())

    for site in data['Extensions']:
        ext_name = site.get('name','')
        ext_version = site.get('version','')
        ext_ID = site.get('id','')
        ext_enabled = site.get('enabled','')
        incoginito_enabled = site.get('incognito_enabled','')
        remote_install = site.get('remote_install','')
           
        data_list.append((ext_name, ext_version, ext_ID, ext_enabled, incoginito_enabled, remote_install))

    data_headers = ('Name','Version','ID','Enabled','Incognito Enabled','Remote Install')
    return data_headers, data_list, file_found
    
@artifact_processor
def chrome_history(context):
    files_found = context.get_files_found()
    data_list = []
    file_found = get_file_path(files_found, 'BrowserHistory.json') or get_file_path(files_found, 'History.json')

    with open(file_found, encoding = 'utf-8', mode = 'r') as f:
        data = json.loads(f.read())

    url = ''
    title = ''
    timestamp = ''
    page_transition = ''

    for site in data['Browser History']:
        url = site['url']
        title = site['title']
        timestamp = datetime.datetime.fromtimestamp(int(site['time_usec'])/1000000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')
        page_transition = site.get('page_transition','')

        data_list.append((timestamp, title, url, page_transition))

    data_headers = (('Timestamp','datetime'),'Webpage Title','URL','Page Transition')
    return data_headers, data_list, file_found
    
@artifact_processor
def chrome_arc_packages(context):
    files_found = context.get_files_found()
    data_list = []
    file_found = get_file_path(files_found, 'OS Settings.json')

    with open(file_found, encoding = 'utf-8', mode = 'r') as f:
        data = json.loads(f.read())

    for package in data['Arc Package']:
        chromeARC_lastBack = package['last_backup_time']
        if chromeARC_lastBack == 0:
            chromeARC_lastBack = ''
        else:
            chromeARC_lastBack = datetime.datetime.fromtimestamp(int(chromeARC_lastBack)/1000000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')
        chromeARC_name = package.get('package_name','')
        chromeARC_ver = package.get('package_version','')
        chromeARC_bkID = package.get('last_backup_android_id','')

        data_list.append((chromeARC_lastBack, chromeARC_name, chromeARC_ver, chromeARC_bkID))

    data_headers = (('Last Backed Up Timestamp','datetime'),'Package Name','Package Version','Last Backup Android ID')
    return data_headers, data_list, file_found
        
@artifact_processor
def chrome_os_settings(context):
    files_found = context.get_files_found()
    data_list = []
    file_found = get_file_path(files_found, 'OS Settings.json')
    
    with open(file_found, encoding = 'utf-8', mode = 'r') as f:
        data = json.loads(f.read())
    
    for pref in data.get('OS Priority Preference', []):
        pref_name = pref['preference']['name']
        pref_value = pref['preference']['value']
        preference_value = json.loads(pref_value)
        if not isinstance(preference_value, dict):
            continue
        gender = preference_value.get('gender')
        birth_year = preference_value.get('birth_year')

        data_list.append((pref_name,gender,birth_year))

    data_headers = ('Preference Name','User Gender (as stored)','User Birth Year')
    return data_headers, data_list, file_found
    
@artifact_processor
def chrome_autofill(context):
    files_found = context.get_files_found()
    data_list = []
    file_found = get_file_path(files_found, 'Autofill.json') or get_file_path(files_found, 'Addresses and more.json')

    with open(file_found, encoding = 'utf-8', mode = 'r') as f:
        data = json.loads(f.read())

    if 'Autofill' in data:
        for site in data['Autofill']:
            chromeautofill_name = site['name']
            chromeautofill_value = site['value']
            chromeautofill_usage = site['usage_timestamp']

            for stamp in chromeautofill_usage:
                timestamp = datetime.datetime.fromtimestamp((int(stamp)/1000000)-11644473600, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
                data_list.append((timestamp, chromeautofill_name, chromeautofill_value))

    data_headers = (('Usage Timestamp','datetime'),'Field Type', 'Typed Value')
    return data_headers, data_list, file_found
