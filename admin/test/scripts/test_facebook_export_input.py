"""Facebook threads are reported by the Facebook artifact only, whichever folder of the export is the input.

The search patterns match the input folder's whole path, so your_facebook_activity itself, or a
folder inside it, selected as the input is found, but its name is not in the staged paths.
"""
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import facebookArchive, instagramMessageReq, instagramMessages  # noqa: E402
from scripts.context import Context  # noqa: E402
from scripts.ilapfuncs import OutputParameters  # noqa: E402
from scripts.search_files import FileSeekerDir  # noqa: E402

ARTIFACTS = {name: (module, name) for name, module in (
    ('facebookArchiveMessages', facebookArchive), ('instagramMessageReq', instagramMessageReq),
    ('instagramMessages', instagramMessages))}


class FacebookExportInputTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name) / 'evidence'
        self.output = pathlib.Path(folder.name) / 'reports'
        self.output.mkdir()
        self.addCleanup(Context.clear)
        saved = {name: getattr(OutputParameters, name) for name in vars(OutputParameters)
                 if name.startswith('screen_output_file_path')}
        self.addCleanup(lambda: [setattr(OutputParameters, name, value) for name, value in saved.items()])

    def export(self, name, activity):
        """An export with one inbox thread and one request, each with a photo. Returns its root."""
        root = self.root / name
        for kind in ('inbox', 'message_requests'):
            relative = '/'.join(filter(None, (activity, 'messages', kind, 't')))
            thread = root / relative
            (thread / 'photos').mkdir(parents=True)
            (thread / 'photos' / 'a.jpg').write_bytes(b'photo ' + kind.encode())
            (thread / 'message_1.json').write_text(json.dumps({
                'participants': [{'name': 'One'}], 'title': kind, 'messages': [
                    {'sender_name': 'One', 'timestamp_ms': 1700000000000, 'content': kind,
                     'photos': [{'uri': f'{relative}/photos/a.jpg'}]}]}), encoding='utf-8')
        return root

    def run_input(self, directory):
        """{artifact: (rows, media files checked in)} for a folder input."""
        output = pathlib.Path(tempfile.mkdtemp(dir=self.output))
        params = OutputParameters(str(output))
        results = {}
        with mock.patch('scripts.search_files.logfunc'):
            seeker = FileSeekerDir(str(directory), params.data_folder)
            for name, (module, function) in ARTIFACTS.items():
                info = module.__artifacts_v2__[name]
                patterns = info['paths'] if isinstance(info['paths'], tuple) else (info['paths'],)
                found = [path for pattern in patterns for path in seeker.search(pattern)]
                if not found:  # an artifact with no files is not run
                    results[name] = (0, [])
                    continue
                Context.clear()
                Context.set_output_params(params)
                Context.set_seeker(seeker)
                Context.set_files_found(found)
                media = []
                with mock.patch.object(module, 'check_in_media',
                                       side_effect=lambda path, *_, media=media: media.append(
                                           pathlib.Path(path).read_bytes()) or 'ref'):
                    rows = getattr(module, function).__wrapped__(Context)[1]
                results[name] = (len(rows), sorted(media))
        return results

    def test_every_folder_of_a_facebook_export(self):
        root = self.export('fb', 'your_facebook_activity')
        photos = [b'photo inbox', b'photo message_requests']
        for directory in (root, root / 'your_facebook_activity', root / 'your_facebook_activity/messages'):
            with self.subTest(input=str(directory.relative_to(self.root))):
                self.assertEqual(self.run_input(directory), {
                    'facebookArchiveMessages': (2, photos), 'instagramMessageReq': (0, []),
                    'instagramMessages': (0, [])})

    def test_the_folder_name_twice_in_the_path(self):
        root = self.export('your_facebook_activity/fb', 'your_facebook_activity')
        for directory in (root / 'your_facebook_activity', root, root.parent.parent):
            with self.subTest(input=str(directory.relative_to(self.root))):
                self.assertEqual(self.run_input(directory), {
                    'facebookArchiveMessages': (2, [b'photo inbox', b'photo message_requests']),
                    'instagramMessageReq': (0, []), 'instagramMessages': (0, [])})

    def test_an_instagram_export_kept_under_that_folder_name(self):
        root = self.export('case/your_facebook_activity/ig', 'your_instagram_activity')
        for directory in (root, root.parent, root.parent.parent):
            with self.subTest(input=str(directory.relative_to(self.root))):
                self.assertEqual(self.run_input(directory), {
                    'facebookArchiveMessages': (0, []), 'instagramMessageReq': (1, [b'photo message_requests']),
                    'instagramMessages': (1, [b'photo inbox'])})

    def test_an_instagram_export_is_still_instagram(self):
        for activity in ('your_instagram_activity', ''):
            with self.subTest(activity=activity):
                results = self.run_input(self.export(f'ig{activity}', activity))
                self.assertEqual({name: rows for name, (rows, _) in results.items()}, {
                    'facebookArchiveMessages': 0, 'instagramMessageReq': 1, 'instagramMessages': 1})


if __name__ == '__main__':
    unittest.main()
