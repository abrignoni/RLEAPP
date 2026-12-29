"""Files of a data package downloaded from a Discord account."""
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import discordPackage as module

WHEN = datetime(2001, 2, 3, 4, 5, 6, tzinfo=timezone.utc)
USER = {'id': '1', 'username': 'owner', 'phone': None, 'settings': {},
        'user_sessions': [{'user_data': {'creation_time': '2001-02-03T04:05:06+00:00', 'is_mfa': False,
                                         'client_info': {'ip': '192.0.2.1', 'os': 'OS'}}, 'is_soft_deleted': False}],
        'relationships': [{'id': '2', 'type': 1, 'nickname': None, 'since': '2001-02-03T04:05:06+00:00',
                           'user': {'username': 'other', 'global_name': None}}]}


def run(function, files):
    """Rows of an artifact over {path in the package: content}, and what it logged."""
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


class DiscordPackageTests(unittest.TestCase):
    def test_messages_take_their_account_from_their_own_package(self):
        message = 'ID,Timestamp,Contents,Attachments\n9,2001-02-03 04:05:06.000000+00:00,Hi,https://a.example/1 https://a.example/2\n'
        rows, _ = run(module.discordPackageMessages, {
            'one/messages/c5/messages.csv': message, 'one/messages/c5/channel.json': {'id': '5', 'recipients': ['1', '2']},
            'one/messages/index.json': {'5': 'Direct Message with other#0'}, 'one/account/user.json': USER,
            'two/messages/c6/messages.csv': message, 'two/messages/index.json': '{'})
        self.assertEqual(rows, [
            (WHEN, 'Hi', 'https://a.example/1\nhttps://a.example/2', 'Direct Message with other#0', '5', '1, 2', '9',
             'owner', '1'),
            (WHEN, 'Hi', 'https://a.example/1\nhttps://a.example/2', '', '6', '', '9', '', '')])

    def test_an_event_in_two_logs_is_one_row_and_two_in_one_log_are_two(self):
        event = json.dumps({'timestamp': '"2001-02-03T04:05:06Z"', 'event_type': 'app_opened', 'ip': '192.0.2.1',
                            'user_id': '1', 'channel_id': '5', 'phone_number': 'x'})
        rows, log = run(module.discordPackageEvents, {'activity/tns/events-1.json': event + '\n{\n' + event,
                                                      'activity/reporting/events-1.json': event})
        self.assertEqual([(row[0], row[1], row[2], row[12], row[13], row[-2], row[-1]) for row in rows],
                         [(WHEN, 'app_opened', '192.0.2.1', 'phone_number: x', '5', 'tns, reporting', '1'),
                          (WHEN, 'app_opened', '192.0.2.1', 'phone_number: x', '5', 'tns', '1')])
        self.assertEqual(log, ['Discord Data Package - Activity Events: 1 lines not read'])

    def test_equal_events_in_two_files_of_a_log_or_in_two_packages_stay_apart(self):
        event = json.dumps({'timestamp': '"2001-02-03T04:05:06Z"', 'event_type': 'app_opened'})
        rows, _ = run(module.discordPackageEvents, {
            'one/activity/tns/events-0-of-2.json': event, 'one/activity/tns/events-1-of-2.json': event,
            'one/activity/reporting/events-0-of-1.json': event, 'two/activity/tns/events-0-of-1.json': event})
        self.assertEqual([row[-2] for row in rows], ['tns, reporting', 'tns', 'tns'])

    def test_account_file(self):
        files = {'account/user.json': USER, 'other/account/user.json': {'id': '3', 'email': 'x'}}
        self.assertEqual(run(module.discordPackageSessions, files)[0],
                         [(WHEN, '', '', '192.0.2.1', 'OS', '', 'False', 'False', 'owner', '1')])
        self.assertEqual(run(module.discordPackageRelationships, files)[0],
                         [(WHEN, 'other', '', '', '2', 1, 'owner', '1')])
        self.assertEqual(run(module.discordPackageAccount, files)[0],
                         [('owner', '1', 'id', '1', ''), ('owner', '1', 'username', 'owner', '')])
        self.assertEqual(run(module.discordPackageAccount, {'two/account/user.json': USER})[0][0][-1], 'two')


if __name__ == '__main__':
    unittest.main()
