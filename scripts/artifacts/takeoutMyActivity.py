__artifacts_v2__ = {
    "takeoutMyActivity": {
        "name": "Google Takeout - My Activity",
        "description": "Lists and attaches MyActivity.html files from Google Takeout for various "
                       "services (e.g., Ads, Chrome, YouTube).",
        "author": "@Jadoo4QFan",
        "creation_date": "2025-07-23",
        "last_update_date": "2026-07-09",
        "requirements": "none",
        "category": "Google",
        "notes": "Each service's MyActivity.html file is attached to the report so the "
                 "original HTML can be opened and reviewed manually from the report; the file "
                 "contents are not parsed into rows. The Service column is taken from the "
                 "folder name under 'My Activity' in the Takeout path.",
        "paths": ('*/My Activity/*/MyActivity.html',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "activity",
    },
    "takeoutMyActivityEntries": {
        "name": "Google Takeout - My Activity Entries",
        "description": "Entries of the My Activity pages in a Google Takeout (searches, sites, app use, installs, "
                       "Maps, Assistant and others): time, service, what was done, link, details, location, "
                       "and voice recordings and images.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "One row per entry of each My Activity/<service>/MyActivity.html page. Each entry shows a "
                 "time and a zone name such as EST. Every export checked used one zone name for all its "
                 "entries, including dates when the other name was in force, so the name is read as a fixed "
                 "offset and is not adjusted for daylight saving. A summer time marked EST is one hour behind "
                 "the local clock. Checked against UTC times in the same exports: for EST, all 89 entries "
                 "that name a voice recording agree within 2 seconds with the UTC time in the file name; for "
                 "EDT, all 108 installs matched by app name to Installs.json agree to the second, most of "
                 "them on winter dates. No UTC record was found to check one of the nine exports. Zone names "
                 "read are UT, UTC, GMT and the US names EST, EDT, CST, CDT, MST, MDT, PST and PDT with the "
                 "offsets of RFC 2822 section 4.3, plus GMT or UTC with an offset. CST is read as US Central, "
                 "although other regions use the same letters. Only EST and EDT were seen. With any other "
                 "zone or date form, Timestamp is left blank and the run log counts it. Special spaces in the "
                 "page text, including in Timestamp (as stored), are shown as plain spaces. Service is the "
                 "folder name and App or Site is the heading of the entry. Activity is its first line and "
                 "Further Text the lines after it, with link addresses in angle brackets; for Gemini Apps it "
                 "includes the reply. The wording of Activity is Google's, and what Google counts under each "
                 "of its action words is not established here. Details holds what the page lists there, such "
                 "as From Google Ads or an IP address. Location is the page's own wording with link addresses "
                 "in angle brackets. It can name the source, such as your device, your places or your past "
                 "activity, so it does not always show where the device was. Latitude and Longitude are the "
                 "point in the first map link, usually the center of the map view. Most pages call it a "
                 "general area. Do not read it as an exact position. Media holds the voice recordings and "
                 "images that an entry names, when the export holds the file: 12 of the 89 recordings and all "
                 "4 images in the exports checked. The images are part of Gemini replies. Media Name and "
                 "Media are empty on every row of an export whose entries name no file. Files beside the "
                 "pages that no entry names are counted in the run log; there were none. Export Folder is the "
                 "folder that holds My Activity. It tells exports apart, and usually holds one value when the "
                 "input has one export. YouTube entries can also appear in Google Takeout - YouTube History. "
                 "Only the HTML form is read, not the JSON form Google also offers.",
        "paths": ('*/My Activity/*/*',),
        "output_types": "standard",
        "multiline_columns": ["Further Text", "Details", "Location", "Media Name"],
        "artifact_icon": "activity",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 5471 rows",
            "mus2019_takeout": "Google Takeout | 290 rows",
            "mvs2020_takeout": "Google Takeout | 1187 rows",
            "mvs2021_takeout": "Google Takeout | 165 rows",
            "mvs2022_takeout": "Google Takeout | 678 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 259 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 265 rows",
            "mvs2026_takeout_personal": "Google Takeout | 484 rows",
            "mvs2026_takeout_work": "Google Takeout | 64 rows",
        },
    },
    "takeoutYoutubeHistory": {
        "name": "Google Takeout - YouTube History",
        "description": "Entries of the YouTube watch history and search history pages in a Google Takeout: time, "
                       "what was watched or searched for, link, channel and details.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "One row per entry of the watch-history.html and search-history.html pages; History says "
                 "which page. The search history page also lists ads that were watched, so a Search history "
                 "row is not always a search. Entries with From Google Ads in Details are marked by Google as "
                 "ads. In the exports checked this was 122 of 177 rows. The same ad was often on both pages: "
                 "without the repeats, 67 of 122 entries. A row does not show that the person chose the video "
                 "or watched it to the end. Each entry shows a time and a zone name such as EST. Every export "
                 "checked used one zone name for all its entries, including dates when the other name was in "
                 "force, so the name is read as a fixed offset and is not adjusted for daylight saving. A "
                 "summer time marked EST is one hour behind the local clock. The YouTube pages checked had no "
                 "summer entries. The rule was checked on the My Activity pages of the same exports. Zone "
                 "names read are UT, UTC, GMT and the US names EST, EDT, CST, CDT, MST, MDT, PST and PDT with "
                 "the offsets of RFC 2822 section 4.3, plus GMT or UTC with an offset. CST is read as US "
                 "Central, although other regions use the same letters. Only EST and EDT were seen. With any "
                 "other zone or date form, Timestamp is left blank and the run log counts it. Special spaces "
                 "in the page text, including in Timestamp (as stored), are shown as plain spaces. Channel is "
                 "filled from a link with /channel/ in its address. Any other link after the first line stays "
                 "in Further Text. Further Text holds the other lines of the entry. A clock time in it, such "
                 "as Watched at, has no date or zone and is left as text. It can differ from Timestamp (as "
                 "stored) by one hour when daylight saving was in force (6 of 108 rows in the exports "
                 "checked). The same event can also appear in Google Takeout - My Activity Entries, under "
                 "YouTube. Export Folder is the folder that holds the YouTube folder. It tells exports apart, "
                 "and usually holds one value when the input has one export. Only the HTML form is read, not "
                 "the JSON form Google also offers.",
        "paths": ('*/YouTube*/history/watch-history.html', '*/YouTube*/history/search-history.html'),
        "output_types": "standard",
        "multiline_columns": ["Further Text", "Details"],
        "artifact_icon": "brand-youtube",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 0 rows",
            "mus2019_takeout": "Google Takeout | 4 rows",
            "mvs2020_takeout": "Google Takeout | 1 row",
            "mvs2021_takeout": "Google Takeout | 8 rows",
            "mvs2022_takeout": "Google Takeout | 31 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 97 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 13 rows",
            "mvs2026_takeout_personal": "Google Takeout | 23 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    }
}

import os
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs, urlparse

import bs4

from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc

# Hours from UTC of the zone names in RFC 2822, section 4.3.
_ZONES = {'UT': 0, 'UTC': 0, 'GMT': 0, 'EDT': -4, 'EST': -5, 'CDT': -5, 'CST': -6, 'MDT': -6, 'MST': -7,
          'PDT': -7, 'PST': -8}
_MONTHS = {name: number for number, name in enumerate(
    ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'), 1)}
_TIME = re.compile(r'(?:(?P<month>[A-Z][a-z]{2})[a-z]* (?P<day>\d{1,2})|(?P<day2>\d{1,2}) (?P<month2>[A-Z][a-z]{2})[a-z]*),? '
                   r'(?P<year>\d{4}), (?P<hour>\d{1,2}):(?P<minute>\d{2}):(?P<second>\d{2})(?: (?P<half>[AP]M))? '
                   r'(?P<zone>[A-Z]+)(?P<offset>[+-]\d{1,2}(?::\d{2})?)?')


def _service_name(file_found):
    # Extract service name from path: .../My Activity/Service Name/MyActivity.html
    path_parts = os.path.normpath(file_found).split(os.sep)
    try:
        my_activity_index = path_parts.index('My Activity')
        return path_parts[my_activity_index + 1]
    except (ValueError, IndexError):
        return 'Unknown'


@artifact_processor
def takeoutMyActivity(context):
    data_list = []
    source_path = ''
    seen = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) != 'MyActivity.html':
            continue
        real_path = os.path.realpath(file_found)
        if real_path in seen:
            continue
        seen.add(real_path)
        source_path = file_found
        service_name = _service_name(file_found)
        media_ref = check_in_media(file_found, f'My Activity - {service_name}')
        data_list.append((service_name, media_ref, context.get_relative_path(file_found)))

    data_headers = ('Service', ('HTML File', 'media'), 'Source File')
    return data_headers, data_list, context.get_relative_path(source_path)


def _clean(text):
    """Text with the no-break and em spaces of the page turned into plain ones."""
    return re.sub(r'[\u00a0\u2003\u202f]', ' ', text).strip()


def _to_utc(match):
    """The UTC time of a _TIME match, or None when its zone is not known or its date is not valid."""
    if match['zone'] not in _ZONES or (match['offset'] and _ZONES[match['zone']]):
        return None
    hour = int(match['hour'])
    if match['half']:
        hour = hour % 12 + (12 if match['half'] == 'PM' else 0)
    hours, _, minutes = (match['offset'] or '+0').partition(':')
    offset = timedelta(hours=abs(int(hours)), minutes=int(minutes or 0))
    offset = -offset if hours.startswith('-') else offset
    try:
        local = datetime(int(match['year']), _MONTHS[match['month'] or match['month2']],
                         int(match['day'] or match['day2']), hour, int(match['minute']), int(match['second']),
                         tzinfo=timezone.utc)
    except (KeyError, ValueError):
        return None
    return local - offset - timedelta(hours=_ZONES[match['zone']])


def _lines(cell):
    """The lines of a cell, as lists of nodes, split at its own line breaks."""
    lines = [[]]
    for node in cell.children:
        if node.name == 'br':
            lines.append([])
        else:
            lines[-1].append(node)
    return lines


def _text(nodes, links=False):
    """The text of some nodes, with the address after each link when asked for."""
    def read(node):
        if not node.name:
            return str(node)
        text = ''.join(read(child) for child in node.children)
        return f'{text} <{node["href"]}>' if links and node.name == 'a' and node.get('href') else text

    return _clean(''.join(read(node) for node in nodes))


def _sections(cell):
    """The captions of an entry (Products, Locations, Details), each with its lines."""
    found = {}
    name = ''
    for line in _lines(cell):
        if line and line[0].name == 'b':
            name = line[0].get_text().strip().rstrip(':')
            line = line[1:]
        text = _text(line, links=True)
        if name and text:
            found.setdefault(name, []).append(text)
    return found


def _entry(outer):
    """One entry of an activity page as a dict, or None when it does not have the expected cells."""
    header = outer.select_one('.header-cell')
    cells = outer.select('.content-cell')
    if len(cells) != 3:
        return None
    lines = _lines(cells[0])
    when = None
    position = len(lines)
    for index, line in enumerate(lines):
        # The time is a line of its own; the reply of a Gemini entry follows it.
        match = _TIME.fullmatch(_clean(str(line[0]))) if line and not line[0].name else None
        if match:
            when, position = match, index
    body = [line for line in lines[1:position] if _text(line)]
    if when:
        body.append(lines[position][1:])
    body.extend(lines[position + 1:])
    first = next((node for node in lines[0] if node.name == 'a'), None)
    media = [tag.get('src', '') for tag in cells[1].find_all('source') + cells[0].find_all('img')]
    return {
        'time': _to_utc(when) if when else None,
        'stored': when.group(0) if when else '',
        'title': _clean(header.get_text()) if header else '',
        'activity': _text(lines[0]),
        'link': first.get('href', '') if first else '',
        'body': body,
        'media': [name for name in media if name and '//' not in name and not name.startswith('data:')],
        'sections': _sections(cells[2]),
    }


def _pages(context, names, label):
    """(path, entry) for every entry of the pages with these names, counting in the log what was not read."""
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) not in names:
            continue
        with open(file_found, encoding='utf-8', errors='backslashreplace') as page:
            soup = bs4.BeautifulSoup(page.read(), 'html.parser')
        entries = [_entry(outer) for outer in soup.select('div.outer-cell')]
        unread = entries.count(None)
        untimed = sum(1 for entry in entries if entry and not entry['time'])
        if not entries or unread or untimed:
            logfunc(f'{label}: {context.get_relative_path(file_found)}: {len(entries)} entries, {unread} not read, '
                    f'{untimed} with no time read')
        for entry in entries:
            if entry:
                yield file_found, entry


def _coordinates(lines):
    """Latitude and longitude of the first map link in these lines."""
    for link in re.findall(r'<(https?://[^>]*)>', '\n'.join(lines)):
        query = parse_qs(urlparse(link).query)
        point = (query.get('center') or query.get('query') or [''])[0]
        if re.fullmatch(r'-?\d+(\.\d+)?,-?\d+(\.\d+)?', point):
            return tuple(float(value) for value in point.split(','))
    return '', ''


@artifact_processor
def takeoutMyActivityEntries(context):
    data_list = []
    sources = []
    beside = {str(path) for path in context.get_files_found()
              if os.path.isfile(path) and not os.path.basename(path).startswith('.')
              and os.path.basename(path) != 'MyActivity.html'}
    linked = set()
    for file_found, entry in _pages(context, ('MyActivity.html',), 'My Activity Entries'):
        if file_found not in sources:
            sources.append(file_found)
        folder = os.path.dirname(file_found)
        media = [path for path in (os.path.join(folder, name) for name in entry['media']) if path in beside]
        linked.update(media)
        location = entry['sections'].get('Locations', [])
        data_list.append((
            entry['time'], entry['stored'], _service_name(file_found), entry['title'], entry['activity'],
            entry['link'], '\n'.join(filter(None, (_text(line, links=True) for line in entry['body']))),
            '\n'.join(entry['sections'].get('Details', [])), '\n'.join(location), *_coordinates(location),
            '\n'.join(entry['media']), [check_in_media(path, os.path.basename(path)) for path in media] or '',
            os.path.dirname(os.path.dirname(context.get_relative_path(folder)))))

    if beside - linked:
        logfunc(f'My Activity Entries: {len(beside - linked)} files beside the pages are not named by any entry')

    data_headers = (('Timestamp', 'datetime'), 'Timestamp (as stored)', 'Service', 'App or Site', 'Activity', 'Link',
                    'Further Text', 'Details', 'Location', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
                    'Media Name', ('Media', 'media'), 'Export Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def takeoutYoutubeHistory(context):
    data_list = []
    sources = []
    kinds = {'watch-history.html': 'Watch history', 'search-history.html': 'Search history'}
    for file_found, entry in _pages(context, kinds, 'YouTube History'):
        if file_found not in sources:
            sources.append(file_found)
        channel = channel_link = ''
        further = []
        for line in entry['body']:
            link = next((node.get('href', '') for node in line if node.name == 'a'), '')
            if not channel_link and '/channel/' in link:
                channel, channel_link = _text(line), link
            else:
                further.append(_text(line, links=True))
        folder = os.path.dirname(os.path.dirname(os.path.dirname(context.get_relative_path(file_found))))
        data_list.append((
            entry['time'], entry['stored'], kinds[os.path.basename(file_found)], entry['activity'], entry['link'],
            channel, channel_link, '\n'.join(filter(None, further)),
            '\n'.join(entry['sections'].get('Details', [])), folder))

    data_headers = (('Timestamp', 'datetime'), 'Timestamp (as stored)', 'History', 'Activity', 'Link', 'Channel',
                    'Channel Link', 'Further Text', 'Details', 'Export Folder')
    return data_headers, data_list, '\n'.join(sources)
