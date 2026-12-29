__artifacts_v2__ = {
    "googleFitLocations": {
        "name": "Google Fit - Locations",
        "description": "Location points in the Google Fit data of a Google Takeout: time, coordinates, accuracy, "
                       "altitude and the app or device named as the source.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the location.sample files of Fit/All Data. The four values of a point are read as "
                 "latitude, longitude, accuracy in meters and altitude in meters, the order Google's Fit "
                 "documentation gives for this type. Times are stored as Unix nanoseconds. The same point is "
                 "often in several files; points with the same time and coordinates are shown once. Source is "
                 "the app or device named with the point, without the stream type and data type in front of "
                 "it. When the point names none, it is the name of the stream. An app named there can have "
                 "passed on data from another device. It can hold one value on every row. The .tcx files in "
                 "Fit/Activities are not read: 53,158 of the 53,179 position times in them were already in "
                 "this data in the two exports checked. Export Folder is the folder that holds the Fit "
                 "folder. It tells exports apart, and usually holds one value when the input has one export.",
        "paths": ('*/Fit/All Data/*location.sample*.json',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 50153 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 4070 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "googleFitSessions": {
        "name": "Google Fit - Sessions",
        "description": "Activity and sleep sessions in the Google Fit data of a Google Takeout: start, end, "
                       "activity, distance, steps and calories.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "One row per file of Fit/All Sessions. Times are stored in UTC. Activity and Duration are as "
                 "stored. Distance, Steps, Calories and Active Minutes are the totals in the file and are "
                 "empty when it has none. The segments, speed and heart minutes in the file are not reported. "
                 "The session can come from another app that writes to Google Fit; the file does not name it. "
                 "Activity outside a session is in Google Fit - Detected Activity. A sleep session shows what "
                 "was recorded, not that the person was asleep. Export Folder is the folder that holds the "
                 "Fit folder. It tells exports apart, and usually holds one value when the input has one "
                 "export.",
        "paths": ('*/Fit/All Sessions/*.json',),
        "output_types": "standard",
        "artifact_icon": "run",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 452 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 8 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "googleFitActivities": {
        "name": "Google Fit - Detected Activity",
        "description": "Activity periods in the Google Fit data of a Google Takeout, such as walking, still or in a "
                       "vehicle, each with its start and end time.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the merge_activity_segments stream of Fit/All Data, Google's merged stream of "
                 "activity from different sources. Times are stored as Unix nanoseconds. Activity Code is the "
                 "stored number and Activity is its name in Google's list of Fit activity types. A code that "
                 "is not in that list has no name here. In the two exports checked, about two thirds of the "
                 "3,290 periods overlap no session. The activity is what an app or device detected or "
                 "recorded, not proof of what the person did. In a vehicle does not mean driving. Source is "
                 "the app or device named with the point, without the stream type and data type in front of "
                 "it. When the point names none, it is the name of the stream. An app named there can have "
                 "passed on data from another device. It can hold one value on every row. Export Folder is "
                 "the folder that holds the Fit folder. It tells exports apart, and usually holds one value "
                 "when the input has one export.",
        "paths": ('*/Fit/All Data/*activity.segment*.json',),
        "output_types": "standard",
        "artifact_icon": "car",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 3246 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 44 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "googleFitSteps": {
        "name": "Google Fit - Steps",
        "description": "Step counts in the Google Fit data of a Google Takeout, each with its start and end "
                       "time and source.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the merge_step_deltas stream of Fit/All Data, Google's merged stream of step counts "
                 "from different sources. In the two exports checked, every step interval whose start time is "
                 "not in that stream overlaps one that is. The other streams are not reported. Totals can "
                 "differ slightly from those the Google Fit app shows. Times are stored as Unix nanoseconds. "
                 "Source is the app or device named with the point, without the stream type and data type in "
                 "front of it. When the point names none, it is the name of the stream. An app named there "
                 "can have passed on data from another device. It can hold one value on every row. Export "
                 "Folder is the folder that holds the Fit folder. It tells exports apart, and usually holds "
                 "one value when the input has one export.",
        "paths": ('*/Fit/All Data/*step_count.delta*.json',),
        "output_types": "standard",
        "artifact_icon": "shoe",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 56347 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 814 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "googleFitHeartRate": {
        "name": "Google Fit - Heart Rate",
        "description": "Heart rate readings in the Google Fit data of a Google Takeout, each with its time and "
                       "source.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the merge_heart_rate_bpm stream of Fit/All Data, Google's merged stream of heart rate "
                 "from different sources. In the one export that had heart rate, 398,660 of 398,671 raw "
                 "readings are in that stream with the same value, at the end time of the raw reading. A raw "
                 "reading can cover an interval, and Timestamp is then its end. Resting heart rate values are "
                 "in separate streams and are not reported. Neither are the sleep segments, oxygen "
                 "saturation, distance and speed streams of Fit/All Data. Times are stored as Unix "
                 "nanoseconds. Source is the app or device named with the point, without the stream type and "
                 "data type in front of it. When the point names none, it is the name of the stream. An app "
                 "named there can have passed on data from another device. It can hold one value on every "
                 "row. Export Folder is the folder that holds the Fit folder. It tells exports apart, and "
                 "usually holds one value when the input has one export.",
        "paths": ('*/Fit/All Data/*heart_rate.bpm*.json',),
        "output_types": "standard",
        "artifact_icon": "heartbeat",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 409719 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "fitbitLocations": {
        "name": "Google Health (Fitbit) - Locations",
        "description": "GPS points in the Fitbit data of a Google Takeout: time, coordinates and altitude.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the gps_location CSV files. Times are stored in UTC. Altitude is in meters above or "
                 "below sea level, as the gps_location_readme.txt file of the export states. Export Folder is "
                 "the folder that holds the Fitbit folder. It tells exports apart, and usually holds one "
                 "value when the input has one export.",
        "paths": ('*/Fitbit/*/gps_location_*.csv',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 0 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 3792 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "fitbitExercises": {
        "name": "Google Health (Fitbit) - Exercises",
        "description": "Exercises in the Fitbit data of a Google Takeout: start, end, activity, steps, "
                       "distance and heart rate.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the UserExercises CSV files. Start and End Time are stored with their offset from UTC "
                 "and are shown in UTC. UTC Offset is a separate field of the file and can hold one value on "
                 "every row, as can Log Type. Distance is stored in millimeters and shown in meters. Steps, "
                 "distance, heart rate and calories are the values registered by the tracker. The file has "
                 "separate fields for calories, steps and distance logged by hand, and they are not reported. "
                 "The exercise JSON files of the export are not read. In the one export checked they held the "
                 "same 3 exercises. Export Folder is the folder that holds the Fitbit folder. It tells "
                 "exports apart, and usually holds one value when the input has one export.",
        "paths": ('*/Fitbit/*/UserExercises_*.csv',),
        "output_types": "standard",
        "artifact_icon": "run",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 0 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 3 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "fitbitSteps": {
        "name": "Google Health (Fitbit) - Steps",
        "description": "Step counts in the Fitbit data of a Google Takeout, with their times.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the steps JSON files. The files do not state a time zone. The times are read as UTC: "
                 "all 123 step counts in the CSV files of the same export, which are marked UTC, have the "
                 "same time here and 116 the same value. At most 3 match at any other whole-hour shift up to "
                 "12 hours. Rows can hold zero steps. The CSV files are not reported. Export Folder is the "
                 "folder that holds the Fitbit folder. It tells exports apart, and usually holds one value "
                 "when the input has one export.",
        "paths": ('*/Fitbit/*/steps-*.json',),
        "output_types": "standard",
        "artifact_icon": "shoe",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 0 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 224 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "fitbitHeartRate": {
        "name": "Google Health (Fitbit) - Heart Rate",
        "description": "Heart rate readings in the Fitbit data of a Google Takeout: time, beats per minute and "
                       "confidence.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "Reads the heart_rate JSON files. The files do not state a time zone. The times are read as "
                 "UTC: all 9,669 readings in the CSV files of the same export, which are marked UTC, have the "
                 "same time and value here. What the Confidence values mean is not established here. Resting "
                 "heart rate and time in heart rate zones are not reported. Export Folder is the folder that "
                 "holds the Fitbit folder. It tells exports apart, and usually holds one value when the input "
                 "has one export.",
        "paths": ('*/Fitbit/*/heart_rate-*.json',),
        "output_types": "standard",
        "artifact_icon": "heartbeat",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 0 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 9732 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
}

import csv
import json
import os
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import artifact_processor, logfunc

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
# developers.google.com/fit/rest/v1/reference/activity-types, read 2026-12-29.
_ACTIVITIES = {
    0: 'In vehicle', 1: 'Biking', 3: 'Still (not moving)', 4: 'Unknown (unable to detect activity)',
    5: 'Tilting (sudden device gravity change)', 7: 'Walking', 8: 'Running', 9: 'Aerobics', 10: 'Badminton',
    11: 'Baseball', 12: 'Basketball', 13: 'Biathlon', 14: 'Handbiking', 15: 'Mountain biking', 16: 'Road biking',
    17: 'Spinning', 18: 'Stationary biking', 19: 'Utility biking', 20: 'Boxing', 21: 'Calisthenics',
    22: 'Circuit training', 23: 'Cricket', 24: 'Dancing', 25: 'Elliptical', 26: 'Fencing', 27: 'Football (American)',
    28: 'Football (Australian)', 29: 'Football (Soccer)', 30: 'Frisbee', 31: 'Gardening', 32: 'Golf',
    33: 'Gymnastics', 34: 'Handball', 35: 'Hiking', 36: 'Hockey', 37: 'Horseback riding', 38: 'Housework',
    39: 'Jumping rope', 40: 'Kayaking', 41: 'Kettlebell training', 42: 'Kickboxing', 43: 'Kitesurfing',
    44: 'Martial arts', 45: 'Meditation', 46: 'Mixed martial arts', 47: 'P90X exercises', 48: 'Paragliding',
    49: 'Pilates', 50: 'Polo', 51: 'Racquetball', 52: 'Rock climbing', 53: 'Rowing', 54: 'Rowing machine',
    55: 'Rugby', 56: 'Jogging', 57: 'Running on sand', 58: 'Running (treadmill)', 59: 'Sailing', 60: 'Scuba diving',
    61: 'Skateboarding', 62: 'Skating', 63: 'Cross skating', 64: 'Inline skating (rollerblading)', 65: 'Skiing',
    66: 'Back-country skiing', 67: 'Cross-country skiing', 68: 'Downhill skiing', 69: 'Kite skiing',
    70: 'Roller skiing', 71: 'Sledding', 73: 'Snowboarding', 74: 'Snowmobile', 75: 'Snowshoeing', 76: 'Squash',
    77: 'Stair climbing', 78: 'Stair-climbing machine', 79: 'Stand-up paddleboarding', 80: 'Strength training',
    81: 'Surfing', 82: 'Swimming', 83: 'Swimming (swimming pool)', 84: 'Swimming (open water)',
    85: 'Table tennis (ping pong)', 86: 'Team sports', 87: 'Tennis', 88: 'Treadmill (walking or running)',
    89: 'Volleyball', 90: 'Volleyball (beach)', 91: 'Volleyball (indoor)', 92: 'Wakeboarding',
    93: 'Walking (fitness)', 94: 'Nordic walking', 95: 'Walking (treadmill)', 96: 'Waterpolo', 97: 'Weightlifting',
    98: 'Wheelchair', 99: 'Windsurfing', 100: 'Yoga', 101: 'Zumba', 102: 'Diving', 103: 'Ergometer',
    104: 'Ice skating', 105: 'Indoor skating', 106: 'Curling', 108: 'Other (unclassified fitness activity)',
    113: 'Crossfit', 114: 'HIIT', 115: 'Interval Training', 116: 'Walking (stroller)', 117: 'Elevator',
    118: 'Escalator', 119: 'Archery', 120: 'Softball', 122: 'Guided Breathing',
}


def _files(context, label, load):
    """(path, export folder, content) for every file that can be read; the others are named in the log."""
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found).startswith('.'):
            continue
        relative = context.get_relative_path(file_found)
        try:
            with open(file_found, encoding='utf-8-sig', newline='') as source:
                content = load(source)
        except (OSError, ValueError, csv.Error) as error:
            logfunc(f'{label}: {relative} not read: {type(error).__name__}')
            continue
        yield file_found, os.path.dirname(os.path.dirname(os.path.dirname(relative))), content


def _csv_rows(source):
    return list(csv.DictReader(source))


def _time(text, *forms):
    """The UTC time of a stored value, or the text itself when it has another form."""
    for form in forms:
        try:
            when = datetime.strptime(text, form)
        except ValueError:
            continue
        return when.astimezone(timezone.utc) if when.tzinfo else when.replace(tzinfo=timezone.utc)
    return text


def _fit_points(context, label, stream=''):
    """(path, folder, start, end, values, source) for the Google Fit points of the streams whose name ends so."""
    for file_found, folder, data in _files(context, label, json.load):
        name = data.get('Data Source', '')
        if not name.endswith(stream):
            continue
        for point in data.get('Data Points', []):
            yield (file_found, folder, *(_EPOCH + timedelta(microseconds=point[key] // 1000)
                                         for key in ('startTimeNanos', 'endTimeNanos')),
                   [next(iter(value['value'].values()), '') for value in point['fitValue']],
                   (point.get('originDataSourceId') or name).split(':', 2)[-1])


@artifact_processor
def googleFitLocations(context):
    points = {}
    sources = {}
    for file_found, folder, start, _, values, source in _fit_points(context, 'Google Fit - Locations'):
        sources[file_found] = None
        latitude, longitude, accuracy, altitude = (values + [''] * 4)[:4]
        # The same point is in several streams. The one Google merged names an app or device as its origin.
        key = (start, latitude, longitude, folder)
        if key not in points or points[key][2].startswith('com.google.android.gms:merge_'):
            points[key] = (accuracy, altitude, source)
    data_list = [(start, latitude, longitude, *rest, folder)
                 for (start, latitude, longitude, folder), rest in sorted(points.items(), key=lambda item: item[0][0])]

    data_headers = (('Timestamp', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
                    ('Accuracy (m)', 'number'), ('Altitude (m)', 'number'), 'Source', 'Export Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleFitSessions(context):
    data_list = []
    sources = []
    forms = ('%Y-%m-%dT%H:%M:%S.%fZ', '%Y-%m-%dT%H:%M:%SZ')
    for file_found, folder, data in _files(context, 'Google Fit - Sessions', json.load):
        sources.append(file_found)
        totals = {item.get('metricName', ''): item.get('floatValue', item.get('intValue', ''))
                  for item in data.get('aggregate', [])}
        data_list.append((
            _time(data.get('startTime', ''), *forms), _time(data.get('endTime', ''), *forms),
            data.get('fitnessActivity', ''), data.get('duration', ''),
            *(totals.get(f'com.google.{name}', '') for name in (
                'distance.delta', 'step_count.delta', 'calories.expended', 'active_minutes')), folder))

    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), 'Activity', 'Duration',
                    ('Distance (m)', 'number'), ('Steps', 'number'), ('Calories (kcal)', 'number'),
                    ('Active Minutes', 'number'), 'Export Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleFitActivities(context):
    data_list = []
    sources = {}
    for file_found, folder, start, end, values, source in _fit_points(
            context, 'Google Fit - Detected Activity', 'com.google.android.gms:merge_activity_segments'):
        sources[file_found] = None
        code = values[0] if values else ''
        data_list.append((start, end, _ACTIVITIES.get(code, ''), code, source, folder))

    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), 'Activity', 'Activity Code', 'Source',
                    'Export Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleFitSteps(context):
    data_list = []
    sources = {}
    for file_found, folder, start, end, values, source in _fit_points(
            context, 'Google Fit - Steps', 'com.google.android.gms:merge_step_deltas'):
        sources[file_found] = None
        data_list.append((start, end, values[0] if values else '', source, folder))

    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), ('Steps', 'number'), 'Source',
                    'Export Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleFitHeartRate(context):
    data_list = []
    sources = {}
    for file_found, folder, start, _, values, source in _fit_points(
            context, 'Google Fit - Heart Rate', 'com.google.android.gms:merge_heart_rate_bpm'):
        sources[file_found] = None
        data_list.append((start, values[0] if values else '', source, folder))

    data_headers = (('Timestamp', 'datetime'), ('Beats per Minute', 'number'), 'Source', 'Export Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def fitbitLocations(context):
    data_list = []
    sources = []
    for file_found, folder, rows in _files(context, 'Google Health (Fitbit) - Locations', _csv_rows):
        sources.append(file_found)
        for row in rows:
            data_list.append((_time(row.get('timestamp', ''), '%Y-%m-%dT%H:%M:%SZ', '%Y-%m-%dT%H:%M:%S.%fZ'),
                              row.get('latitude', ''), row.get('longitude', ''), row.get('altitude', ''), folder))

    data_headers = (('Timestamp', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
                    ('Altitude (m)', 'number'), 'Export Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def fitbitExercises(context):
    data_list = []
    sources = []
    for file_found, folder, rows in _files(context, 'Google Health (Fitbit) - Exercises', _csv_rows):
        sources.append(file_found)
        for row in rows:
            distance = row.get('tracker_total_distance_mm', '')
            data_list.append((
                *(_time(row.get(name, ''), '%Y-%m-%d %H:%M:%S%z') for name in ('exercise_start', 'exercise_end')),
                row.get('utc_offset', ''), row.get('activity_name', ''), row.get('log_type', ''),
                row.get('tracker_total_steps', ''), float(distance) / 1000 if distance else '',
                row.get('tracker_avg_heart_rate', ''), row.get('tracker_peak_heart_rate', ''),
                row.get('tracker_total_calories', ''), folder))

    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), 'UTC Offset', 'Activity', 'Log Type',
                    ('Steps', 'number'), ('Distance (m)', 'number'), ('Average Heart Rate', 'number'),
                    ('Peak Heart Rate', 'number'), ('Calories', 'number'), 'Export Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def fitbitSteps(context):
    data_list = []
    sources = []
    for file_found, folder, rows in _files(context, 'Google Health (Fitbit) - Steps', json.load):
        sources.append(file_found)
        data_list.extend((_time(row['dateTime'], '%m/%d/%y %H:%M:%S'), row['value'], folder) for row in rows)

    data_headers = (('Timestamp', 'datetime'), ('Steps', 'number'), 'Export Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def fitbitHeartRate(context):
    data_list = []
    sources = []
    for file_found, folder, rows in _files(context, 'Google Health (Fitbit) - Heart Rate', json.load):
        sources.append(file_found)
        data_list.extend((_time(row['dateTime'], '%m/%d/%y %H:%M:%S'), row['value']['bpm'],
                          row['value'].get('confidence', ''), folder) for row in rows)

    data_headers = (('Timestamp', 'datetime'), ('Beats per Minute', 'number'), ('Confidence', 'number'),
                    'Export Folder')
    return data_headers, data_list, '\n'.join(sources)
