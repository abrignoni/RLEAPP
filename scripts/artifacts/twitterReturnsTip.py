__artifacts_v2__ = {
    'twitterDirectMessages': {
        'name': 'Twitter Returns - Direct Messages',
        'description': (
            'Direct messages from the direct-messages file of a Twitter law enforcement return. '
            'String values are decoded as the JSON string printed on each line, keeping commas, '
            'double quotes and colons. Only the first media URL, reaction and URL of a message '
            'are read. Reaction Timestamp is read from the first reaction when its labelled '
            'timestamp field is present.'
        ),
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-12-21',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': (
            'Each time column holds a UTC value only where the printed time states Z or '
            'an offset; the matching (as stored) column holds the printed time with its JSON quoting removed. '
            'Media is looked up only when the first media URL contains ton or video, by the last '
            'part of that URL. The file is the .jpg, .png or .mp4 of that name (with any of those '
            'extensions when the URL gives none), in the folder of the text file, or else the only one below it. When the input holds one such text file, the '
            'only file of that name anywhere in the matched files is used too. A name that no file or '
            'several files fit shows no media.'
        ),
        'paths': ('**/*-direct-messages.txt', '*/*.jpg', '*/*.png', '*/*.mp4'),
        'output_types': 'standard',
        'artifact_icon': 'message-circle',
    },
    'twitterAccountCreationIp': {
        'name': 'Twitter Returns - Account Creation IP',
        'description': 'Account Creation IP from a Twitter law enforcement return.',
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-10-09',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': '',
        'paths': ('**/*-account-creation-ip.txt',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'globe',
    },
    'twitterAccountSuspension': {
        'name': 'Twitter Returns - Account Suspension',
        'description': 'Account Suspension from a Twitter law enforcement return.',
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-12-17',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': (
            'Each time column holds a UTC value only where the printed time states Z or '
            'an offset; the matching (as stored) column holds the printed time with its JSON quoting removed.'
        ),
        'paths': ('**/*-account-suspension.txt',),
        'output_types': 'standard',
        'artifact_icon': 'alert-octagon',
    },
    'twitterAccount': {
        'name': 'Twitter Returns - Account',
        'description': (
            'Account details from the account file of a Twitter law enforcement return. String '
            'values are decoded as the JSON string printed on each line, keeping commas, double '
            'quotes and colons.'
        ),
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-12-17',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': (
            'Each time column holds a UTC value only where the printed time states Z or '
            'an offset; the matching (as stored) column holds the printed time with its JSON quoting removed.'
        ),
        'paths': ('**/*-account.txt',),
        'output_types': 'standard',
        'artifact_icon': 'user',
    },
    'twitterAgeInfo': {
        'name': 'Twitter Returns - Age Info',
        'description': 'Age Info from a Twitter law enforcement return.',
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-10-09',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': 'Birthdate is stored as text and is not typed as a date column.',
        'paths': ('**/*-ageinfo.txt',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'calendar',
    },
    'twitterBlock': {
        'name': 'Twitter Returns - Block',
        'description': 'Block from a Twitter law enforcement return.',
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-10-09',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': '',
        'paths': ('**/*-block.txt',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'slash',
    },
    'twitterDeviceToken': {
        'name': 'Twitter Returns - Device Token',
        'description': 'Device Token from a Twitter law enforcement return.',
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-12-17',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': (
            'Each time column holds a UTC value only where the printed time states Z or '
            'an offset; the matching (as stored) column holds the printed time with its JSON quoting removed.'
        ),
        'paths': ('**/*-device-token.txt',),
        'output_types': 'standard',
        'artifact_icon': 'smartphone',
    },
    'twitterFollower': {
        'name': 'Twitter Returns - Follower',
        'description': 'Follower from a Twitter law enforcement return.',
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-10-09',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': '',
        'paths': ('**/*-follower.txt',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'users',
    },
    'twitterFollowing': {
        'name': 'Twitter Returns - Following',
        'description': 'Following from a Twitter law enforcement return.',
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-10-09',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': '',
        'paths': ('**/*-following.txt',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'users',
    },
    'twitterIpAudit': {
        'name': 'Twitter Returns - IP Audit',
        'description': 'IP Audit from a Twitter law enforcement return.',
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-12-17',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': (
            'Each time column holds a UTC value only where the printed time states Z or '
            'an offset; the matching (as stored) column holds the printed time with its JSON quoting removed.'
        ),
        'paths': ('**/*-ip-audit.txt',),
        'output_types': 'standard',
        'artifact_icon': 'log-in',
    },
    'twitterLike': {
        'name': 'Twitter Returns - Like',
        'description': (
            'Liked tweets from the like file of a Twitter law enforcement return. Tweet ID, Full '
            'Text and Expanded URL are decoded from JSON string fields in the line-oriented '
            'return, preserving punctuation and escaped text. Records with malformed or '
            'non-string fields are skipped and logged.'
        ),
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-10-09',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': '',
        'paths': ('**/*-like.txt',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'heart',
    },
    'twitterMute': {
        'name': 'Twitter Returns - Mute',
        'description': 'Mute from a Twitter law enforcement return.',
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-10-09',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': '',
        'paths': ('**/*-mute.txt',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'volume-x',
    },
    'twitterTweet': {
        'name': 'Twitter Returns - Tweet',
        'description': (
            'Tweets from the tweet file of a Twitter law enforcement return. Full Text is decoded '
            'as the JSON string printed on its line, keeping commas, double quotes and colons. '
            'created_at is converted using its printed offset. Each distinct media_url file name '
            "of a tweet is looked up once among the return's media files. Video is linked only "
            'for a variant listed at bitrate 2176000.'
        ),
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2022-06-12',
        'last_update_date': '2026-12-21',
        'requirements': 'none',
        'category': 'X (Twitter, Grok)',
        'notes': (
            'Each time column holds a UTC value only where the printed time states Z or '
            'an offset; the matching (as stored) column holds the printed time with its JSON quoting removed. '
            'Media holds the files named by the last part of each media_url of a tweet, taken without '
            'its extension, and Video the file named by the last part of the bitrate 2176000 variant '
            'URL. The file is the .jpg, .png or .mp4 of that name, in the folder of the text file, or else the only one below it. When the input holds one such text file, the '
            'only file of that name anywhere in the matched files is used too. A name that no file or '
            'several files fit shows no media.'
        ),
        'paths': ('**/*-tweet.txt', '*/*.jpg', '*/*.png', '*/*.mp4'),
        'output_types': 'standard',
        'artifact_icon': 'twitter',
    },
}

import os
import json
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc
from scripts.return_media import ReturnMedia


def timestamps(line):
    """Read the printed ISO time without discarding its offset."""
    value = line.split(':', 1)[1].strip().rstrip(',')
    try:
        return json.loads(value)
    except (ValueError, TypeError):
        return value.strip('"')


def _to_utc(value):
    """Return (UTC datetime or None, stored text) for one time value.

    The datetime is set only when the value states Z or an offset; a zone-less
    or unparseable value leaves it None and appears only as stored text."""
    if value in (None, ''):
        return None, ''
    if isinstance(value, datetime):
        stored = value.isoformat(sep=' ')
        return (value.astimezone(timezone.utc) if value.tzinfo else None), stored
    text = str(value).strip()
    try:
        dt = datetime.fromisoformat(text.replace('Z', '+00:00'))
    except ValueError:
        return None, str(value)
    return (None if dt.tzinfo is None else dt.astimezone(timezone.utc)), str(value)


def _value(line):
    """Return the value printed after a line's first colon.

    A JSON string is decoded whole, so commas, double quotes and colons inside
    it are kept. Any other value is returned as printed.
    """
    payload = line.partition(':')[2].strip()
    try:
        value, end = json.JSONDecoder().raw_decode(payload)
    except ValueError:
        value, end = None, 0
    if isinstance(value, str) and payload[end:].strip() in ('', ','):
        return value
    return line.split(': ')[1].replace('"', '').replace(',', '').strip()


def _sources(context, suffix):
    """The found files whose name ends with suffix."""
    return [str(f) for f in context.get_files_found() if os.path.basename(str(f)).endswith(suffix)]


def _media(media, name, file_found):
    """Check in the file a record names within its own return, or '' when there is none."""
    path = media.find(name, file_found, any_extension=True)
    return (check_in_media(path, name) or '') if path else ''


def _two_field(context, suffix, key_a, key_b, headers):
    data_list = []
    sources = _sources(context, suffix)
    for file_found in sources:
        value_a = ''
        with open(file_found, encoding='utf-8') as f:
            for line in f:
                if key_a in line:
                    value_a = _value(line)
                elif key_b in line:
                    data_list.append((value_a, _value(line)))
    return tuple(headers), data_list, '\n'.join(sources)


@artifact_processor
def twitterAccountCreationIp(context):
    return _two_field(context, '-account-creation-ip.txt', '"accountId"', '"userCreationIp"',
                      ('Account ID', 'User Creation IP'))


@artifact_processor
def twitterBlock(context):
    return _two_field(context, '-block.txt', '"accountId"', '"userLink"',
                      ('Account ID', 'User Link'))


@artifact_processor
def twitterFollower(context):
    return _two_field(context, '-follower.txt', '"accountId"', '"userLink"',
                      ('Account ID', 'User Link'))


@artifact_processor
def twitterFollowing(context):
    return _two_field(context, '-following.txt', '"accountId"', '"userLink"',
                      ('Account ID', 'User Link'))


@artifact_processor
def twitterMute(context):
    return _two_field(context, '-mute.txt', '"accountId"', '"userLink"',
                      ('Account ID', 'User Link'))


@artifact_processor
def twitterAccountSuspension(context):
    data_list = []
    sources = _sources(context, '-account-suspension.txt')
    for file_found in sources:
        timestamp = ''
        with open(file_found, encoding='utf-8') as f:
            for line in f:
                if '"timeStamp"' in line:
                    timestamp = timestamps(line)
                elif '"action"' in line:
                    data_list.append((*_to_utc(timestamp), _value(line)))
                    timestamp = ''
    data_headers = (('Timestamp', 'datetime'), 'Timestamp (as stored)', 'Action')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def twitterAccount(context):
    data_list, sources = [], []
    for file_found in _sources(context, '-account.txt'):
        email = timestamp = accountid = cvia = usern = accdn = ''
        with open(file_found, encoding='utf-8') as f:
            lines = f.readlines()
        # xAI (Grok) returns name their account file <userId>-account.txt too.
        if any('"xaiAccount"' in line for line in lines):
            logfunc(f'{os.path.basename(file_found)} is an xAI account file, skipped')
            continue
        sources.append(file_found)
        for line in lines:
            if '"createdAt"' in line:
                timestamp = timestamps(line)
            elif '"accountId"' in line:
                accountid = _value(line)
            elif '"email" :' in line:
                email = _value(line)
            elif '"createdVia"' in line:
                cvia = _value(line)
            elif '"username"' in line:
                usern = _value(line)
            elif '"accountDisplayName"' in line:
                accdn = _value(line)
        data_list.append((*_to_utc(timestamp), accountid, email, cvia, usern, accdn))
    data_headers = (('Created At', 'datetime'), 'Created At (as stored)', 'Account ID', 'Email', 'Created Via', 'Username',
                    'Account Display Name')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def twitterAgeInfo(context):
    data_list = []
    sources = _sources(context, '-ageinfo.txt')
    for file_found in sources:
        age = ''
        with open(file_found, encoding='utf-8') as f:
            for line in f:
                if '"age" :' in line:
                    line = line.strip()
                    if line.endswith(']'):
                        age = ''
                    else:
                        age = next(f).replace('"', '').strip()
                elif '"birthDate"' in line:
                    birth = line.split(': ')[1].replace('"', '').strip()
                    data_list.append((birth, age))
    data_headers = ('Birthdate', 'Age')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def twitterDeviceToken(context):
    data_list = []
    sources = _sources(context, '-device-token.txt')
    for file_found in sources:
        token = lastseen = clientappid = clientappname = ''
        with open(file_found, encoding='utf-8') as f:
            for line in f:
                if '"token" :' in line:
                    token = _value(line)
                elif '"lastSeenAt"' in line:
                    lastseen = timestamps(line)
                elif '"clientApplicationId"' in line:
                    clientappid = _value(line)
                elif '"clientApplicationName"' in line:
                    clientappname = _value(line)
                elif '"createdAt"' in line:
                    data_list.append((*_to_utc(timestamps(line)), *_to_utc(lastseen), clientappid,
                                      clientappname, token))
                    lastseen = ''
    data_headers = (('Created At', 'datetime'), 'Created At (as stored)',
                    ('Last Seen At', 'datetime'), 'Last Seen At (as stored)',
                    'Client Application ID', 'Client Application Name', 'Token')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def twitterIpAudit(context):
    data_list = []
    sources = _sources(context, '-ip-audit.txt')
    for file_found in sources:
        accid = timestampt = ''
        with open(file_found, encoding='utf-8') as f:
            for line in f:
                if '"accountId"' in line:
                    accid = _value(line)
                elif '"createdAt"' in line:
                    timestampt = timestamps(line)
                elif '"loginIp"' in line:
                    data_list.append((*_to_utc(timestampt), _value(line), accid))
                    timestampt = ''
    data_headers = (('Created At', 'datetime'), 'Created At (as stored)', 'Login IP', 'Account ID')
    return data_headers, data_list, '\n'.join(sources)


def _like_string(line):
    """Decode a complete string field, allowing only its structural trailing comma."""
    _, separator, payload = line.partition(':')
    if not separator:
        raise ValueError('Missing field separator')
    value, end = json.JSONDecoder().raw_decode(payload.lstrip())
    if not isinstance(value, str) or payload.lstrip()[end:].strip() not in ('', ','):
        raise ValueError('Expected one JSON string field')
    return value


@artifact_processor
def twitterLike(context):
    data_list = []
    sources = _sources(context, '-like.txt')
    for file_found in sources:
        tweetid = fulltxt = ''
        invalid = False
        with open(file_found, encoding='utf-8') as f:
            for line_number, line in enumerate(f, 1):
                field = line.partition(':')[0].strip()
                if field not in ('"tweetId"', '"fullText"', '"expandedUrl"'):
                    continue
                if field == '"tweetId"':
                    tweetid = fulltxt = ''
                    invalid = False
                try:
                    value = _like_string(line)
                except ValueError:
                    invalid = True
                    logfunc(f'Twitter Like: skipped invalid string field at '
                            f'{context.get_relative_path(file_found)}:{line_number}')
                else:
                    if field == '"tweetId"':
                        tweetid = value
                    elif field == '"fullText"':
                        fulltxt = value
                    elif not invalid:
                        data_list.append((tweetid, fulltxt, value))
                if field == '"expandedUrl"':
                    tweetid = fulltxt = ''
                    invalid = False
    data_headers = ('Tweet ID', 'Full Text', 'Expanded URL')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def twitterDirectMessages(context):
    data_list = []
    sources = _sources(context, '-direct-messages.txt')
    media = ReturnMedia(context, sources)
    for file_found in sources:
        convoid = idc = sid = rid = text = thumb = mediaurl = ''
        url = expanded = display = rtimestamp = rsenderid = reactkey = reventid = timestamp = ''
        with open(file_found, encoding='utf-8') as f:
            for line in f:
                if '**** conversationId:' in line:
                    convoid = line.split(': ')[1].replace('*', '').strip()
                elif '"id" :' in line:
                    idc = _value(line)
                elif '"senderId" :' in line:
                    sid = _value(line)
                elif '"recipientId" :' in line:
                    rid = _value(line)
                elif '"text" :' in line:
                    text = _value(line)
                elif '"createdAt" :' in line:
                    timestamp = timestamps(line)
                elif '"mediaUrls" :' in line:
                    line = line.strip()
                    if line.endswith('[ ],'):
                        mediaurl = thumb = ''
                    else:
                        mediaurl = next(f).replace('"', '').strip()
                        if 'ton' in mediaurl:
                            thumb = _media(media, mediaurl.split('/')[-1], file_found)
                        elif 'video' in mediaurl:
                            ident = mediaurl.split('/')[-1].split('?')[0]
                            thumb = _media(media, ident, file_found)
                        else:
                            thumb = ''
                elif '"reactions" :' in line:
                    line = line.strip()
                    if line.endswith('[ ],'):
                        reactkey = rsenderid = reventid = rtimestamp = ''
                    else:
                        next(f)
                        rsenderid = _value(next(f))
                        reactkey = _value(next(f))
                        reventid = _value(next(f))
                        extraline = next(f)
                        if 'timestamp' in extraline.lower() or 'createdat' in extraline.lower():
                            rtimestamp = timestamps(extraline)
                elif '"urls" :' in line:
                    line = line.strip()
                    if line.endswith(']'):
                        url = expanded = display = ''
                    else:
                        next(f)
                        url = _value(next(f))
                        expanded = _value(next(f))
                        extraline = next(f)
                        if extraline != '':
                            display = _value(extraline)
                    data_list.append((*_to_utc(timestamp), *_to_utc(rtimestamp), convoid, sid, rid, text, thumb, mediaurl,
                                      url, expanded, display, rsenderid,
                                      reactkey, reventid, idc))
                    timestamp = sid = rid = text = mediaurl = url = expanded = display = ''
                    rtimestamp = rsenderid = reactkey = reventid = idc = thumb = ''
    data_headers = (('Created At', 'datetime'), 'Created At (as stored)',
                    ('Reaction Timestamp', 'datetime'), 'Reaction Timestamp (as stored)', 'Conversation ID', 'Sender ID', 'Recipient ID',
                    'Text', ('Media', 'media'), 'Media URL', 'URL', 'Expanded URL', 'Display URL',
                    'Reaction Sender ID', 'Reaction',
                    'Reaction Event ID', 'ID')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def twitterTweet(context):
    data_list = []
    sources = _sources(context, '-tweet.txt')
    media = ReturnMedia(context, sources)
    for file_found in sources:
        msgbase = 0
        media_seen = set()
        media_refs, video_ref = [], ''
        createdat = fulltext = ''
        with open(file_found, encoding='utf-8') as f:
            for line in f:
                if '**** id: ' in line:
                    if msgbase == 0:
                        msgbase = 1
                    else:
                        data_list.append((_tweet_date(createdat), createdat, fulltext, media_refs,
                                          video_ref))
                        media_seen = set()
                        fulltext = createdat = ''
                        media_refs, video_ref = [], ''
                elif "-----END PGP SIGNATURE-----" in line:
                    if createdat != '' or fulltext != '':
                        data_list.append((_tweet_date(createdat), createdat, fulltext, media_refs,
                                          video_ref))
                elif '"created_at" : ' in line:
                    createdat = _value(line)
                elif '"full_text" : ' in line:
                    fulltext = _value(line)
                elif '"media_url" : ' in line:
                    # The same media_url is printed under entities and again under
                    # extended_entities, so each file name is looked up once per tweet.
                    ident = _value(line).split('/')[-1].split('.')[0]
                    if ident and ident not in media_seen:
                        media_seen.add(ident)
                        ref = _media(media, ident, file_found)
                        if ref:
                            media_refs.append(ref)
                elif '"bitrate" : "2176000"' in line:
                    next(f)
                    videomedia = next(f).split('/')[-1].split('?')[0].replace('"', '').strip()
                    video_ref = _media(media, videomedia, file_found)
    data_headers = (('Timestamp', 'datetime'), 'Timestamp (as stored)', 'Full Text', ('Media', 'media'), ('Video', 'media'))
    return data_headers, data_list, '\n'.join(sources)


def _tweet_date(createdat):
    try:
        return datetime.strptime(createdat.replace("'", '').strip(), '%a %b %d %H:%M:%S %z %Y').astimezone(timezone.utc)
    except ValueError:
        return None
