"""Return Folder labels in grindrReturn.

The conversation key is '<label> #<position>', so two returns that share a label would share
conversation keys and LAVA would merge their threads. These tests drive the module's label
assignment with made-up paths; no return data is involved.
"""
import os
import sys
import types
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import grindrReturn as gr  # noqa: E402  pylint: disable=wrong-import-position


def _context(data_folder, zip_name=None, directory=None):
    seeker = types.SimpleNamespace()
    if zip_name:
        seeker.zip_file = types.SimpleNamespace(filename=zip_name)
    if directory:
        seeker.directory = directory
    return types.SimpleNamespace(get_data_folder=lambda: data_folder, get_seeker=lambda: seeker)


class GrindrLabelTest(unittest.TestCase):

    def labels(self, context, roots):
        gr._set_labels(context, roots)  # pylint: disable=protected-access
        return {root: gr._folder(root) for root in roots}  # pylint: disable=protected-access

    def assertUnique(self, labels):
        self.assertEqual(len(set(labels.values())), len(labels), labels)

    def test_zip_root_and_nested_folder_of_the_zip_name(self):
        data = 'C:/out/data'
        roots = [data, f'{data}/Production']
        labels = self.labels(_context(data, zip_name='C:/in/Production.zip'), roots)
        self.assertEqual(labels[data], 'Production')
        self.assertUnique(labels)

    def test_same_folder_name_under_two_parents(self):
        data = 'C:/out/data'
        roots = [f'{data}/a/100000003', f'{data}/b/100000003', f'{data}/returns/100000001']
        labels = self.labels(_context(data, directory='C:/in/case'), roots)
        self.assertEqual(labels[f'{data}/a/100000003'], 'a/100000003')
        self.assertEqual(labels[f'{data}/b/100000003'], 'b/100000003')
        self.assertEqual(labels[f'{data}/returns/100000001'], '100000001')

    def test_folder_input_is_labelled_by_its_name(self):
        data = 'C:/out/data'
        labels = self.labels(_context(data, directory='C:/in/100000009/'), [data])
        self.assertEqual(labels[data], '100000009')

    def test_extended_length_prefix_on_root(self):
        data = 'C:/out/data'
        labels = self.labels(_context(data, zip_name='C:/in/100000010.zip'), ['//?/C:/out/data'])
        self.assertEqual(labels['//?/C:/out/data'], '100000010')

    def test_widening_stops_at_the_extraction_folder(self):
        data = 'C:/out/data'
        roots = [f'{data}/Production', f'{data}/data/Production']
        labels = self.labels(_context(data, directory='C:/in/case'), roots)
        self.assertEqual(labels[f'{data}/Production'], 'Production')
        self.assertEqual(labels[f'{data}/data/Production'], 'data/Production')

    def test_label_that_cannot_widen_gets_a_number(self):
        data = 'C:/out/data'
        roots = [data, f'{data}/Production']
        labels = self.labels(_context(data, zip_name='C:/in/Production.zip'), roots)
        self.assertEqual(labels[data], 'Production')
        self.assertEqual(labels[f'{data}/Production'], 'Production (2)')
        for label in labels.values():
            self.assertNotIn('out', label.split('/'))

    def test_labels_cleared_between_runs(self):
        data = 'C:/out/data'
        self.labels(_context(data, zip_name='C:/in/First.zip'), [data])
        labels = self.labels(_context(data, zip_name='C:/in/Second.zip'), [data])
        self.assertEqual(labels[data], 'Second')


class GrindrEvidenceNameTest(unittest.TestCase):
    '''Media is matched on the name a file has in the evidence, not its extracted name.'''

    def test_name_recorded_by_the_seeker_wins(self):
        staged = 'C:/out/data/r/chat_report/synth_01.jpg'
        infos = {staged: types.SimpleNamespace(source_path='r/chat_report/synth:01.jpg')}
        context = types.SimpleNamespace(get_seeker=lambda: types.SimpleNamespace(file_infos=infos))
        self.assertEqual(gr._evidence_name(context, staged), 'synth:01.jpg')  # pylint: disable=protected-access

    def test_staged_name_when_nothing_is_recorded(self):
        context = types.SimpleNamespace(get_seeker=types.SimpleNamespace)
        self.assertEqual(gr._evidence_name(context, 'C:/out/data/r/chat_report/a.jpg'), 'a.jpg')  # pylint: disable=protected-access


class GrindrSenderLabelTest(unittest.TestCase):
    '''A null sender, an empty sender and display names that read like the placeholders must
    all get different labels.'''

    def test_placeholder_names_never_collide(self):
        values = [None, '', '(null)', '(empty)', '"(null)"', '""(null)""', '"(empty)"',
                  gr._NO_SENDER, '(no sender key)', 'SYNTH']  # pylint: disable=protected-access
        labels = [gr._sender(v) for v in values]  # pylint: disable=protected-access
        self.assertEqual(len(set(labels)), len(values), labels)
        self.assertEqual(labels[:3], ['(null)', '(empty)', '"(null)"'])
        self.assertEqual(labels[7:9], ['(no sender key)', '"(no sender key)"'])
        self.assertEqual(labels[-1], 'SYNTH')

    def test_sender_that_is_not_text_is_json_text(self):
        values = [5, 5.5, True, ['SYNTH A, SYNTH B'], ['SYNTH A', 'SYNTH B'], {'n': 1}]
        labels = [gr._sender(v) for v in values]  # pylint: disable=protected-access
        self.assertTrue(all(isinstance(label, str) for label in labels), labels)
        self.assertEqual(labels[:3], ['5', '5.5', 'true'])
        self.assertEqual(len(set(labels)), len(values), labels)

    def test_text_that_reads_as_json_differs_from_the_json_value(self):
        values = [5, '5', '"5"', True, 'true', None, 'null', [1], '[1]', {'n': 1}, '{"n": 1}',
                  '"(null)"', '(null)', 'SYNTH', '"SYNTH"']
        labels = [gr._sender(v) for v in values]  # pylint: disable=protected-access
        self.assertEqual(len(set(labels)), len(values), labels)
        self.assertEqual(labels[:3], ['5', '"5"', '"\\"5\\""'])
        self.assertEqual(labels[-2], 'SYNTH')

    def test_sender_with_a_line_break_stays_on_one_line(self):
        labels = [gr._sender(v) for v in ('A\nB', 'A', 'B', 'A\r\nB', '"A\\nB"')]  # pylint: disable=protected-access
        self.assertEqual(len(set(labels)), len(labels), labels)
        self.assertTrue(all('\n' not in label and '\r' not in label for label in labels), labels)

    def test_sender_keys_keep_values_and_types_apart(self):
        values = [gr._NO_SENDER, None, '', 1, 1.0, True, '1', [True], [1], ['A, B'], ['A', 'B']]  # pylint: disable=protected-access
        keys = [gr._sender_key(v) for v in values]  # pylint: disable=protected-access
        self.assertEqual(len(set(keys)), len(values), keys)


class GrindrStoredValueTest(unittest.TestCase):
    '''Stored lists and field paths must stay readable one way only.'''

    def test_lists_that_would_join_alike_stay_apart(self):
        values = [['A', 'B'], ['A, B'], ['A,B'], [1, 2], ['1', '2'], [True], ['true'], [' A'], [''],
                  [], ['[]'], [1], ['[1]'], 'A']
        shown = [gr._stored(v) for v in values]  # pylint: disable=protected-access
        self.assertEqual(len(set(shown)), len(values), shown)
        self.assertEqual(shown[0], '["A", "B"]')
        self.assertEqual(shown[5], '[true]')

    def test_keys_with_dots_or_brackets_do_not_read_like_paths(self):
        rows = []
        gr._flatten({'custom.name': 'A', 'custom': {'name': 'B'}, 'x[1]': 'C', 'x': ['D', {'y': 'E'}]},  # pylint: disable=protected-access
                    '', rows)
        fields = [row[0] for row in rows]
        self.assertEqual(len(set(fields)), len(fields), fields)
        self.assertIn('custom.name', fields)
        self.assertIn('["custom.name"]', fields)

    def test_flattened_values_carry_their_kind(self):
        rows = []
        gr._flatten({'a': '[]', 'b': [], 'c': 'false', 'd': False, 'e': None, 'f': '', 'g': 1, 'h': '1'},  # pylint: disable=protected-access
                    '', rows)
        self.assertEqual(len(set(rows)), len(rows))
        self.assertEqual({row[0]: row[2] for row in rows},
                         {'a': 'text', 'b': 'list', 'c': 'text', 'd': 'true/false', 'e': 'null',
                          'f': 'text', 'g': 'number', 'h': 'text'})
        pairs = {(value, kind) for _, value, kind in rows}
        self.assertEqual(len(pairs), len(rows), pairs)

    def test_coordinate_must_be_finite_and_in_range(self):
        coord = gr._coord  # pylint: disable=protected-access
        self.assertEqual(coord('lat', 90), 90)
        self.assertEqual(coord('lon', -180.0), -180.0)
        self.assertEqual(coord('lat', 0), 0)
        for key, value in (('lat', 100), ('lon', 200), ('lat', float('nan')),
                           ('lon', float('inf')), ('lat', True), ('lat', '43.5'), ('lon', None)):
            self.assertEqual(coord(key, value), '', (key, value))
        self.assertEqual(gr._unread_coords({'lat': 100, 'lon': 20}), 'lat=100')  # pylint: disable=protected-access
        self.assertEqual(coord('lat', 10 ** 400), '')

    def test_message_count_says_when_entries_were_not_read(self):
        count = gr._read_count  # pylint: disable=protected-access
        self.assertEqual(count(2, [{}, {}]), 2)
        self.assertEqual(count(0, []), 0)
        self.assertEqual(count(1, [{}, None]), '1 of 2 read')
        self.assertEqual(count(0, [None]), '0 of 1 read')
        self.assertEqual(count(0, {'a': 1}), '')

    def test_other_body_field_lines_cannot_read_like_two_fields(self):
        one = gr._field_line('note', 'hello\nstatus=deleted')  # pylint: disable=protected-access
        self.assertNotIn('\n', one)
        lines = [gr._field_line('note', v) for v in (None, '', 'null', 0, '0')]  # pylint: disable=protected-access
        self.assertEqual(len(set(lines)), len(lines), lines)
        self.assertEqual(gr._field_line('note', 'hello'), 'note="hello"')  # pylint: disable=protected-access

    def test_deeply_nested_text_sender_does_not_stop_the_artifact(self):
        self.assertEqual(gr._sender('[' * 100000), '[' * 100000)  # pylint: disable=protected-access


class GrindrTimeTest(unittest.TestCase):
    '''Times that are present but not read are logged once per file and field per run.'''

    def setUp(self):
        self.logged = []
        self.saved = gr.logfunc
        gr.logfunc = self.logged.append
        self.context = types.SimpleNamespace(get_report_folder=lambda: 'C:/out/report-1')

    def tearDown(self):
        gr.logfunc = self.saved

    def utc(self, value, field='messages[].time'):
        return gr._utc(value, self.context, 'r/chat_report.json', field)  # pylint: disable=protected-access

    def test_valid_time_is_read_and_not_logged(self):
        self.assertEqual(self.utc('2026-01-02T03:04:05.000Z').isoformat(), '2026-01-02T03:04:05+00:00')
        self.assertEqual(self.utc(None), '')
        self.assertEqual(self.utc(''), '')
        self.assertEqual(self.logged, [])

    def test_other_format_and_impossible_date_are_logged_once_per_field(self):
        self.assertEqual(self.utc('2026/01/02 03:04:05'), '')
        self.assertEqual(self.utc(1767322800), '')
        self.assertEqual(self.utc('2026-02-30T00:00:00Z', 'locations[].timestampUTC'), '')
        self.assertEqual(len(self.logged), 2, self.logged)
        self.assertIn("'2026/01/02 03:04:05'", self.logged[0])
        self.assertIn('locations[].timestampUTC', self.logged[1])
        self.context.get_report_folder = lambda: 'C:/out/report-2'
        self.utc('2026/01/02 03:04:05')
        self.assertEqual(len(self.logged), 3, 'a new run logs again')


if __name__ == '__main__':
    unittest.main()
