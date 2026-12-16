"""
Generate synthetic Grindr law enforcement returns for the grindrReturn tests.

Every value here is fabricated. A Grindr production is chat content, location history, IP
history and profile data of real people end to end, so no real return can be sanitised into a
fixture. The folders, file names and JSON keys follow the layout observed in real returns; the
values are invented (SYNTH display names, documentation IP ranges, 555 phone numbers,
coordinates in open ocean) and the media files are plain colour squares or stub headers.

Covered:

  - a full return (100000001) with every section: chat messages of each type the module
    knows (Text, Image, Album, AlbumContentReply, AlbumContentReaction, ProfilePhotoReply,
    Location, ExpiringImage, Video with isLooping/maxViews, Giphy, Audio, Gaymoji), a record
    with no type, a null body, null retracted, a null sender and a reaction, an empty sender,
    a conversation holding three sender values, a body key the module does not know, a muted
    conversation, a message naming a file that is not in the return, a name listed twice in
    mediaFiles with two timestamps, a file named by a message but not listed in mediaFiles, a
    file on disk that nothing names, prefsPhrases, locations, logins with zone-less times,
    the four block and favourite lists, notes, the profile with a five-digit-year test date,
    profile photos, albums with images and a video, subscriptions and transactions, Right Now
    posts with and without media, Braze data, admin comments, and entries in lists whose
    layout is not known (http_report, moderation flags, consumables, Right
    Now requests, an unknown top-level key)
  - a minimal return (100000002): null brazeData, every list empty, no login_report folder
  - two returns in folders of the same name (a/100000003, b/100000003) with different
    content, which must stay apart and be labelled by their parent folders
  - a decoy: chat_report and location_report folders with no Grindr marker file, which must
    add nothing, and a second decoy whose braze_report.json exists but holds no brazeData key
  - the first same-named return names a file that exists only in the second; it must not link
  - a malformed return (100000004): publicProfile with no displayName, a time on a date that
    does not exist, a conversation entry and a message entry that are not JSON objects, a body
    that is a plain string, a body carrying both text and reply, a sender whose display name is
    literally "(null)" and one literally '"(null)"' beside a null sender, a number sender, list
    senders ["A, B"] and ["A", "B"], and [true] and [1], that must stay apart, a message with
    no sender key, a text sender "5" beside the number 5, text coordinates in a Location
    message, a conversation whose messages value is not a list, a location entry that
    is not an object, a location time in another format, and file names that are not text in
    mediaFiles, a message body, a profile photo, an album image and a Right Now media item,
    adminComments stored as an object, which the inventory must show as not parsed, and a
    purchase_report.json holding only null and a blocks_and_faves_report.json that is a
    top-level list, both of which the inventory must still list, as it must a report
    holding only {}, text coordinates in a
    location entry and a Right Now post, and two Right Now posts with identical fields that
    their Post number keeps apart
  - a return (100000005) whose chat_report.json is not valid JSON but whose chat_report folder
    holds a media file: the file must still be listed by Chat Media. Its only marker file
    starts with a UTF-8 byte order mark, which must not keep the return from being read
  - a third decoy whose law_enforcement_profile_report.json is not valid JSON: logged, adds
    nothing

The output folder must not exist, be empty, or be one this script made before (it holds the
marker file .gen_grindr_synth); anything else is refused rather than deleted.

Usage:
    python admin/test/scripts/gen_grindr_synth.py [output_dir]

Then zip the output folder and feed it to make_test_data.py.
"""
import io
import json
import os
import shutil
import sys

from PIL import Image

BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "synth_grindr_return")


def _jpeg(colour):
    buf = io.BytesIO()
    Image.new("RGB", (16, 16), colour).save(buf, "JPEG")
    return buf.getvalue()


def _webp(colour):
    buf = io.BytesIO()
    Image.new("RGB", (16, 16), colour).save(buf, "WEBP")
    return buf.getvalue()


def _png(colour):
    buf = io.BytesIO()
    Image.new("RGB", (16, 16), colour).save(buf, "PNG")
    return buf.getvalue()


# Minimal ISO-BMFF header: an ftyp box only. Enough for content sniffing, not playable.
MP4 = b"\x00\x00\x00\x18ftypisom\x00\x00\x02\x00isomiso2"
# ADTS frame header (AAC), then padding.
AAC = b"\xff\xf1\x50\x80\x02\x1f\xfc" + b"\x00" * 9


def _write(root, report, data, media=None):
    folder = os.path.join(root, report)
    os.makedirs(folder, exist_ok=True)
    if data is not None:
        with open(os.path.join(folder, f"{report}.json"), "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
    for name, content in (media or {}).items():
        with open(os.path.join(folder, name), "wb") as fh:
            fh.write(content)


def _msg(time, sender, mtype, body, reactions=None, retracted=False):
    return {"time": time, "type": mtype, "sender": sender, "body": body,
            "reactions": reactions or [], "retracted": retracted}


def full_return(root):
    me = "SYNTH Owner"
    chat = {
        "conversations": [
            {"isMuted": False, "messages": [
                _msg("2026-01-05T10:00:00.000Z", me, "Text", {"text": "synthetic hello one"}),
                _msg("2026-01-05T10:01:00.000Z", "SYNTH Peer A", "Text",
                     {"text": "synthetic reply one"}, reactions=["LIKE"]),
                _msg("2026-01-05T10:02:00.000Z", me, "Image", {"file": "synthimg0001.jpg"}),
                _msg("2026-01-05T10:03:00.000Z", "SYNTH Peer A", "Image", {"file": "synthimg0002.webp"}),
                _msg("2026-01-05T10:04:00.000Z", me, "Image", {"file": "synthimg0001.jpg"}),
                _msg("2026-01-05T10:05:00.000Z", me, "Location", {"lat": -40.5, "lon": -130.25}),
                _msg("2026-01-05T10:06:00.000Z", None, None, None, reactions=["LIKE"], retracted=None),
            ]},
            {"isMuted": True, "messages": [
                _msg("2026-02-01T08:00:00.000Z", "SYNTH Peer B", "Album", {"albumName": "synth album "}),
                _msg("2026-02-01T08:01:00.000Z", me, "AlbumContentReply",
                     {"albumName": "synth album ", "reply": "synthetic album reply"}),
                _msg("2026-02-01T08:02:00.000Z", me, "AlbumContentReaction", {"albumName": "synth album "}),
                _msg("2026-02-01T08:03:00.000Z", "SYNTH Peer B", "ProfilePhotoReply",
                     {"text": "synthetic photo reply"}),
                _msg("2026-02-01T08:04:00.000Z", None, "Text", {"text": "synthetic null sender text"}),
                _msg("2026-02-01T08:05:00.000Z", "", "Text", {"text": "synthetic empty sender text"}),
            ]},
            {"isMuted": False, "messages": [
                _msg("2026-03-10T12:00:00.000Z", me, "ExpiringImage", {"file": "synthexp0001.jpg"}),
                _msg("2026-03-10T12:01:00.000Z", "SYNTH Peer C", "Video",
                     {"file": "synthvid0001.mp4", "isLooping": False, "maxViews": 2}),
                _msg("2026-03-10T12:02:00.000Z", me, "Giphy", {"url": "https://media.example.com/synth.gif"}),
                _msg("2026-03-10T12:03:00.000Z", "SYNTH Peer C", "Audio", {"file": "synthaud0001.aac"}),
                _msg("2026-03-10T12:04:00.000Z", me, "Gaymoji", {"file": "synthgay0001.png"}),
                _msg("2026-03-10T12:05:00.000Z", me, "Image", {"file": "synthmissing.jpg"}),
                _msg("2026-03-10T12:06:00.000Z", me, "Text", {"text": "synthetic new key", "stickerId": "synth-7"}),
                _msg("2026-03-10T12:07:00.000Z", me, "Text", {"text": "synthetic retracted"}, retracted=True),
            ]},
        ],
        "mediaFiles": [
            {"file": "synthimg0001.jpg", "timestampUTC": "2026-01-05T10:02:00.000Z"},
            {"file": "synthimg0001.jpg", "timestampUTC": "2026-01-05T10:04:00.000Z"},
            {"file": "synthimg0002.webp", "timestampUTC": "2026-01-05T10:03:00.000Z"},
            {"file": "synthexp0001.jpg", "timestampUTC": "2026-03-10T12:00:00.000Z"},
            {"file": "synthvid0001.mp4", "timestampUTC": "2026-03-10T12:01:00.000Z"},
            {"file": "synthaud0001.aac", "timestampUTC": "2026-03-10T12:03:00.000Z"},
        ],
        "prefsPhrases": ["synthetic saved phrase one", "synthetic saved phrase two"],
    }
    _write(root, "chat_report", chat, {
        "synthimg0001.jpg": _jpeg((200, 30, 30)),
        "synthimg0002.webp": _webp((30, 200, 30)),
        "synthexp0001.jpg": _jpeg((30, 30, 200)),
        "synthvid0001.mp4": MP4,
        "synthaud0001.aac": AAC,
        "synthgay0001.png": _png((200, 200, 30)),
        "synthorphan0001.jpg": _jpeg((90, 90, 90)),
        "synthattachment.json": b'{"synth": "a JSON file that is not the report"}',
    })
    _write(root, "location_report", {"locations": [
        {"location": {"lat": -40.5, "lon": -130.25, "city": "Synth City", "state": "ZZ", "country": "ZZZ"},
         "timestampUTC": "2026-01-04T09:00:00.000Z"},
        {"location": {"lat": -40.75, "lon": -130.5, "city": "Synth Town", "state": "ZZ", "country": "ZZZ"},
         "timestampUTC": "2026-01-06T09:30:00.000Z"},
    ]})
    _write(root, "login_report", {"loginActivity": [
        {"timestamp": "2026-01-04 08:59:00.123", "result": "SynthResult", "userRoles": "[]",
         "platform": "Android", "platformVersion": "99", "appVersion": "99.1.0.123456",
         "userAgent": "SynthAgent/1.0", "deviceId": "synthdevice0001", "locale": "en_ZZ",
         "ipAddress": "192.0.2.10", "clientSourcePort": 50001},
        {"timestamp": "2026-02-01 07:59:00.456", "result": "SynthResult", "userRoles": "[]",
         "platform": "WEB", "platformVersion": None, "appVersion": "9.9",
         "userAgent": "SynthBrowser/2.0", "deviceId": "web", "locale": "en_ZZ",
         "ipAddress": "198.51.100.20", "clientSourcePort": None},
    ]})
    _write(root, "blocks_and_faves_report", {
        "profilesBlocked": [{"profileId": 900000001, "displayName": "SYNTH Blocked"},
                            {"profileId": 900000002, "displayName": ""}],
        "blockedByProfiles": [{"profileId": 900000003, "displayName": None}],
        "profilesFaved": [{"profileId": 900000004, "displayName": "SYNTH Faved"}],
        "favedByProfiles": [{"profileId": 900000005, "displayName": "SYNTH Fan"}],
        "notes": [{"notes": "synthetic note text", "phoneNumber": "(555) 010-0001",
                   "counterpartyId": 900000004, "name": "SYNTH Noted"},
                  {"notes": "synthetic note two", "phoneNumber": "", "counterpartyId": 900000006,
                   "name": ""}],
    })
    _write(root, "law_enforcement_profile_report", {
        "publicProfile": {
            "status": "SYNTHSTATUS", "displayName": me, "age": None,
            "aboutMe": "synthetic about me text", "heightMeters": 1.5, "weightGrams": 50000.0,
            "lastUpdatedUTC": "2026-01-01T00:00:00.000Z", "ethnicity": "SYNTH",
            "relationshipStatus": None, "showAge": False, "viewRightNowNsfw": False,
            "showDistance": True, "bodyType": None, "sexualPosition": "SYNTH",
            "healthPractices": [], "genders": [], "pronouns": [], "nsfwPreference": "SYNTH_PREF",
            "registrationDateUTC": "2025-06-01T00:00:00.000Z",
            "lastBannedDateUTC": None, "lastBannedExpirationDateUTC": None,
            "tribes": ["SYNTHTRIBE"], "tribesImInto": ["SYNTHA", "SYNTHB"],
            "lookingFor": ["SYNTH_LOOK"], "meetAt": ["SYNTH_PLACE"], "tags": ["synthtag"],
            "socialNetworks": {},
            "cascadeSettings": {"locationSearchOptOut": False, "incognito": False,
                                "hideViewedMe": False, "approximateDistance": True},
            "ageVerificationStatus": "SYNTHVERIFY",
        },
        "testStatus": {"hivStatus": "SYNTH_STATUS", "lastTestedDateUTC": "+20250-01-01T00:00:00Z",
                       "vaccines": [], "healthPractices": []},
        "insights": {"responseRate": 0.5, "initiationRate": 0.25, "activeTime": "SYNTHTIME",
                     "convosInitiatedByPosition": {"top": 1, "bottom": 2},
                     "chatStyleTraits": "synthetic traits text", "chatIntentTraits": "synthetic intent"},
    })
    _write(root, "media_report", {"profilePhotos": [
        {"file": "synthprof0001.jpg", "timestampUTC": None, "position": 1, "hasFace": True},
        {"file": "synthprof0002.jpg", "timestampUTC": None, "position": None, "hasFace": False},
    ]}, {"synthprof0001.jpg": _jpeg((10, 120, 120)), "synthprof0002.jpg": _jpeg((120, 10, 120))})
    _write(root, "albums_report", {"albums": [
        {"albumImages": [{"filename": "synthalb0001.jpg", "timestampUTC": "2026-02-01T07:00:00.000Z"},
                         {"filename": "synthalb0002.jpg", "timestampUTC": "2026-02-01T07:01:00.000Z"}],
         "albumVideos": [{"filename": "synthalbv001.mp4", "timestampUTC": "2026-02-01T07:02:00.000Z"}]},
        {"albumImages": [], "albumVideos": []},
    ]}, {"synthalb0001.jpg": _jpeg((60, 60, 160)), "synthalb0002.jpg": _jpeg((160, 60, 60)),
         "synthalbv001.mp4": MP4})
    _write(root, "purchase_report", {
        "subscriptions": [{"product": "SYNTHPLAN", "createdTimeUTC": "2026-01-01T00:00:00.000Z",
                           "expiresTimeUTC": "2026-02-01T00:00:00.000Z", "autoRenewEnabled": False}],
        "subscriptionTransactions": [{"type": "SYNTH_PURCHASE", "timeUTC": "2026-01-01T00:00:00.000Z",
                                      "product": "SYNTHPLAN", "purchasePlatform": "SYNTH_STORE"}],
        "consumableInventory": [{"synthItem": "boost", "quantity": 1}],
        "consumableTransactions": [], "consumableInventoryV2": [], "consumableTransactionsV2": [],
    })
    _write(root, "right_now_report", {
        "posts": [
            {"paymentSource": "SYNTHPAY", "lat": -41.0, "lon": -131.0, "postStatus": "SYNTHEXPIRED",
             "hosting": False, "posted": "2026-02-02T20:00:00.000Z", "expiration": "2026-02-02T21:00:00.000Z",
             "shareLocation": "NONE", "locationRadius": 1000, "createdAt": "2026-02-02T20:00:00.000Z",
             "updatedAt": "2026-02-02T21:00:01.000Z", "texts": [], "media": [], "isDiscreet": None,
             "shareFields": []},
            {"paymentSource": "SYNTHPAY", "lat": -41.25, "lon": -131.25, "postStatus": "SYNTHEXPIRED",
             "hosting": True, "posted": "2026-02-03T20:00:00.000Z", "expiration": "2026-02-03T21:00:00.000Z",
             "shareLocation": "DISTANCE_AND_MAP", "locationRadius": 500,
             "createdAt": "2026-02-03T19:59:00.000Z", "updatedAt": "2026-02-03T21:00:01.000Z",
             "texts": [{"synthText": "unknown layout"}],
             "media": [{"moderationStatus": "SYNTHOK", "automatedModeration": True, "source": "SYNTH_SRC",
                        "mediaName": "synthrn0001.jpg", "isNsfw": False}],
             "isDiscreet": False, "shareFields": []},
        ],
        "requests": [{"synthRequest": 1}],
    }, {"synthrn0001.jpg": _jpeg((20, 160, 90))})
    _write(root, "braze_report", {"brazeData": {
        "createdAt": "2025-06-01T00:00:00.000Z", "uninstalledAt": None, "country": "ZZ",
        "language": "zz", "timeZone": "Etc/Synth", "lastCoordinate": [-40.5, -130.25],
        "previousLastCoordinate": [], "pushTokens": [],
        "customAttributes": {"display_name": me, "in_trial": False, "purchased_products": ["synth.plan"]},
        "customEvents": [{"name": "synth_event", "firstUsed": "2026-01-01T00:00:00.000Z",
                          "lastUsed": "2026-01-02T00:00:00.000Z", "count": 3}],
        "campaignsReceived": [], "cardsClicked": None,
        "devices": [{"model": "Synth Phone 1", "os": "SynthOS 1", "carrier": "Synth Carrier",
                     "deviceId": "00000000-0000-4000-8000-000000000001"}],
        "apps": [{"name": "Synth App", "platform": "SynthOS", "sessions": 7, "version": "99.1.0",
                  "firstUsed": "2025-06-01T00:00:00.000Z", "lastUsed": "2026-03-10T12:07:00.000Z"}],
    }})
    _write(root, "admin_comments_report", {"adminComments": [
        {"auditId": 1, "adminUserId": 2, "comment": "synthetic admin comment",
         "createdAt": "2026-03-11 00:00:00.000001"}]})
    _write(root, "http_report", {"latestIpAddresses": [{"synthIp": "203.0.113.5"}]})
    _write(root, "moderation_report", {"flagsReceived": [{"synthFlag": "received"}], "flagsGiven": [],
                                       "synthUnknownList": [{"synthKey": 1}]})


def minimal_return(root):
    _write(root, "chat_report", {"conversations": [], "mediaFiles": [], "prefsPhrases": []})
    _write(root, "law_enforcement_profile_report", {"publicProfile": {"displayName": "SYNTH Minimal"},
                                                    "testStatus": {}, "insights": {}})
    _write(root, "braze_report", {"brazeData": None})
    _write(root, "location_report", {"locations": []})
    _write(root, "blocks_and_faves_report", {"profilesBlocked": [], "blockedByProfiles": [],
                                             "profilesFaved": [], "favedByProfiles": [], "notes": []})


def same_name_return(root, peer, colour, extra=None):
    me = f"SYNTH Twin {peer}"
    messages = [
        _msg("2026-04-01T10:00:00.000Z", me, "Text", {"text": f"synthetic twin {peer}"}),
        _msg("2026-04-01T10:01:00.000Z", f"SYNTH Peer {peer}", "Image", {"file": "synthtwin.jpg"}),
    ]
    media = {"synthtwin.jpg": _jpeg(colour)}
    if extra == "names_b_only":
        # Names a file that exists only in the other same-named return: must stay unlinked.
        messages.append(_msg("2026-04-01T10:02:00.000Z", me, "Image", {"file": "synthonlyb.jpg"}))
    elif extra == "holds_b_only":
        media["synthonlyb.jpg"] = _jpeg((5, 5, 5))
    _write(root, "chat_report", {
        "conversations": [{"isMuted": False, "messages": messages}],
        "mediaFiles": [{"file": "synthtwin.jpg", "timestampUTC": "2026-04-01T10:01:00.000Z"}],
        "prefsPhrases": []}, media)
    _write(root, "law_enforcement_profile_report", {"publicProfile": {"displayName": me}})


def malformed_return(root):
    _write(root, "law_enforcement_profile_report", {"publicProfile": {}})
    _write(root, "chat_report", {
        "conversations": [
            "not a conversation object",
            {"isMuted": False, "messages": [
                _msg("2026-02-30T10:00:00.000Z", "SYNTH Odd", "Text", {"text": "synthetic bad date"}),
                "not a message object",
                _msg("2026-06-01T10:01:00.000Z", None, "Text", {"text": "synthetic null sender"}),
                _msg("2026-06-01T10:02:00.000Z", "(null)", "Text", {"text": "synthetic literal null name"}),
                _msg("2026-06-01T10:03:00.000Z", "SYNTH Odd", "Text", "plain string body"),
                _msg("2026-06-01T10:04:00.000Z", "SYNTH Odd", "AlbumContentReply",
                     {"albumName": "synth", "text": "synthetic text", "reply": "synthetic reply"}),
                _msg("2026-06-01T10:05:00.000Z", '"(null)"', "Text", {"text": "synthetic quoted null name"}),
                _msg("2026-06-01T10:06:00.000Z", "SYNTH Odd", "Image", {"file": ["synthlist.jpg"]}),
                _msg("2026-06-01T10:07:00.000Z", 5, "Text", {"text": "synthetic number sender"}),
                _msg("2026-06-01T10:08:00.000Z", ["SYNTH A, SYNTH B"], "Text", {"text": "synthetic one-name list sender"}),
                _msg("2026-06-01T10:09:00.000Z", ["SYNTH A", "SYNTH B"], "Text", {"text": "synthetic two-name list sender"}),
                _msg("2026-06-01T10:10:00.000Z", [True], "Text", {"text": "synthetic true list sender"}),
                _msg("2026-06-01T10:11:00.000Z", [1], "Text", {"text": "synthetic one list sender"}),
                {"time": "2026-06-01T10:12:00.000Z", "type": "Text", "body": {"text": "synthetic no sender key"},
                 "reactions": [], "retracted": False},
                _msg("2026-06-01T10:13:00.000Z", "5", "Text", {"text": "synthetic text sender that reads as a number"}),
                _msg("2026-06-01T10:13:30.000Z", "SYNTH Line\nBreak", "Text", {"text": "synthetic sender with a line break"}),
                _msg("2026-06-01T10:14:00.000Z", "SYNTH Odd", "Location", {"lat": "-42.25", "lon": "-132.25"}),
            ]},
            {"isMuted": False, "messages": {"synth": "messages stored as an object"}},
            {"isMuted": False, "messages": [
                _msg("2026-06-01T11:00:00.000Z", "SYNTH Odd", "Text", {"text": "synthetic later conversation"}),
                None,
            ]},
        ],
        "mediaFiles": [{"file": 7, "timestampUTC": "2026-06-01T00:00:00.000Z"},
                       {"file": "synthunnamed.jpg", "timestampUTC": "2026-06-01T00:00:01.000Z"},
                       {"timestampUTC": "2026-06-01T00:00:02.000Z"}, "synthstring.jpg"],
        "prefsPhrases": []})
    _write(root, "location_report", {"locations": [
        "not a location object",
        {"location": {"lat": -42.0, "lon": -132.0, "city": "Synth Odd", "state": "ZZ", "country": "ZZZ"},
         "timestampUTC": "2026-06-01T00:00:00.000Z"},
        {"location": {"lat": -42.5, "lon": -132.5, "city": "Synth Odd", "state": "ZZ", "country": "ZZZ"},
         "timestampUTC": "2026/06/01 01:00:00"},
        {"location": {"lat": 100, "lon": 200, "city": "Synth Odd", "state": "ZZ", "country": "ZZZ"},
         "timestampUTC": "2026-06-01T02:30:00.000Z"},
        {"location": {"lat": "-42.75", "lon": "-132.75", "city": "Synth Odd", "state": "ZZ", "country": "ZZZ"},
         "timestampUTC": "2026-06-01T02:00:00.000Z"}]})
    _write(root, "media_report", {"profilePhotos": [{"file": {"synth": 1}, "position": 1}]})
    _write(root, "albums_report", {"albums": [{"albumImages": [
        {"filename": ["synthalbum.jpg"], "timestampUTC": "2026-06-01T00:00:00.000Z"}], "albumVideos": []}]})
    _write(root, "right_now_report", {"posts": [
        {"posted": "2026-06-01T00:00:00.000Z", "media": [{"mediaName": 5}]},
        {"posted": "2026-06-01T00:00:00.000Z", "media": [{"mediaName": 5}]},
        {"posted": "2026-06-01T03:00:00.000Z", "lat": "-42.9", "lon": "-132.9", "media": []}], "requests": []})
    _write(root, "blocks_and_faves_report", None,
           {"blocks_and_faves_report.json": b'["synthetic top-level list", "second entry"]'})
    _write(root, "admin_comments_report", {"adminComments": {"synth": "an object, not a list"}})
    _write(root, "login_report", {"loginActivity": None})
    _write(root, "synth_empty_report", {})
    _write(root, "synth_repeat_report", None,
           {"synth_repeat_report.json": b'{"synthList": ["first"], "synthList": ["second", "third"]}'})
    _write(root, "synth_number_report", None,
           {"synth_number_report.json": b'{"synthNumbers": [9007199254740993.0, 12345678901234567890, 1.50]}'})
    _write(root, "purchase_report", None, {"purchase_report.json": b'null'})


def unreadable_chat_return(root):
    _write(root, "law_enforcement_profile_report", None, {
        "law_enforcement_profile_report.json":
            b'\xef\xbb\xbf{"publicProfile": {"displayName": "SYNTH Unread"}}'})
    _write(root, "chat_report", None, {"chat_report.json": b'{"conversations": [', "synthorphan.jpg": _jpeg((9, 200, 9))})


def decoy_unreadable_marker(root):
    _write(root, "law_enforcement_profile_report", None,
           {"law_enforcement_profile_report.json": b'{"publicProfile": '})
    _write(root, "chat_report", {"conversations": [{"isMuted": False, "messages": [
        _msg("2026-05-03T00:00:00.000Z", "SYNTH Decoy Three", "Text", {"text": "decoy three"})]}],
        "mediaFiles": [], "prefsPhrases": []})


def decoy_bad_marker(root):
    _write(root, "braze_report", {"somethingElse": 1})
    _write(root, "chat_report", {"conversations": [{"isMuted": False, "messages": [
        _msg("2026-05-02T00:00:00.000Z", "SYNTH Decoy Two", "Text", {"text": "decoy two"})]}],
        "mediaFiles": [], "prefsPhrases": []})


def decoy(root):
    _write(root, "chat_report", {"conversations": [{"isMuted": False, "messages": [
        _msg("2026-05-01T00:00:00.000Z", "SYNTH Decoy", "Text", {"text": "decoy"})]}],
        "mediaFiles": [], "prefsPhrases": ["decoy"]})
    _write(root, "location_report", {"locations": [
        {"location": {"lat": -45.0, "lon": -135.0, "city": "Decoy", "state": "ZZ", "country": "ZZZ"},
         "timestampUTC": "2026-05-01T00:00:00.000Z"}]})


MARKER = ".gen_grindr_synth"


def main():
    if os.path.exists(BASE):
        if not os.path.isdir(BASE):
            sys.exit(f"Refusing: {BASE} exists and is not a folder")
        if os.listdir(BASE) and not os.path.isfile(os.path.join(BASE, MARKER)):
            sys.exit(f"Refusing: {BASE} is not empty and was not made by this script")
        shutil.rmtree(BASE)
    os.makedirs(BASE)
    with open(os.path.join(BASE, MARKER), "w", encoding="utf-8") as fh:
        fh.write("Made by gen_grindr_synth.py; safe for it to delete and regenerate.\n")
    full_return(os.path.join(BASE, "returns", "100000001"))
    minimal_return(os.path.join(BASE, "returns", "100000002"))
    same_name_return(os.path.join(BASE, "a", "100000003"), "X", (1, 2, 250), "names_b_only")
    same_name_return(os.path.join(BASE, "b", "100000003"), "Y", (250, 2, 1), "holds_b_only")
    malformed_return(os.path.join(BASE, "returns", "100000004"))
    decoy(os.path.join(BASE, "decoy", "other_provider"))
    decoy_bad_marker(os.path.join(BASE, "decoy", "bad_marker"))
    unreadable_chat_return(os.path.join(BASE, "returns", "100000005"))
    decoy_unreadable_marker(os.path.join(BASE, "decoy", "unreadable_marker"))
    print(f"Synthetic Grindr returns written to {BASE}")


if __name__ == "__main__":
    main()
