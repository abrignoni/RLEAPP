"""Only a ChatGPT account object is reported as a ChatGPT user."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts.chatGPTaccountInfo import chatGPTaccountInfo

CHATGPT = {'id': 'user-x', 'email': 'a@example.com', 'chatgpt_plus_user': False, 'phone_number': None}
DISCORD_PACKAGE = {'id': '1', 'email': 'b@example.com', 'phone': None, 'username': 'x', 'flags': []}
DISCORD_RETURN = {'id': 1}


class ChatGPTAccountScopeTests(unittest.TestCase):
    def test_other_services_user_json_is_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for name, content in (('gpt', CHATGPT), ('account', DISCORD_PACKAGE), ('user_metadata', DISCORD_RETURN)):
                path = Path(folder) / name / 'user.json'
                path.parent.mkdir()
                path.write_text(json.dumps(content), encoding='utf-8')
                paths.append(str(path))
            context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=lambda found: found)
            _, rows, source = chatGPTaccountInfo.__wrapped__(context)
            self.assertEqual(rows, [('user-x', 'a@example.com', False, None)])
            self.assertEqual(source, paths[0])


if __name__ == '__main__':
    unittest.main()
