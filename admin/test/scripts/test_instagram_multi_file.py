"""The Instagram archive artifacts report every matching file, not only the last one.

Two made-up archives, then a third whose record files hold no records, so the last file
read adds nothing.
"""
import importlib
import json
import pathlib
import shutil
import sys
import tempfile
import types
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.context import Context  # pylint: disable=wrong-import-position


def v(value):
    return {'value': value}


def t(ts):
    return {'timestamp': ts}


def files(tag, base):
    """Two records per file. 'shared' values repeat across both archives."""
    out = {}
    for_two = [(base + 1, f'{tag}-one'), (base + 2, 'shared')]

    def smd(fn):
        return [{'title': name, 'string_map_data': fn(ts, name)} for ts, name in for_two]

    def sld():
        return [{'title': name, 'string_list_data': [
            {'href': f'https://example.invalid/{name}', 'value': name, 'timestamp': ts}]}
            for ts, name in for_two]

    def history(ts, name):
        return {'Cookie Name': v('shared'), 'IP Address': v('192.0.2.1'),
                'Language Code': v('en'), 'Time': t(ts), 'User Agent': v(name)}

    login = 'login_and_account_creation'
    ads = 'ads_and_content'
    ff = 'followers_and_following'
    out[f'{login}/logout_activity.json'] = {'account_history_logout_history': smd(history)}
    out[f'{login}/login_activity.json'] = {'account_history_login_history': smd(history)}
    out[f'{login}/password_change_activity.json'] = {
        'account_history_password_change_history': smd(lambda ts, n: {'Time': t(ts)})}
    out[f'{login}/account_privacy_changes.json'] = {
        'account_history_account_privacy_history': smd(lambda ts, n: {'Time': t(ts)})}
    out['device_information/devices.json'] = {'devices_devices': smd(
        lambda ts, n: {'Device ID': v('shared'), 'Last Login': t(ts), 'User Agent': v(n)})}
    out['device_information/camera_information.json'] = {'devices_camera': smd(
        lambda ts, n: {'Device ID': v(n), 'Compression': v('c'),
                       'Face Tracker Version': v('1'), 'Supported SDK Versions': v('2')})}
    out['account_information/account_information.json'] = {'profile_account_insights': [
        {'string_map_data': {n: {'value': n, 'timestamp': ts}}} for ts, n in for_two]}
    out['account_information/profile_changes.json'] = {'profile_profile_change': smd(
        lambda ts, n: {'Changed': {'value': n, 'timestamp': ts}})}
    out[f'{ads}/ads_clicked.json'] = {'impressions_history_ads_clicked': sld()}
    for name, key, field in (
            ('ads_viewed', 'impressions_history_ads_seen', 'Author'),
            ('posts_viewed', 'impressions_history_posts_seen', 'Author'),
            ('videos_watched', 'impressions_history_videos_watched', 'Author'),
            ('suggested_accounts_viewed', 'impressions_history_chaining_seen', 'Username'),
            ("accounts_you're_not_interested_in", 'impressions_history_recs_hidden_authors', 'Username')):
        out[f'{ads}/{name}.json'] = {key: smd(lambda ts, n, f=field: {f: v(n), 'Time': t(ts)})}
    out[f'{ads}/music_heard_in_stories.json'] = {'impressions_history_music_heard_in_stories': smd(
        lambda ts, n: {'Song': v(n), 'Artist': v('shared'), 'Time': t(ts)})}
    out["ads_and_businesses/information_you've_submitted_to_advertisers.json"] = {
        'ig_lead_gen_info': [{'label': 'l', 'value': n} for _, n in for_two]}
    out['information_about_you/ads_interests.json'] = {'inferred_data_ig_interest': smd(
        lambda ts, n: {'Interest': v(n)})}
    out[f'{ff}/blocked_accounts.json'] = {'relationships_blocked_users': sld()}
    out[f'{ff}/pending_follow_requests.json'] = {'relationships_follow_requests_sent': sld()}
    out[f'{ff}/recent_follow_requests.json'] = {'relationships_permanent_follow_requests': sld()}
    out[f'{ff}/removed_suggestions.json'] = {'relationships_dismissed_suggested_users': sld()}
    out['likes/liked_comments.json'] = {'likes_comment_likes': sld()}
    out['comments/post_comments.json'] = {'comments_media_comments': sld()}
    out['story_sticker_interactions/polls.json'] = {'story_activities_polls': sld()}
    out['recent_searches/account_searches.json'] = {'searches_user': smd(
        lambda ts, n: {'Search': v(n), 'Time': t(ts)})}
    out['content/posts_1.json'] = [{'media': [{'title': n, 'creation_timestamp': ts}]}
                                   for ts, n in for_two]
    out['content/stories.json'] = {'ig_stories': [{'title': n, 'creation_timestamp': ts}
                                                  for ts, n in for_two]}
    return out


def empty(data):
    return [] if isinstance(data, list) else {key: [] for key in data}


# record file name: artifact
ARTIFACTS = {
    'logout_activity.json': 'instagramLogout',
    'login_activity.json': 'instagramLogin',
    'password_change_activity.json': 'instagramPasswordchange',
    'account_privacy_changes.json': 'instagramPrivacychange',
    'devices.json': 'instagramDevices',
    'camera_information.json': 'instagramDevicescam',
    'account_information.json': 'instagramAccinfo',
    'profile_changes.json': 'instagramProfchanges',
    'ads_clicked.json': 'instagramAdsclicked',
    'ads_viewed.json': 'instagramAdsviewed',
    'posts_viewed.json': 'instagramPostsviewed',
    'videos_watched.json': 'instagramVideoswatched',
    'suggested_accounts_viewed.json': 'instagramSuggestedviewed',
    "accounts_you're_not_interested_in.json": 'instagramNointerest',
    'music_heard_in_stories.json': 'instagramMusicheard',
    "information_you've_submitted_to_advertisers.json": 'instagramInfotoadv',
    'ads_interests.json': 'instagramInterests',
    'blocked_accounts.json': 'instagramBlocked',
    'pending_follow_requests.json': 'instagramPending',
    'recent_follow_requests.json': 'instagramRecentreq',
    'removed_suggestions.json': 'instagramRemovedsug',
    'liked_comments.json': 'instagramLikedcomm',
    'post_comments.json': 'instagramPostcom',
    'polls.json': 'instagramPolls',
    'account_searches.json': 'instagramSearches',
    'posts_1.json': 'instagramPosts',
    'stories.json': 'instagramStories',
}


class InstagramMultiFileTests(unittest.TestCase):

    def setUp(self):
        self.data = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.data, ignore_errors=True)
        self.addCleanup(Context.set_output_params, None)
        self.addCleanup(Context.clear)

    def test_rows_and_sources_come_from_every_file(self):
        archives = {'A': files('A', 1600000000), 'B': files('B', 1700000000)}
        archives['C'] = {rel: empty(data) for rel, data in files('C', 1800000000).items()}
        self.assertEqual({rel.rsplit('/', 1)[1] for rel in archives['A']}, set(ARTIFACTS))

        for rel in archives['A']:
            artifact = ARTIFACTS[rel.rsplit('/', 1)[1]]
            with self.subTest(artifact=artifact):
                found = []
                for tag, contents in archives.items():
                    path = self.data / tag / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(json.dumps(contents[rel]), encoding='utf-8')
                    found.append(str(path))
                Context.clear()
                Context.set_output_params(types.SimpleNamespace(
                    data_folder=str(self.data), output_folder_base=str(self.data)))
                Context.set_files_found(found)
                module = importlib.import_module(f'scripts.artifacts.{artifact}')

                headers, rows, source = getattr(module, artifact).__wrapped__(Context)

                self.assertEqual(headers[-1], 'Source File')
                self.assertEqual([row[-1] for row in rows],
                                 [f'A/{rel}'] * 2 + [f'B/{rel}'] * 2)
                for row, other in zip(rows, ['B-one'] * 2 + ['A-one'] * 2):
                    self.assertNotIn(other, [str(cell) for cell in row])
                self.assertEqual(
                    [Context.get_relative_path(p) for p in source.split('\n')],
                    [f'{tag}/{rel}' for tag in archives])


if __name__ == '__main__':
    unittest.main()
