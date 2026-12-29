"""Google Fit and Fitbit files of a Google Takeout."""
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import takeoutHealth as module

NANOS = 981173106000000000
WHEN = datetime(2001, 2, 3, 4, 5, 6, tzinfo=timezone.utc)
MERGED = 'derived:com.google.{}:com.google.android.gms:merge_{}'


def run(function, files):
    """Rows of an artifact over {path: content}, and what it logged."""
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for name, content in files.items():
            path = Path(folder) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content if isinstance(content, str) else json.dumps(content), encoding='utf-8')
            paths.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: Path(path).relative_to(folder).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, _ = function.__wrapped__(context)
    return rows, [call.args[0] for call in log.call_args_list]


def points(name, *values, origin=''):
    """A Google Fit data file with one point."""
    return {'Data Source': name, 'Data Points': [{
        'startTimeNanos': NANOS, 'endTimeNanos': NANOS + 60 * 10**9, 'originDataSourceId': origin,
        'fitValue': [{'value': {'fpVal' if isinstance(value, float) else 'intVal': value}} for value in values]}]}


class GoogleFitTests(unittest.TestCase):
    def test_a_location_in_two_streams_is_one_row_with_its_device(self):
        merged = points(MERGED.format('location.sample', 'location_samples'), 1.5, -2.5, 3.0, 4.0,
                        origin='raw:com.google.location.sample:Maker:Watch')
        phone = points('raw:com.google.location.sample:Maker:Watch', 1.5, -2.5, 3.0, 4.0)
        for files in ((merged, phone), (phone, merged)):
            rows, _ = run(module.googleFitLocations, {f'Takeout/Fit/All Data/location.sample{number}.json': content
                                                      for number, content in enumerate(files)})
            self.assertEqual(rows, [(WHEN, 1.5, -2.5, 3.0, 4.0, 'Maker:Watch', 'Takeout')])

    def test_only_the_merged_streams_of_steps_and_heart_rate(self):
        files = {'Takeout/Fit/All Data/a.json': points(MERGED.format('step_count.delta', 'step_deltas'), 7, origin='a:b:c'),
                 'Takeout/Fit/All Data/b.json': points('raw:com.google.step_count.delta:Maker:Watch', 7)}
        rows, _ = run(module.googleFitSteps, files)
        self.assertEqual(rows, [(WHEN, WHEN.replace(minute=6), 7, 'c', 'Takeout')])
        files = {'Takeout/Fit/All Data/a.json': points(MERGED.format('heart_rate.bpm', 'heart_rate_bpm'), 60.0, origin='a:b:c'),
                 'Takeout/Fit/All Data/b.json': points('derived:com.google.heart_rate.bpm:x:resting_heart_rate', 50.0),
                 'Takeout/Fit/All Data/c.json': '{'}
        rows, log = run(module.googleFitHeartRate, files)
        self.assertEqual(rows, [(WHEN, 60.0, 'c', 'Takeout')])
        self.assertEqual(log, ['Google Fit - Heart Rate: Takeout/Fit/All Data/c.json not read: JSONDecodeError'])

    def test_detected_activity(self):
        name = MERGED.format('activity.segment', 'activity_segments')
        files = {f'Takeout/Fit/All Data/{code}.json': points(name, code, origin='a:b:c') for code in (0, 9999)}
        files['Takeout/Fit/All Data/x.json'] = points('derived:com.google.activity.segment:other', 7)
        rows, _ = run(module.googleFitActivities, files)
        self.assertEqual([row[2:4] for row in rows], [('In vehicle', 0), ('', 9999)])

    def test_session(self):
        session = {'fitnessActivity': 'sleep', 'startTime': '2001-02-03T04:05:06Z', 'endTime': '2001-02-03T04:05:06.500Z',
                   'duration': '0.500s', 'aggregate': [{'metricName': 'com.google.step_count.delta', 'intValue': 3}]}
        rows, _ = run(module.googleFitSessions, {'Takeout/Fit/All Sessions/a.json': session})
        self.assertEqual(rows, [(WHEN, WHEN.replace(microsecond=500000), 'sleep', '0.500s', '', 3, '', '', 'Takeout')])


class FitbitTests(unittest.TestCase):
    def test_csv_files(self):
        rows, _ = run(module.fitbitLocations, {'Takeout/Fitbit/Physical Activity_GoogleData/gps_location_x.csv':
                                               '\ufefftimestamp,latitude,longitude,altitude\n2001-02-03T04:05:06Z,1.5,-2.5,9\n'})
        self.assertEqual(rows, [(WHEN, '1.5', '-2.5', '9', 'Takeout')])
        rows, _ = run(module.fitbitExercises, {'Takeout/Fitbit/Health/UserExercises_x.csv':
                                               'exercise_start,exercise_end,utc_offset,activity_name,tracker_total_distance_mm\n'
                                               '2001-02-03 04:05:06+0000,2001-02-03 06:05:06+0200,-05:00,Walk,1500\n'})
        self.assertEqual(rows[0][:7], (WHEN, WHEN, '-05:00', 'Walk', '', '', 1.5))

    def test_json_files(self):
        rows, _ = run(module.fitbitHeartRate, {'Takeout/Fitbit/Global Export Data/heart_rate-x.json': [
            {'dateTime': '02/03/01 04:05:06', 'value': {'bpm': 60, 'confidence': 3}}]})
        self.assertEqual(rows, [(WHEN, 60, 3, 'Takeout')])
        rows, _ = run(module.fitbitSteps, {'Takeout/Fitbit/Global Export Data/steps-x.json': [
            {'dateTime': '02/03/01 04:05:06', 'value': '9'}]})
        self.assertEqual(rows, [(WHEN, '9', 'Takeout')])


if __name__ == '__main__':
    unittest.main()
