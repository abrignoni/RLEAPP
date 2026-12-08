"""Rocket.Chat server database read from a mongodump archive (.archive), for RLEAPP.

A Rocket.Chat server keeps everything in MongoDB. Its own documentation backs that database up
with `mongodump --archive`, which writes one file holding every collection. This module reads
that file directly, plain or gzip, with a small BSON reader of its own: no MongoDB server is
needed and nothing is restored.

Author: @AlexisBrignoni, Claude.
"""

__artifacts_v2__ = {
    'rocketChatServerMessages': {
        'name': 'Rocket.Chat Server - Messages',
        'description': (
            'Messages in a Rocket.Chat server database backup (mongodump archive), live ones and '
            "deleted ones still in the server's trash collection: room, sender, text, edit time and "
            'editor, threads, reactions, pins, stars and attached files, with the file itself when '
            'the archive holds it.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. Rows marked "Deleted '
            '(rocketchat__trash)" in Record Origin come from the rocketchat__trash collection: when '
            'Rocket.Chat deletes a record of a model that was given the trash collection (messages, '
            'rooms, subscriptions and users among them, apps/meteor/server/models.ts), it first '
            'copies it there with _deletedAt and __collection__ added '
            '(packages/models/src/models/BaseRaw.ts lines 330 to 340 at the same commit). That '
            'collection carries a TTL index that removes a record 30 days after _deletedAt (Trash.ts'
            ' line 18). A deletion older than that at the time of the dump is not expected to be '
            "there; this was not exercised: the sample's deletions were under a minute old at the "
            'round 1 dump and about 7 hours old at the round 2 dump. The samples are one Rocket.Chat'
            ' 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four points. Round'
            ' 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. Room Type is the meaning '
            'with t as stored in brackets: RoomType.ts allows c, d, p and l, which the type guards '
            'in IRoom.ts (packages/core-typings/src) name public (line 192), private (193), direct '
            'message (204) and omnichannel (384); a value outside those is shown as stored. One row '
            'per document of rocketchat_message, and per document of rocketchat__trash whose '
            '__collection__ is message. Sent is ts, Edited is editedAt and Edited By is '
            'editedBy.username; with Message_KeepHistory at its default, false '
            "(apps/meteor/server/settings/message.ts line 162), round 1's one edited message holds "
            'only its new text and no copy of the old text is in the archive. With it on, each edit '
            'saves the version it replaces as another document of rocketchat_message with _hidden '
            "true and parent set to the edited message's _id, and stamps that copy's editedAt with "
            'the time of the edit (Messages.ts lines 1105 to 1117; the setting is tested in '
            'apps/meteor/server/lib/messages/updateMessage.ts lines 53 to 54). Those rows show '
            'Record Origin "Earlier version (edit history)", and Version Of is parent. On them Sent '
            "is the original message's ts and Edited is when that version was replaced: in round 2 "
            'the message edited twice has 2 earlier versions, each Edited time falling within the '
            'request that replaced it. With edit history on, a deleted message is not sent to the '
            'trash: deleteMessage.ts (apps/meteor/server/lib/messages, lines 30 to 66) marks it '
            '_hidden in place and marks its upload _hidden, or, when Message_ShowDeletedStatus is '
            'also on, saves a copy the same way as an edit. A _hidden message with no parent shows '
            'Record Origin "Deleted (hidden, history kept)", and Deleted is then its _updatedAt, its'
            ' last change: in round 3 the 2 deleted messages show it, each Deleted time falls within'
            " its delete request, and the deleted photo's file is still in the archive and shown, "
            'byte for byte the file uploaded. The copy made with Message_ShowDeletedStatus on was '
            'not exercised, and would show as an earlier version. Deleted is _deletedAt of a trash '
            'row. Sender and Sender Name are u.username and u.name as stored on the message. The '
            'server can rewrite u.username on existing messages (Messages.ts line 1251), so it is '
            'not necessarily the name at sending time. Message is msg. Message Type is t as stored '
            'and is blank for an ordinary message; in round 1 the server wrote uj in the general '
            'channel as each of the 4 scripted user accounts was created (each uj row falls within '
            'the request that created that user; users added to field-team when it was created got '
            'none), ul when a user left a room, room_changed_topic and room_changed_description when'
            ' those were set (their msg is the new value), message_pinned for a pin and discussion-'
            'created for a discussion. Round 4 adds a uj row for rocket.cat, written when the '
            'incoming webhook first posted in general, and the types user-added-room-to-team, added-'
            'user-to-team, removed-user-from-team and user-converted-to-channel, one row each. '
            'Thread Parent is tmid, the Message ID of the message a thread reply belongs to, and '
            'Thread Replies is tcount on that parent. Reactions lists each emoji with the usernames '
            'under it. Pinned shows yes for a stored pinned true. Starred By lists the users in '
            'starred, resolved through users; Mentions lists mentions[].username. Attachment lists '
            'the names in file and files. Media is the file itself, its type detected from its bytes'
            ' where it can be (the PNG files were, the text file was not), read from the GridFS '
            'bucket rocketchat_uploads (the .files and .chunks collections) by the file _id the '
            'message records, which is also the _id of the rocketchat_uploads record and of the '
            'GridFS file in the sample. A file is only in the archive when the server stored uploads'
            ' in GridFS, the default (FileUpload_Storage_Type, apps/meteor/server/settings/file-'
            'upload.ts line 89); a FileSystem or AmazonS3 store leaves Media blank. In round 1, with'
            ' edit history off, deleting a message with a file removed the upload record and the '
            'file outright: the deleted photo message is in the trash with its Attachment name, and '
            "its Media is blank. Room is the room's fname, then name, then for a direct message the "
            'usernames of its members, looked up in rocketchat_room and in the trash. The 2 files '
            'shown in the sample are byte for byte the files that were uploaded. In round 1, 24 live'
            ' and 5 deleted message rows: a text message and a photo message deleted by their '
            'senders, the only message of a room that was then deleted, and the direct message and '
            'the general channel join message of a user who was then deleted. Round 2 has 29 live '
            'rows, the same 5 deleted ones and 2 earlier versions; round 3 adds the 2 hidden deleted'
            ' messages. Encryption is content.algorithm of an E2EE message, which the typings give '
            'the type e2e and a content holding the ciphertext (IMessage/IMessage.ts lines 124, 242 '
            'and 378). A message with ciphertext and no algorithm shows yes; none in the sample. '
            'Message is msg as stored, which was empty on these rows in round 2, and the ciphertext,'
            ' initialization vector and key id are not reported. In round 2 the 3 messages sent in '
            'encrypted rooms from the web client show rc.v2.aes-sha2 and a blank Message, and the '
            'server wrote room_e2e_enabled, with the username of the user who turned encryption on '
            'as msg, when bob turned it on for his direct message with alice. Encryption and Version'
            " Of are blank on every row of round 1. Archive is the archive's path in the extraction,"
            ' with the database name in brackets when it is not rocketchat; it keeps rows from '
            'several archives apart. Archive held one value on every row of the sample. Conversation'
            ' Key is Archive and Room ID together; the conversation view groups by it, so one room '
            'found in two archives shows as two conversations. Via Integration is the name of the '
            'integration whose _id is in bot.i. The incoming webhook endpoint writes it '
            '(apps/meteor/server/api/webhooks.ts line 314; the field is typed at '
            'IMessage/IMessage.ts line 210); when no integration with that _id is in the archive, '
            'the id is shown as stored, and other writers of bot were not searched. a message posted'
            " through an incoming webhook carries it and shows the webhook's Posts As user as "
            'Sender. In round 4 one message, posted through the incoming webhook, shows it; Via '
            'Integration is blank on every other row and on every row of rounds 1 to 3.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 29 rows (24 live, 5 deleted)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 29 rows (24 live, 5 deleted)',
            'rocketchat_server_9_0_0_known_data_r2': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 36 rows (29 live, 5 deleted, 2 earlier '
                'versions)'
            ),
            'rocketchat_server_9_0_0_known_data_r2_gzip': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 36 rows (29 live, 5 deleted, 2 earlier '
                'versions)'
            ),
            'rocketchat_server_9_0_0_known_data_r3': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 38 rows (29 live, 5 deleted, 2 earlier '
                'versions, 2 hidden deleted)'
            ),
            'rocketchat_server_9_0_0_known_data_r4': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 46 rows (36 live, 6 deleted, 2 earlier '
                'versions, 2 hidden deleted)'
            ),
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'messages',
        'data_views': {
            'conversation': {
                'conversationDiscriminatorColumn': 'Conversation Key',
                'conversationLabelColumn': 'Room',
                'timeColumn': 'Sent',
                'senderColumn': 'Sender',
                'textColumn': 'Message',
                'mediaColumn': 'Media',
            },
        },
    },
    'rocketChatServerRooms': {
        'name': 'Rocket.Chat Server - Rooms',
        'description': (
            'Rooms in a Rocket.Chat server database backup (mongodump archive), live ones and '
            "deleted ones still in the server's trash collection: type, name, creator, members of "
            'direct messages, counts, topic and description.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. Rows marked "Deleted '
            '(rocketchat__trash)" in Record Origin come from the rocketchat__trash collection: when '
            'Rocket.Chat deletes a record of a model that was given the trash collection (messages, '
            'rooms, subscriptions and users among them, apps/meteor/server/models.ts), it first '
            'copies it there with _deletedAt and __collection__ added '
            '(packages/models/src/models/BaseRaw.ts lines 330 to 340 at the same commit). That '
            'collection carries a TTL index that removes a record 30 days after _deletedAt (Trash.ts'
            ' line 18). A deletion older than that at the time of the dump is not expected to be '
            "there; this was not exercised: the sample's deletions were under a minute old at the "
            'round 1 dump and about 7 hours old at the round 2 dump. The samples are one Rocket.Chat'
            ' 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four points. Round'
            ' 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. Room Type is the meaning '
            'with t as stored in brackets: RoomType.ts allows c, d, p and l, which the type guards '
            'in IRoom.ts (packages/core-typings/src) name public (line 192), private (193), direct '
            'message (204) and omnichannel (384); a value outside those is shown as stored. One row '
            'per document of rocketchat_room, and per trash document whose __collection__ is room. '
            'Created is ts; IRoom does not say what ts marks. In the sample it falls within the '
            'request that created the room for all 7 rooms the script created in rounds 1 and 2 and '
            'the 2 created in round 4; general was not made by the script: its ts is 65 seconds '
            'before the first scripted step. Last Message is lm. Deleted is _deletedAt. Name is name'
            " and Display Name is fname; a discussion's name is a generated id and its fname the "
            'title given to it. Creator is u.username; a direct message room has none. Members is '
            'the usernames list, which in the sample only direct message rooms hold. Users is '
            'usersCount and Messages is msgs. Topic and Description are topic and description as '
            "stored; the discussion's topic held the name of the room it was started in. Parent Room"
            ' is prid, the room a discussion was started in, shown by its name. Read Only shows yes '
            'for a stored ro true; no room in the sample was read only, so it is blank on every row.'
            ' In round 1, 6 live rooms (the default general channel, a channel, a discussion, a '
            'private group, a direct message and a group direct message) and 2 deleted ones: a '
            'channel deleted by its owner and the direct message of a deleted user. Archive is the '
            "archive's path in the extraction, with the database name in brackets when it is not "
            'rocketchat; it keeps rows from several archives apart. Archive held one value on every '
            'row of the sample. Encrypted shows yes for a stored encrypted true (IRoom.ts line 25). '
            'In round 2 it is yes on 2 rows: secure-ops, created in the web client with Encrypted '
            'switched on, and the direct message of alice and bob after bob turned encryption on; '
            'round 2 has 7 live and 2 deleted rooms. Encrypted is blank on every row of round 1. '
            'Team is the name of the team in teamId and Team Main Room shows yes for a stored '
            "teamMain true (IRoom.ts lines 51 and 52). In round 4 the team's own room and field-"
            'team, added to the team, show the team; Team and Team Main Room are blank on every row '
            'of rounds 1 to 3.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 8 rows (6 live, 2 deleted)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 8 rows (6 live, 2 deleted)',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 9 rows (7 live, 2 deleted)',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 9 rows (7 live, 2 deleted)',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 9 rows (7 live, 2 deleted)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 11 rows (8 live, 3 deleted)',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'message-circle',
    },
    'rocketChatServerMemberships': {
        'name': 'Rocket.Chat Server - Room Memberships',
        'description': (
            'Who belonged to which room in a Rocket.Chat server database backup (mongodump archive),'
            " including ended memberships still in the server's trash collection: join time, last "
            'seen, unread count.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. Rows marked "Deleted '
            '(rocketchat__trash)" in Record Origin come from the rocketchat__trash collection: when '
            'Rocket.Chat deletes a record of a model that was given the trash collection (messages, '
            'rooms, subscriptions and users among them, apps/meteor/server/models.ts), it first '
            'copies it there with _deletedAt and __collection__ added '
            '(packages/models/src/models/BaseRaw.ts lines 330 to 340 at the same commit). That '
            'collection carries a TTL index that removes a record 30 days after _deletedAt (Trash.ts'
            ' line 18). A deletion older than that at the time of the dump is not expected to be '
            "there; this was not exercised: the sample's deletions were under a minute old at the "
            'round 1 dump and about 7 hours old at the round 2 dump. The samples are one Rocket.Chat'
            ' 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four points. Round'
            ' 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. Room Type is the meaning '
            'with t as stored in brackets: RoomType.ts allows c, d, p and l, which the type guards '
            'in IRoom.ts (packages/core-typings/src) name public (line 192), private (193), direct '
            'message (204) and omnichannel (384); a value outside those is shown as stored. One row '
            'per document of rocketchat_subscription, the record Rocket.Chat keeps for each user in '
            'each room, and per trash document whose __collection__ is subscription. Joined is ts '
            '(ISubscription.ts line 16); in round 1 it falls within the request that created the '
            'room, or for general the request that created the user. The 2 memberships added in '
            "round 2 carry the room's Created time. Last Seen is ls (line 23), which ISubscription "
            'does not explain; in round 1 it is set on 8 of 14 live rows (9 of 16 in round 2), and '
            "on bob's row of the direct message it falls within the request in which bob marked that"
            ' room read; in round 2 that row holds a later time, after bob sent a message there. '
            'Removed is _deletedAt of a trash row. When a user left a room, or a room or user was '
            'deleted, the server moved the membership to the trash: in the sample that is carol '
            'leaving field-team (Removed falls within that request), the 2 members of the deleted '
            "channel, the deleted user's 2 memberships and carol's membership of their direct "
            'message: in round 1, 14 live and 6 removed rows; round 2 adds the 2 memberships of '
            'secure-ops. User is u.username. Unread is unread (line 21). Alert and Open (lines 20 '
            'and 15) show yes for a stored true; Open held yes on every row of the sample. Roles '
            'lists roles (line 42), such as owner. Room is resolved as in Rocket.Chat Server - '
            "Messages, falling back to the subscription's own fname and name. Archive is the "
            "archive's path in the extraction, with the database name in brackets when it is not "
            'rocketchat; it keeps rows from several archives apart. Archive held one value on every '
            'row of the sample. Holds Room Key shows yes when the membership stores E2EKey '
            "(ISubscription.ts line 46), the room's key encrypted for that member "
            '(apps/meteor/client/lib/e2ee/rocketchat.e2e.room.ts lines 256 and 325), which is not '
            'reported. In round 2 it is yes on 3 rows: alice and bob in their direct message and '
            "alice in secure-ops; bob's membership of secure-ops stores no E2EKey. It stores "
            'E2ESuggestedKey (line 47), which is not reported, and he never opened that room. Holds '
            'Room Key is blank on every row of round 1.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 20 rows (14 live, 6 removed)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 20 rows (14 live, 6 removed)',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 22 rows (16 live, 6 removed)',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 22 rows (16 live, 6 removed)',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 22 rows (16 live, 6 removed)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 28 rows (19 live, 9 removed)',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'users',
    },
    'rocketChatServerUsers': {
        'name': 'Rocket.Chat Server - Users',
        'description': (
            'User accounts in a Rocket.Chat server database backup (mongodump archive), live ones '
            "and deleted ones still in the server's trash collection: username, name, email "
            'addresses, creation and last login, status, roles.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. Rows marked "Deleted '
            '(rocketchat__trash)" in Record Origin come from the rocketchat__trash collection: when '
            'Rocket.Chat deletes a record of a model that was given the trash collection (messages, '
            'rooms, subscriptions and users among them, apps/meteor/server/models.ts), it first '
            'copies it there with _deletedAt and __collection__ added '
            '(packages/models/src/models/BaseRaw.ts lines 330 to 340 at the same commit). That '
            'collection carries a TTL index that removes a record 30 days after _deletedAt (Trash.ts'
            ' line 18). A deletion older than that at the time of the dump is not expected to be '
            "there; this was not exercised: the sample's deletions were under a minute old at the "
            'round 1 dump and about 7 hours old at the round 2 dump. The samples are one Rocket.Chat'
            ' 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four points. Round'
            ' 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. One row per document of '
            'users, and per trash document whose __collection__ is users. Created is createdAt, Last'
            ' Login is lastLogin and Deleted is _deletedAt. Emails lists emails[].address, with '
            '(verified) after an address whose stored verified flag is true. Status is status as '
            'stored (offline for every scripted user when the dump was taken), Status Text the '
            'custom text the user set (one user set one), Roles the roles list, Active the stored '
            'active flag (yes or no; Active held yes on every row of the sample, the deleted user '
            'included) and Type the stored type: in the sample user, and bot for the built-in '
            'rocket.cat account. UTC Offset is utcOffset as stored (IUser.ts line 228, which does '
            'not give its unit); in round 1 only the two accounts created at setup carry it, 0 on '
            'both; in round 2 the two users who signed in to the web client also carry it, -5 on '
            'both. The services field is not reported: it holds the password hash and login tokens. '
            'In the sample 5 live users (rocket.cat, the admin and three users) and 1 deleted user; '
            "the deleted user's trash row keeps its username, name, email and roles. Archive is the "
            "archive's path in the extraction, with the database name in brackets when it is not "
            'rocketchat; it keeps rows from several archives apart. Archive held one value on every '
            'row of the sample. E2EE Keys shows yes when the user record stores an E2EE public key '
            '(e2e, IUser.ts lines 247 to 249), which the web client created at a round 2 sign-in; '
            'the keys themselves are not reported. In round 2 it is yes for alice and bob, the two '
            'users who signed in to the web client. E2EE Keys is blank on every row of round 1. '
            'Profile Picture is the picture stored for the user: the file in the GridFS bucket '
            'rocketchat_avatars named by the rocketchat_avatars record with that userId (Avatars.ts '
            'line 9 names the collection avatars). With no matching record, Profile Picture is '
            'blank. A picture whose record names a userId found in neither users nor the trash, and '
            'a file in the bucket that no record names, each get a row of their own with Record '
            'Origin "File only (no matching record)", the userId as User ID where there is one, and '
            'the other columns blank; none in the sample. A record that carries contactId, which '
            "newer servers use for an address book contact's photo, is skipped. The server resizes a"
            ' profile picture to Accounts_AvatarSize when Accounts_AvatarResize is on '
            '(apps/meteor/server/lib/media/file-upload/lib/FileUpload.ts lines 224 to 250; on and '
            '200 on the sample server). In round 4 alice uploaded a 32 by 32 picture and the stored '
            'one is 200 by 200, so it is not the uploaded file byte for byte. In round 4 alice and '
            'the built-in rocket.cat account have one; Profile Picture is blank on the other rows. '
            'In rounds 1 to 3 only rocket.cat has one.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 6 rows (5 live, 1 deleted)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 6 rows (5 live, 1 deleted)',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 6 rows (5 live, 1 deleted)',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 6 rows (5 live, 1 deleted)',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 6 rows (5 live, 1 deleted)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 6 rows (5 live, 1 deleted)',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'user',
    },
    'rocketChatServerUploads': {
        'name': 'Rocket.Chat Server - Uploads',
        'description': (
            'Files uploaded to a Rocket.Chat server, from a database backup (mongodump archive): '
            'uploader, room, name, type, size, description, and the file itself when the archive '
            'holds it.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. The samples are one '
            'Rocket.Chat 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four '
            'points. Round 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. One row per document of '
            'rocketchat_uploads, then one row per file of the GridFS bucket rocketchat_uploads that '
            'no upload record names (Record Origin "GridFS only"; none in the sample). Uploaded is '
            'uploadedAt, or for a GridFS-only file its uploadDate. Uploader is userId resolved '
            'through users and the trash. File Name, Type, Size and Description are name, type, size'
            ' and description as stored; on a GridFS-only row they are filename, contentType and '
            'length from the .files record, and Description is blank. Stored In is store, the upload'
            ' store that holds the bytes; Stored In held one value on every row of the sample, '
            'GridFS:Uploads. On a GridFS-only row it is the word GridFS, written by this artifact. '
            'Media is the file assembled from rocketchat_uploads.chunks in chunk order, checked '
            'against the length in rocketchat_uploads.files, with its type detected from its bytes '
            'where it can be (the PNG files were, the text file was not; Type is the type the server'
            ' stored); a file with no .files record, no chunks, a gap in its chunk numbers, or '
            'chunks that do not add up to that length is logged and left blank, so a file cut off by'
            ' a truncated archive is not shown as whole. The failure cases were not exercised. An '
            'upload record marked _hidden shows Record Origin "Deleted (hidden, history kept)": with'
            ' edit history on, deleting a message marks its upload that way and keeps the file '
            '(deleteMessage.ts lines 55 to 66). In round 3 the deleted green photo is such a row, '
            'and its file is shown. Media is blank when the store is not GridFS, because the bytes '
            'are then outside the database. With edit history off, upload records are not copied to '
            'the trash: the server builds the uploads model without it (apps/meteor/server/models.ts'
            ' line 165). In round 1 the upload of the deleted message is gone from '
            'rocketchat_uploads and from the GridFS bucket and is not in the trash, so 2 of the 3 '
            'uploads made are here, and both files are byte for byte the files uploaded. Archive is '
            "the archive's path in the extraction, with the database name in brackets when it is not"
            ' rocketchat; it keeps rows from several archives apart. Archive held one value on every'
            ' row of the sample.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 2 rows',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 2 rows',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 2 rows',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 2 rows',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 3 rows (2 live, 1 hidden deleted)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 3 rows (2 live, 1 hidden deleted)',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'paperclip',
    },
    'rocketChatServerLogins': {
        'name': 'Rocket.Chat Server - Logins',
        'description': (
            'Login sessions recorded by a Rocket.Chat server, from a database backup (mongodump '
            'archive): user, login and logout times, IP address, host and device.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. The samples are one '
            'Rocket.Chat 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four '
            'points. Round 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. One row per document of '
            'rocketchat_sessions, following ISession.ts (packages/core-typings/src). Login is '
            'loginAt, Last Activity lastActivityAt, Logout logoutAt and Closed closedAt. User is '
            'userId resolved through users and the trash, which names a deleted user too. IP is ip '
            'and Host is host as the server recorded them. Device is device.name, device.version and'
            ' device.os.name when present. Type is type (session, computed-session or user_daily per'
            ' ISession.ts). Logout By is logoutBy resolved to a username. In round 1, Type held '
            'session on every row: 5 rows, one per login the script made over the REST API with '
            "Python's urllib: Host held one value on every row, localhost:3000, the address the "
            'script called, IP held one value on every row, 172.18.0.1, the gateway of the Docker '
            "network the server container ran on (recorded in the sample's kit), and Last Activity, "
            'Logout, Closed, Device and Logout By are blank on every row. In round 2 there are 31 '
            'rows: 11 of type session, 19 of type computed-session and 1 of type user_daily. The 5 '
            'round 1 logins and the other logins made on the day before the dump appear only as '
            'computed-session rows, and each of the 7 scripted logins appears as two computed-'
            'session rows, one with Last Activity and one without. On the day of the dump there are '
            '4 session rows with IP 172.18.0.1, Host localhost:3000 and no Device, against 3 sign-'
            'ins in the browser step notes, and 7 session rows with Device Chrome 156.0.8078 Mac OS,'
            ' a blank IP and Host 10.211.55.7:3000. The server records a device only for a login '
            'made with a stored login token (apps/meteor/server/hooks/sauMonitorHooks.ts lines 21 to'
            ' 36, apps/meteor/server/lib/statistics/lib/SAUMonitor.ts lines 171 to 179); what '
            'triggered each of those logins was not logged. The 7 rows with a Device carry Logout, '
            'Closed and Last Activity, and Logout By names the user who logged out. The one sign-in '
            "made at the server's LAN address directly wrote a row with IP 10.211.55.2, the address "
            'of the computer the browser ran on, on the Parallels network to the server (recorded in'
            " the sample's kit). So IP is the address the server saw: through the SSH tunnel and the"
            " container network in the sample it was not the user's own, and it can be blank; a "
            'reverse proxy was not exercised. The user_daily row shows only its user here; its day, '
            'device list and session count are not reported. Round 3 adds 2 session rows, one for '
            'each of its 2 scripted logins (the first run of its script stopped after logging in). '
            "The session id and login token are not reported. Archive is the archive's path in the "
            'extraction, with the database name in brackets when it is not rocketchat; it keeps rows'
            ' from several archives apart. Archive held one value on every row of the sample.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 5 rows',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 5 rows',
            'rocketchat_server_9_0_0_known_data_r2': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 31 rows (11 session, 19 computed-session, 1 '
                'user_daily)'
            ),
            'rocketchat_server_9_0_0_known_data_r2_gzip': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 31 rows (11 session, 19 computed-session, 1 '
                'user_daily)'
            ),
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 33 rows',
            'rocketchat_server_9_0_0_known_data_r4': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 43 rows (23 session, 19 computed-session, 1 '
                'user_daily)'
            ),
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'login',
    },
    'rocketChatServerEvents': {
        'name': 'Rocket.Chat Server - Server Events',
        'description': (
            'Events a Rocket.Chat server recorded in its server events collection, from a database '
            'backup (mongodump archive): logins, failed logins and setting changes, with the time, '
            'the user, the address the server recorded, and for a setting change who or what changed'
            ' which setting from what value to what. Other event types in the collection are listed '
            'too.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. The samples are one '
            'Rocket.Chat 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four '
            'points. Round 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. One row per document of '
            'rocketchat_server_events, the collection the ServerEvents model names server_events '
            '(packages/models/src/models/ServerEvents.ts line 16 in RocketChat/Rocket.Chat at '
            "756135f4a99535b1bbc1f7e3779a1035dbd20450, the 9.0.0 tag, the version of the sample's "
            'server; the fields follow packages/core-typings/src/IServerEvent.ts lines 15 to 53 '
            'there, and every path below is at that commit). Rows are in time order within each '
            'archive. Time is ts. Event is t as stored. In 9.0.0 the writers found in the server '
            'code are login and failed-login-attempt '
            '(apps/meteor/server/lib/auth/restrictLoginAttempts.ts lines 147 to 173), '
            'settings.changed (apps/meteor/server/settings/lib/auditedSettingUpdates.ts), '
            'user.changed (apps/meteor/server/lib/auditServerEvents/userChanged.ts) and, from the '
            'enterprise ABAC package, events named abac.* (ee/packages/abac/src/audit.ts); other '
            'parts of the repository were not searched. Login and failed-login-attempt rows are '
            'written only while the setting Block_Multiple_Failed_Logins_Enabled is on '
            '(apps/meteor/server/hooks/auth/login.ts lines 11 to 30), which it is by default '
            '(apps/meteor/server/settings/accounts.ts line 101), and a failed login whose error is '
            'totp-required or error-login-blocked-for-user, or that carries no error code, is not '
            'written (login.ts lines 9 and 15). So a server with no login rows may still have had '
            'logins. User and User ID are u.username and u._id. For an event by a user, the audit '
            'writer copies the acting user into u (ServerEvents.ts lines 101 to 115). When u has no '
            'username, User falls back to actor.username, and when u has no _id, User ID falls back '
            'to actor._id, for a user actor only. For a failed login the writer takes the username '
            'from the matched user, or else from the username field of the login request '
            '(restrictLoginAttempts.ts lines 148 to 151), so an attempt on an account that does not '
            'exist would show the username sent in the request, when one was sent, with no User ID; '
            "that case was not in the sample. IP is ip: for a login, the connection's client address"
            ' or else its x-real-ip header (apps/meteor/server/lib/getClientAddress.ts lines 3 to '
            '11); for an event by a user, the address the caller put in actor.ip, which the writer '
            'copies into ip and which is not reported separately. The audit writer stores 0.0.0.0 '
            'when there is no user address (ServerEvents.ts lines 112 and 113), and the ABAC events '
            'pass 0.0.0.0 for a user too (audit.ts line 47 and after); IP is left blank for 0.0.0.0,'
            ' as it is for a stored null. Actor Type is actor.type (user, system or app, with the '
            "app's id after app), Reason is actor.reason and User Agent is actor.useragent; login "
            'and failed-login-attempt rows have no actor. For settings.changed, Setting, Previous '
            'Value and Current Value are the id, previous and current entries of data. Setting is '
            'the id as stored. The two values are written as JSON, so text is quoted, an empty text '
            'shows as "", true, false, numbers and null are not quoted, a date shows as its UTC time'
            ' in quotes and binary as quoted hex. The server masks the value of a password setting, '
            'or of a text or code setting marked secret, before writing it. A value longer than '
            'eight characters keeps its first three and the rest become asterisks, a shorter value '
            'becomes all asterisks, and an empty value is left as it is (auditedSettingUpdates.ts '
            'lines 12 to 40); the report shows the value as stored. A settings.changed row is '
            'written only where the server changes a setting through those audited functions; '
            'whether every way of changing a setting does was not established. Details holds any '
            'other data entries, one key: JSON value per line. That is where user.changed (user, '
            'user_data and operation, with credentials masked by the server per userChanged.ts lines'
            ' 5 to 18, applied at lines 34 to 122) and abac.* events would go. Neither was in the '
            'sample, so Details held no value on any row and that path is source-verified but '
            'unexercised. In round 1 there are 9 rows: 5 login, one per scripted REST login, each '
            'with the gateway address of the Docker network the server container ran on (recorded in'
            " the sample's kit), and, before them, 4 settings.changed rows by the system actor with "
            'a blank IP (stored 0.0.0.0) and Reason updateFingerprint (2), updateRestrictionSetting '
            'and cacheValueInSettings reset. One of those settings, '
            'Cloud_Workspace_Supported_Versions_Token, is a secret setting '
            '(apps/meteor/server/settings/setup-wizard.ts line 1212), and its Current Value is '
            'stored masked. No setting was changed by a user in round 1, so User Agent held no value'
            ' on any of its rows. Round 2 has 31 rows: 23 login, 1 failed-login-attempt and 7 '
            'settings.changed. Two settings.changed rows are the scripted changes of '
            'Message_KeepHistory and E2E_Enable from false to true, with Actor Type user, the admin '
            "account as User, the Docker gateway address as IP and the script's HTTP client (Python "
            "urllib) as User Agent; the other 5 are the system actor's. The failed-login-attempt row"
            ' is one test user, with the Docker gateway address, during the web client step. The '
            'step notes do not record a failed sign-in; the next row is a login by the same user '
            'about 30 seconds later. Of the 23 logins, 11 have the Docker gateway address, 1 has the'
            " LAN address of the computer the browser ran on (the sign-in made at the server's LAN "
            "address directly, recorded in the sample's kit) and 11 have a blank IP (stored null). "
            'Five of the blank-IP rows follow a login by the same user with an IP 9 to 16 ms '
            'earlier: after the LAN sign-in and after each of 4 logins with the gateway address made'
            ' during the browser step, where the step notes record 3 sign-ins through the SSH '
            'tunnel. The other 6 stand alone. What writes the blank-IP row was not established, so '
            'one login row is not one sign-in by a person. Round 3 adds 2 login rows, one for each '
            'of its 2 scripted logins, with the Docker gateway address. So IP is the address the '
            'server saw. In the sample, connections made from the Docker host (the scripts and the '
            "SSH tunnel) show the Docker network's gateway address, the sign-in from another "
            "computer on the LAN shows that computer's address, and IP can be blank. A reverse proxy"
            ' was not exercised. The event id and _updatedAt are not reported; _updatedAt was the '
            "same as ts or 1 ms later on every document in the sample. Archive is the archive's path"
            ' in the extraction, with the database name in parentheses when it is not rocketchat; it'
            ' keeps rows from several archives apart. Archive held one value on every row of the '
            'sample.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 9 rows (5 login, 4 settings.changed)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 9 rows (5 login, 4 settings.changed)',
            'rocketchat_server_9_0_0_known_data_r2': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 31 rows (23 login, 1 failed-login-attempt, 7 '
                'settings.changed)'
            ),
            'rocketchat_server_9_0_0_known_data_r2_gzip': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 31 rows (23 login, 1 failed-login-attempt, 7 '
                'settings.changed)'
            ),
            'rocketchat_server_9_0_0_known_data_r3': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 33 rows (25 login, 1 failed-login-attempt, 7 '
                'settings.changed)'
            ),
            'rocketchat_server_9_0_0_known_data_r4': (
                'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 43 rows (35 login, 1 failed-login-attempt, 7 '
                'settings.changed)'
            ),
        },
        'paths': ('*.archive', '*.archive.gz'),
        'multiline_columns': ('Details',),
        'output_types': 'standard',
        'artifact_icon': 'shield-check',
    },
    'rocketChatServerTeams': {
        'name': 'Rocket.Chat Server - Teams',
        'description': (
            'Teams on a Rocket.Chat server, from a database backup (mongodump archive): name, type, '
            'creator, main room, other rooms and members.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. The samples are one '
            'Rocket.Chat 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four '
            'points. Round 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. In '
            'packages/models/src/models, Team.ts line 9 names the collection team. One row per '
            'document of rocketchat_team, following ITeam.ts (packages/core-typings/src). Created is'
            ' createdAt and Created By is createdBy.username (lines 18 and 19). Team Type is the '
            'meaning with type as stored in brackets: the TeamType enum in ITeam.ts names 0 PUBLIC '
            'and 1 PRIVATE (lines 8 and 9); another value is shown as stored. Main Room is roomId, '
            "the team's own room, shown by name. Other Rooms lists the live rooms whose teamId is "
            "the team's and that are not its main room (IRoom.ts lines 51 and 52); a deleted room in"
            ' the trash is not listed. Members lists the users in rocketchat_team_member for the '
            "team and Member Count counts them. Rocket.Chat does not give this collection's model "
            'the trash collection (apps/meteor/server/models.ts lines 93 to 166), so a record '
            'deleted on the server is gone: in round 4 a second team was created and deleted, and it'
            ' is in neither rocketchat_team nor the trash; its main room and the memberships of that'
            ' room did go to the trash and show in Rocket.Chat Server - Rooms and Room Memberships. '
            'In round 4, 1 row: a private team with 2 members and field-team added to it.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 1 row',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'users-group',
    },
    'rocketChatServerTeamMembers': {
        'name': 'Rocket.Chat Server - Team Members',
        'description': (
            'Who belongs to which team on a Rocket.Chat server, from a database backup (mongodump '
            'archive): when they were added, their roles and who added them.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. The samples are one '
            'Rocket.Chat 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four '
            'points. Round 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. In '
            'packages/models/src/models, TeamMember.ts line 20 names the collection team_member. One'
            ' row per document of rocketchat_team_member (ITeam.ts lines 23 to 27). Added is '
            'createdAt, User is userId resolved through users and the trash, Roles lists roles (such'
            ' as owner) and Added By is createdBy.username. Rocket.Chat does not give this '
            "collection's model the trash collection (apps/meteor/server/models.ts lines 93 to 166),"
            ' so a record deleted on the server is gone: in round 4 carol was added to the team and '
            'then removed, and her team membership is in neither collection; her membership of the '
            "team's main room went to the trash and shows in Rocket.Chat Server - Room Memberships. "
            "In round 4, 2 rows: the team's creator, with the owner role, and the member added when "
            'the team was created.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 2 rows',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'user-plus',
    },
    'rocketChatServerModerationReports': {
        'name': 'Rocket.Chat Server - Moderation Reports',
        'description': (
            'Reports users filed about a message or another user on a Rocket.Chat server, from a '
            'database backup (mongodump archive): who reported what, when and why, with the reported'
            ' message.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. The samples are one '
            'Rocket.Chat 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four '
            'points. Round 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. In '
            'packages/models/src/models, ModerationReports.ts line 17 names the collection '
            'moderation_reports. One row per document of rocketchat_moderation_reports, following '
            'IModerationReport.ts (packages/core-typings/src). Reported is ts and Reported By is '
            'reportedBy.username (lines 11 and 12). Report Type is message when the report holds a '
            'message (line 7) and user when it holds reportedUser (line 9). Reported User is the '
            "username of the message's sender, or of reportedUser. Description is the reporter's "
            'text (line 10). Reported Message, Message Sent and Message ID come from the copy of the'
            " message stored in the report. Room is that copy's rid, shown by the room's name. The "
            'model has no method that rewrites the stored copy (ModerationReports.ts), so it is '
            'expected to stay as it was when reported; a later edit or deletion of the message was '
            'not exercised. Hidden shows yes for a stored _hidden true (line 24). Rocket.Chat does '
            "not give this collection's model the trash collection (apps/meteor/server/models.ts "
            'lines 93 to 166), so a record deleted on the server is gone: no report was deleted in '
            "the sample. In round 4, 2 rows: bob reporting a message of carol's, and alice reporting"
            ' the user carol. Hidden is blank on every row of the sample.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 2 rows (1 message, 1 user)',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'flag',
    },
    'rocketChatServerDataExports': {
        'name': 'Rocket.Chat Server - Data Exports',
        'description': (
            'Requests by users to download their own data from a Rocket.Chat server, from a database'
            ' backup (mongodump archive): who asked, when, the status, and the export file itself '
            'when the archive holds it.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. The samples are one '
            'Rocket.Chat 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four '
            'points. Round 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. In '
            'packages/models/src/models, ExportOperations.ts line 9 and UserDataFiles.ts line 9 name'
            ' the collections export_operations and user_data_files. One row per document of '
            'rocketchat_export_operations (Record Origin Live), then one row per export file that no'
            ' export request names, from rocketchat_user_data_files or the GridFS bucket '
            'rocketchat_userDataFiles (Record Origin "File only (no matching record)", with the '
            "file's user, name, size and the file itself where the records give them); none in the "
            'sample. following IExportOperation.ts (packages/core-typings/src). Requested is '
            'createdAt (line 29), User is userId resolved through users (line 31), Status is status '
            'as stored (line 19), Full Export is fullExport (line 30) and Last Updated is '
            '_updatedAt, the last change to the record. File Name and File Size come from the '
            'rocketchat_user_data_files record named by fileId (line 22); File Name is the stored '
            'name with its percent-encoding decoded. Export File is that file, read from the GridFS '
            'bucket rocketchat_userDataFiles in the same way as uploads. The server processes '
            'requests every UserData_ProcessingFrequency minutes '
            '(apps/meteor/server/cron/userDataDownloads.ts line 21; 2 on the sample server). A new '
            'request is stored as pending (apps/meteor/server/meteor-'
            'methods/platform/requestDataDownload.ts line 86), which the API returned in round 4. A '
            'dump taken before or during processing was not exercised; it would show pending or one '
            'of the working statuses the processor writes. Rocket.Chat does not give this '
            "collection's model the trash collection (apps/meteor/server/models.ts lines 93 to 166),"
            ' so a record deleted on the server is gone: no export was deleted in the sample. In '
            "round 4, 1 row: bob's request, completed, not a full export, with its zip file shown. "
            'Record Origin held one value on that row, Live.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 1 row',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'download',
    },
    'rocketChatServerIntegrations': {
        'name': 'Rocket.Chat Server - Integrations',
        'description': (
            'Incoming and outgoing webhooks set up on a Rocket.Chat server, from a database backup '
            '(mongodump archive): name, type, channel, the user it posts as, the addresses it sends '
            'to, and who set it up.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. The samples are one '
            'Rocket.Chat 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four '
            'points. Round 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. In '
            'packages/models/src/models, Integrations.ts line 15 names the collection integrations. '
            'One row per document of rocketchat_integrations, following IIntegration.ts '
            '(packages/core-typings/src). Created is _createdAt and Created By is '
            '_createdBy.username (lines 8 and 9); Updated is _updatedAt and Updated By is '
            '_updatedBy.username. Name, Type, Event and Posts As are name, type, event and username '
            'as stored. Channel, URLs and Trigger Words are the stored lists, joined with commas. '
            'Enabled shows yes or no for a stored true or false. Script Enabled shows yes for a '
            'stored true and is blank otherwise. An outgoing webhook calls its URLs when its event '
            'fires; for sendMessage that is a message in its channel that matches its trigger words.'
            ' An incoming one lets anyone holding its address and token post as the Posts As user, '
            'into its channel unless the integration allows another destination '
            '(apps/meteor/server/api/webhooks.ts lines 310, 402 and 415). The token and any script '
            "are not reported. Rocket.Chat does not give this collection's model the trash "
            'collection (apps/meteor/server/models.ts lines 93 to 166), so a record deleted on the '
            'server is gone: no integration was deleted in the sample. In round 4, 2 rows: an '
            'incoming webhook that posts as rocket.cat in general, and an outgoing webhook on field-'
            'team with trigger word dispatch, pointed at an address that refused the connection. '
            'Script Enabled is blank on both rows: both store scriptEnabled false.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 2 rows (1 incoming, 1 outgoing)',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'webhook',
    },
    'rocketChatServerIntegrationCalls': {
        'name': 'Rocket.Chat Server - Integration Calls',
        'description': (
            'Runs of an outgoing webhook recorded by a Rocket.Chat server, from a database backup '
            '(mongodump archive): when, the URL called, how far the run got, and the message text '
            'and user it sent.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. Times are BSON '
            'dates, which MongoDB stores as milliseconds since 1970 in UTC. The samples are one '
            'Rocket.Chat 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four '
            'points. Round 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. In '
            'packages/models/src/models, IntegrationHistory.ts line 9 names the collection '
            'integration_history. One row per document of rocketchat_integration_history, following '
            'IIntegrationHistory.ts (packages/core-typings/src). Called is _createdAt. Integration '
            'is the name of the integration whose _id the record holds. Event, Trigger Word, URL and'
            ' Step are event, triggerWord, url and step as stored. Sent User, Sent Channel, Sent '
            'Text and Sent Message ID are user_name, channel_name, text and message_id from '
            'httpCallData, the data sent to the URL; the token in it is not reported. Error is the '
            "message of httpError; when there is none and the record's error flag is set, Error "
            'shows yes (no error message stored), a path that was not exercised. Response is '
            'httpResult, which the server stores as JSON text '
            '(apps/meteor/server/lib/integrations/lib/updateHistory.ts line 74). Rocket.Chat does '
            "not give this collection's model the trash collection (apps/meteor/server/models.ts "
            'lines 93 to 166), so a record deleted on the server is gone: none was deleted in the '
            'sample. The collection also carries a TTL index that removes a record 30 days after its'
            ' _updatedAt (packages/models/src/models/IntegrationHistory.ts line 15), so older runs '
            "are not expected to be there; this was not exercised, as the sample's one record was "
            'about 2 minutes old at the dump. In round 4, 1 row: the outgoing webhook sending '
            "alice's message with the trigger word to an address on the server itself that refused "
            'it, so Error holds the refusal, and Response held the text null on that row, as stored.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 0 rows (collection empty in this round)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 1 row',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': 'standard',
        'artifact_icon': 'send',
    },
    'rocketChatServerArchiveContents': {
        'name': 'Rocket.Chat Server - Archive Contents',
        'description': (
            'What a mongodump archive of a Rocket.Chat server holds: each collection with its '
            'document count, whether its end marker was read and whether its checksum matched.'
        ),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-01',
        'last_update_date': '2026-12-01',
        'requirements': 'none',
        'category': 'Rocket.Chat',
        'notes': (
            'Reads a mongodump archive: the file written by mongodump --archive, which the '
            'Rocket.Chat documentation uses to back up a Docker deployment (deploy-with-docker-and-'
            'docker-compose.md line 287 in RocketChat/docs at '
            '22db3da53e494fd5b89e0278047256f8de6f6f3c). The format is specified in '
            'common/archive/spec.md of mongodb/mongo-tools at '
            'f296d16ddf1db370a9c4ade8387e8c175f248e2c: a magic number, a header, the list of '
            "collections, then each collection's documents in segments, each collection closed by an"
            ' EOF header carrying a CRC-64 of its documents. A file is read when it starts with that'
            " magic number, or with gzip's and decompresses to it (mongodump --archive --gzip); any "
            'other file matched by the pattern is skipped and logged. Only files named *.archive or '
            '*.archive.gz are looked at. A dump saved under another name has to be renamed first: '
            "the Docker page's command writes db.dump, and rocketchatctl writes dump_<Unix time>.gz "
            '(rocketchatctl line 1113 in RocketChat/install.sh at '
            '8c1122a50162c003abbd8ee05a1db5f70268f986). Every database in the archive that holds '
            'Rocket.Chat collections is read. Collection names follow packages/models/src '
            '(getCollectionName.ts adds the rocketchat_ prefix; Messages.ts, Rooms.ts, '
            'Subscriptions.ts, Uploads.ts and Users.ts name the collections) in '
            'RocketChat/Rocket.Chat at 3a4720d5960a42d858a2e04ff3046298f2bdde2c. The samples are one'
            ' Rocket.Chat 9.0.0 server with MongoDB 8.0.38, dumped with mongodump 100.20.1 at four '
            'points. Round 1 followed a scripted session through the REST API (corpus keys '
            'rocketchat_server_9_0_0_known_data and rocketchat_server_9_0_0_known_data_gzip). Round '
            '2 followed edit history and end-to-end encryption (E2EE) being turned on, a scripted '
            'edit, and two users signing in to the web client in Chrome 156 on macOS (keys '
            'rocketchat_server_9_0_0_known_data_r2 and rocketchat_server_9_0_0_known_data_r2_gzip). '
            'Round 3 followed one deleted text message and one deleted photo message with edit '
            'history still on (key rocketchat_server_9_0_0_known_data_r3, plain only). Round 4 '
            'followed scripted teams, a message report and a user report, a profile picture, a data '
            'export request, and an incoming and an outgoing webhook (key '
            'rocketchat_server_9_0_0_known_data_r4, plain only). Round 1 and 2 were each dumped as a'
            ' plain and a gzip archive. Row counts below name their round. One row per collection '
            'whose data the reader reached, from every database, Rocket.Chat or not. A collection '
            "named in the archive's list but cut off before its first header gets no row. Server "
            'Version and Tool Version are server_version and tool_version from the archive header, '
            'the MongoDB server the dump was taken from and the mongodump that wrote it; they are '
            'the same on every row of one archive and are listed so they stay with the rows. '
            "Documents and Bytes are counted while reading. Complete is yes when the collection's "
            'EOF header was read, and no when the file ended first, which is what a cut-off copy '
            'looks like. Only a collection the reader had started shows no; later ones are absent. '
            "Checksum is the CRC-64 (ECMA-182 polynomial, as Go's hash/crc64 computes it) of the "
            "collection's documents compared with the one in its EOF header: match, mismatch, not "
            'checked (incomplete) for a collection with no EOF header, or not checked (over 64 MiB).'
            ' The pure Python checksum ran at about 11 MiB a second on the test machine, so larger '
            'collections are skipped. In round 1 both archives held the 84 collections of the '
            'rocketchat database (85 in round 2, which adds usersSessions, and 87 in round 4, which '
            'adds the rocketchat_userDataFiles bucket), every collection was complete and every '
            'checksum matched; the plain archive, taken without --db, also held '
            'admin.system.version. In the gzip archive, taken with --db rocketchat, Database held '
            'one value on every row. So in each run Complete held yes and Checksum held match on '
            'every row, and Archive, Server Version and Tool Version held one value on every row, '
            "because each run read one archive; Archive is the archive's path in the extraction. "
            'Parsed By names the artifact that reports the collection; the rest are not reported, '
            'among them rocketchat_settings (server configuration, 860 documents), '
            'rocketchat_permissions and rocketchat_roles (access rules), usersSessions (presence, '
            'empty lists in round 2), and the livechat, federation, cron, statistics and migration '
            'collections, which are configuration or bookkeeping or were empty in the sample.'
        ),
        'sample_data': {
            'rocketchat_server_9_0_0_known_data': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 85 rows (84 rocketchat, 1 admin)',
            'rocketchat_server_9_0_0_known_data_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 84 rows',
            'rocketchat_server_9_0_0_known_data_r2': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 86 rows (85 rocketchat, 1 admin)',
            'rocketchat_server_9_0_0_known_data_r2_gzip': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 85 rows',
            'rocketchat_server_9_0_0_known_data_r3': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 86 rows (85 rocketchat, 1 admin)',
            'rocketchat_server_9_0_0_known_data_r4': 'Rocket.Chat 9.0.0, MongoDB 8.0.38 | 88 rows (87 rocketchat, 1 admin)',
        },
        'paths': ('*.archive', '*.archive.gz'),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'archive',
    },
}

import gzip
import json
import os
import struct
from datetime import datetime, timedelta, timezone
from urllib.parse import unquote

from scripts.ilapfuncs import artifact_processor, check_in_embedded_media, logfunc

_MAGIC = 0x8199E26D
_TERMINATOR = 0xFFFFFFFF
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_CRC_LIMIT = 64 * 1024 * 1024
_TRASH = 'rocketchat__trash'
_BUCKET = 'rocketchat_uploads'
_AVATARS = 'rocketchat_avatars'
_EXPORTS = 'rocketchat_userDataFiles'
_BUCKETS = (_BUCKET, _AVATARS, _EXPORTS)
_WANTED = {'rocketchat_message', 'rocketchat_room', 'rocketchat_subscription', 'users',
           'rocketchat_uploads', 'rocketchat_sessions', 'rocketchat_server_events', _TRASH,
           'rocketchat_team', 'rocketchat_team_member', 'rocketchat_moderation_reports',
           'rocketchat_export_operations', 'rocketchat_user_data_files', 'rocketchat_integrations',
           'rocketchat_integration_history', _AVATARS} | {b + '.files' for b in _BUCKETS}
_PARSED_BY = {
    'rocketchat_message': 'Messages', 'rocketchat_room': 'Rooms',
    'rocketchat_subscription': 'Room Memberships', 'users': 'Users',
    'rocketchat_uploads': 'Uploads', _BUCKET + '.files': 'Uploads', _BUCKET + '.chunks': 'Uploads',
    'rocketchat_sessions': 'Logins',
    'rocketchat_server_events': 'Server Events',
    'rocketchat_team': 'Teams', 'rocketchat_team_member': 'Team Members',
    'rocketchat_moderation_reports': 'Moderation Reports',
    'rocketchat_export_operations': 'Data Exports', 'rocketchat_user_data_files': 'Data Exports',
    _EXPORTS + '.files': 'Data Exports', _EXPORTS + '.chunks': 'Data Exports',
    'rocketchat_integrations': 'Integrations', 'rocketchat_integration_history': 'Integration Calls',
    _AVATARS: 'Users', _AVATARS + '.files': 'Users', _AVATARS + '.chunks': 'Users',
    _TRASH: 'Messages, Rooms, Room Memberships, Users',
}
_ROOM_TYPES = {'c': 'public', 'p': 'private', 'd': 'direct message', 'l': 'omnichannel'}
_ORIGIN_LIVE = 'Live'
_ORIGIN_TRASH = 'Deleted (rocketchat__trash)'
_ORIGIN_HISTORY = 'Earlier version (edit history)'
_ORIGIN_HIDDEN = 'Deleted (hidden, history kept)'
_ORIGIN_FILE_ONLY = 'File only (no matching record)'


class BsonError(ValueError):
    pass


class BsonDate(int):
    """A BSON UTC datetime: milliseconds since 1970."""


# ---------------------------------------------------------------- BSON

def _cstring(buf, pos):
    end = buf.index(b'\x00', pos)
    return buf[pos:end].decode('utf-8', 'replace'), end + 1


def _decode_doc(buf, pos=0, as_array=False):
    """Decode the BSON document starting at pos; returns (value, end)."""
    if pos + 5 > len(buf):
        raise BsonError('document runs past the buffer')
    size = struct.unpack_from('<i', buf, pos)[0]
    end = pos + size
    if size < 5 or end > len(buf) or buf[end - 1] != 0:
        raise BsonError(f'bad document length {size}')
    out = [] if as_array else {}
    p = pos + 4
    while p < end - 1:
        etype = buf[p]
        start = p
        try:
            key, p = _cstring(buf, p + 1)
            value, p = _decode_value(buf, p, etype)
        except (IndexError, struct.error) as ex:
            raise BsonError(f'element runs past the buffer: {ex}') from ex
        if not start < p <= end - 1:
            raise BsonError(f'element at offset {start} does not end inside its document')
        if as_array:
            out.append(value)
        else:
            out[key] = value
    return out, end


def _decode_value(buf, p, etype):  # pylint: disable=too-many-return-statements,too-many-branches
    if etype == 0x01:
        return struct.unpack_from('<d', buf, p)[0], p + 8
    if etype in (0x02, 0x0D, 0x0E):
        n = struct.unpack_from('<i', buf, p)[0]
        if n < 1:
            raise BsonError(f'bad string length {n}')
        return buf[p + 4:p + 3 + n].decode('utf-8', 'replace'), p + 4 + n
    if etype == 0x03:
        return _decode_doc(buf, p)
    if etype == 0x04:
        return _decode_doc(buf, p, as_array=True)
    if etype == 0x05:
        n = struct.unpack_from('<i', buf, p)[0]
        if n < 0:
            raise BsonError(f'bad binary length {n}')
        return bytes(buf[p + 5:p + 5 + n]), p + 5 + n
    if etype in (0x06, 0x0A, 0x7F, 0xFF):
        return None, p
    if etype == 0x07:
        return bytes(buf[p:p + 12]).hex(), p + 12
    if etype == 0x08:
        return buf[p] == 1, p + 1
    if etype == 0x09:
        return BsonDate(struct.unpack_from('<q', buf, p)[0]), p + 8
    if etype == 0x0B:
        pattern, p = _cstring(buf, p)
        flags, p = _cstring(buf, p)
        return f'/{pattern}/{flags}', p
    if etype == 0x0C:
        n = struct.unpack_from('<i', buf, p)[0]
        if n < 1:
            raise BsonError(f'bad string length {n}')
        return buf[p + 4:p + 3 + n].decode('utf-8', 'replace'), p + 4 + n + 12
    if etype == 0x0F:
        n = struct.unpack_from('<i', buf, p)[0]
        if n < 14:
            raise BsonError(f'bad code-with-scope length {n}')
        return '(code with scope)', p + n
    if etype == 0x10:
        return struct.unpack_from('<i', buf, p)[0], p + 4
    if etype in (0x11, 0x12):
        return struct.unpack_from('<q', buf, p)[0], p + 8
    if etype == 0x13:
        return 'decimal128:' + bytes(buf[p:p + 16]).hex(), p + 16
    raise BsonError(f'unknown BSON type 0x{etype:02x}')


# ---------------------------------------------------------------- CRC-64 (Go hash/crc64, ECMA table)

def _crc_table():
    poly = 0xC96C5795D7870F42
    table = []
    for i in range(256):
        crc = i
        for _ in range(8):
            crc = (crc >> 1) ^ poly if crc & 1 else crc >> 1
        table.append(crc)
    return table


_CRC_TABLE = _crc_table()


def _crc_update(crc, data):
    crc = ~crc & 0xFFFFFFFFFFFFFFFF
    table = _CRC_TABLE
    for b in data:
        crc = table[(crc ^ b) & 0xFF] ^ (crc >> 8)
    return ~crc & 0xFFFFFFFFFFFFFFFF


# ---------------------------------------------------------------- archive reader

class _Counted:
    """A read-only stream that counts the decompressed offset."""

    def __init__(self, raw):
        self.raw = raw
        self.pos = 0

    def read(self, n):
        data = self.raw.read(n)
        self.pos += len(data)
        return data


def _open_stream(path):
    with open(path, 'rb') as f:
        lead = f.read(2)
    if lead == b'\x1f\x8b':
        return gzip.open(path, 'rb'), True
    return open(path, 'rb'), False  # pylint: disable=consider-using-with


class _Namespace:  # pylint: disable=too-few-public-methods
    def __init__(self, db, coll):
        self.db = db
        self.coll = coll
        self.docs = 0
        self.bytes = 0
        self.complete = False
        self.crc = 0
        self.crc_skipped = False
        self.crc_expected = None


class _Archive:  # pylint: disable=too-many-instance-attributes
    def __init__(self, path):
        self.path = path
        self.ok = False
        self.gzip = False
        self.header = {}
        self.metadata = []
        self.namespaces = {}
        self.docs = {}       # (db, coll) -> list of documents
        self.chunks = {}     # (db, files_id) -> list of (n, offset, length)
        self.error = ''
        self._read()

    def _read_doc_or_term(self, stream):
        start = stream.pos
        lead = stream.read(4)
        if not lead:
            return None, None, start
        if len(lead) < 4:
            raise BsonError('file ends inside a length field')
        size = struct.unpack('<I', lead)[0]
        if size == _TERMINATOR:
            return 'T', None, start
        if size < 5 or size > 64 * 1024 * 1024:
            raise BsonError(f'{size} is neither a BSON length nor a terminator at offset {start}')
        body = stream.read(size - 4)
        if len(body) < size - 4:
            raise BsonError('file ends inside a document')
        return 'D', lead + body, start

    def _read(self):  # pylint: disable=too-many-branches,too-many-statements
        try:
            raw, self.gzip = _open_stream(self.path)
        except OSError as ex:
            self.error = f'cannot open: {ex}'
            return
        stream = _Counted(raw)
        try:
            lead = stream.read(4)
            if len(lead) < 4 or struct.unpack('<I', lead)[0] != _MAGIC:
                self.error = 'not a mongodump archive (magic number absent)'
                return
            kind, data, _ = self._read_doc_or_term(stream)
            if kind != 'D':
                raise BsonError('no archive header')
            self.header = _decode_doc(data)[0]
            while True:
                kind, data, _ = self._read_doc_or_term(stream)
                if kind == 'T':
                    break
                if kind is None:
                    raise BsonError('file ends inside the collection list')
                self.metadata.append(_decode_doc(data)[0])
            self.ok = True
            while True:
                kind, data, _ = self._read_doc_or_term(stream)
                if kind is None:
                    break
                if kind != 'D':
                    raise BsonError('terminator where a namespace header was expected')
                hdr = _decode_doc(data)[0]
                db, coll = hdr.get('db', ''), hdr.get('collection', '')
                ns = self.namespaces.get((db, coll))
                if ns is None:
                    ns = self.namespaces[(db, coll)] = _Namespace(db, coll)
                if hdr.get('EOF'):
                    ns.complete = True
                    ns.crc_expected = hdr.get('CRC', 0) & 0xFFFFFFFFFFFFFFFF
                    kind, data, _ = self._read_doc_or_term(stream)
                    if kind != 'T':
                        raise BsonError(f'EOF header of {db}.{coll} not followed by a terminator')
                    continue
                keep = coll in _WANTED
                bucket = coll[:-len('.chunks')] if coll.endswith('.chunks') else ''
                is_chunks = bucket in _BUCKETS
                while True:
                    kind, data, start = self._read_doc_or_term(stream)
                    if kind == 'T':
                        break
                    if kind is None:
                        raise BsonError(f'file ends inside {db}.{coll}')
                    ns.docs += 1
                    ns.bytes += len(data)
                    if ns.bytes <= _CRC_LIMIT:
                        ns.crc = _crc_update(ns.crc, data)
                    else:
                        ns.crc_skipped = True
                    if keep:
                        self.docs.setdefault((db, coll), []).append(_decode_doc(data)[0])
                    elif is_chunks:
                        self._index_chunk(db, bucket, data, start)
        except (BsonError, struct.error, ValueError, OSError, EOFError) as ex:
            self.error = str(ex)
        finally:
            raw.close()

    def _index_chunk(self, db, bucket, data, start):
        doc = _decode_doc(data)[0]
        files_id = doc.get('files_id')
        if files_id is not None:
            self.chunks.setdefault((db, bucket, str(files_id)), []).append(
                (doc.get('n', 0), start, len(data)))

    def iter_media(self, db, files_ids, bucket=_BUCKET):
        """Yield (files_id, bytes) for each GridFS file of the bucket that is whole.

        Reads the chunks of all the requested files in one forward pass over the archive and
        hands each file over as soon as its last chunk is read, so nothing is kept afterwards.
        A file is whole only when its .files record is in the archive, its chunk numbers run
        0..n-1 with no gap, and their bytes add up to the length that record gives.
        """
        lengths = {str(d.get('_id')): d.get('length')
                   for d in self.docs.get((db, bucket + '.files'), [])}
        reads, remaining = [], {}
        for f in dict.fromkeys(files_ids):
            found = self.chunks.get((db, bucket, f), [])
            if not isinstance(lengths.get(f), int):
                logfunc(f'Rocket.Chat archive: GridFS file {f} has no .files record with a length; '
                        'not reported')
                continue
            if not found:
                logfunc(f'Rocket.Chat archive: GridFS file {f} has no chunks in the archive')
                continue
            remaining[f] = len(found)
            reads.extend((off, length, f, n) for n, off, length in found)
        if not reads:
            return
        reads.sort()
        parts = {}
        raw, _ = _open_stream(self.path)
        try:
            for off, length, f, n in reads:  # forward seeks only
                raw.seek(off)
                doc = _decode_doc(raw.read(length))[0]
                parts.setdefault(f, []).append((n, doc.get('data') or b''))
                remaining[f] -= 1
                if remaining[f]:
                    continue
                pieces = sorted(parts.pop(f), key=lambda t: t[0])
                if [k for k, _ in pieces] != list(range(len(pieces))):
                    logfunc(f'Rocket.Chat archive: GridFS file {f} has missing chunks; not reported')
                    continue
                data = b''.join(d for _, d in pieces)
                if lengths[f] != len(data):
                    logfunc(f'Rocket.Chat archive: GridFS file {f} is {len(data)} bytes, its '
                            f'record says {lengths[f]}; not reported')
                    continue
                yield f, data
        except (BsonError, struct.error, ValueError, OSError, EOFError) as ex:
            logfunc(f'Rocket.Chat archive: reading GridFS chunks failed: {ex}')
        finally:
            raw.close()

    def rc_databases(self):
        dbs = sorted({db for (db, coll) in self.namespaces if coll.startswith('rocketchat_')})
        return dbs

    def get(self, db, coll):
        return self.docs.get((db, coll), [])


_CACHE = {}


def _archives(context):
    out = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.isfile(file_found):
            continue
        try:
            key = (file_found, os.path.getsize(file_found))
        except OSError:
            continue
        arc = _CACHE.get(key)
        if arc is None:
            arc = _CACHE[key] = _Archive(file_found)
            if arc.error:
                logfunc(f'Rocket.Chat archive {os.path.basename(file_found)}: {arc.error}')
        if arc.ok:
            out.append(arc)
    return out


# ---------------------------------------------------------------- helpers

def _dt(value):
    if isinstance(value, BsonDate):
        try:
            return _EPOCH + timedelta(milliseconds=int(value))
        except OverflowError:
            return str(int(value))
    return ''


def _yes(value):
    return 'yes' if value is True else ''


def _text(value):
    if value is None:
        return ''
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, default=str)
    return value


def _room_type(t):
    if not t:
        return ''
    label = _ROOM_TYPES.get(t)
    return f'{label} ({t})' if label else t


class _Lookups:  # pylint: disable=too-few-public-methods
    """Users and rooms of one database, live and trashed."""

    def __init__(self, arc, db):
        trash = arc.get(db, _TRASH)
        self.users = {}
        for doc in arc.get(db, 'users') + [d for d in trash if d.get('__collection__') == 'users']:
            self.users.setdefault(str(doc.get('_id')), doc)
        self.rooms = {}
        for doc in arc.get(db, 'rocketchat_room') + [d for d in trash if d.get('__collection__') == 'room']:
            self.rooms.setdefault(str(doc.get('_id')), doc)
        self.trash = trash

    def username(self, uid):
        doc = self.users.get(str(uid)) if uid else None
        return doc.get('username', '') if doc else (uid or '')

    def room_label(self, rid, fallback=None):
        room = self.rooms.get(str(rid)) or fallback or {}
        label = room.get('fname') or room.get('name')
        if not label and room.get('usernames'):
            label = ', '.join(str(u) for u in room['usernames'])
        return label or (rid or '')

    def room_type(self, rid, fallback=''):
        room = self.rooms.get(str(rid)) or {}
        return _room_type(room.get('t') or fallback)


def _with_trash(arc, db, coll, trash_name, lookups):
    for doc in arc.get(db, coll):
        yield _ORIGIN_LIVE, doc
    for doc in lookups.trash:
        if doc.get('__collection__') == trash_name:
            yield _ORIGIN_TRASH, doc


def _source(archives, context):
    return '\n'.join(context.get_relative_path(a.path) for a in archives)


def _message_files(m):
    files = [f for f in (m.get('files') or []) if isinstance(f, dict)]
    head = m.get('file')
    if isinstance(head, dict) and not any(f.get('_id') == head.get('_id') for f in files):
        files.insert(0, head)
    return files


def _media_refs(arc, db, names, bucket=_BUCKET):
    """Check in every whole GridFS file named in names ({files_id: file name}); {files_id: ref}."""
    refs = {}
    for fid, data in arc.iter_media(db, list(names), bucket):
        ref = check_in_embedded_media(arc.path, data, names[fid] or fid)
        if ref:
            refs[fid] = ref
    return refs


def _archive_label(arc, db, context):
    label = context.get_relative_path(arc.path)
    return label if db == 'rocketchat' else f'{label} ({db})'


# ---------------------------------------------------------------- artifacts

@artifact_processor
def rocketChatServerMessages(context):  # pylint: disable=too-many-locals
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            lk = _Lookups(arc, db)
            label = _archive_label(arc, db, context)
            integrations = {str(x.get('_id')): x.get('name', '') for x in arc.get(db, 'rocketchat_integrations')}
            uploads = {str(u.get('_id')): u for u in arc.get(db, 'rocketchat_uploads')}
            messages = list(_with_trash(arc, db, 'rocketchat_message', 'message', lk))
            wanted = {}
            for _, m in messages:
                for f in _message_files(m):
                    fid = str(f.get('_id', ''))
                    if str(uploads.get(fid, {}).get('store', 'GridFS')).startswith('GridFS'):
                        wanted[fid] = f.get('name', '')
            refs = _media_refs(arc, db, wanted)
            for origin, m in messages:
                rid = m.get('rid', '')
                user = m.get('u') or {}
                files = _message_files(m)
                names = [f.get('name', '') or str(f.get('_id', '')) for f in files]
                media = [refs[str(f.get('_id', ''))] for f in files if str(f.get('_id', '')) in refs]
                deleted = m.get('_deletedAt')
                if origin == _ORIGIN_LIVE and m.get('_hidden') is True:
                    if m.get('parent'):
                        origin = _ORIGIN_HISTORY
                    else:
                        origin, deleted = _ORIGIN_HIDDEN, m.get('_updatedAt')
                content = m.get('content') if isinstance(m.get('content'), dict) else {}
                encryption = str(content.get('algorithm') or ('yes' if content.get('ciphertext') else '')) \
                    if (m.get('t') == 'e2e' or content.get('ciphertext')) else ''
                reactions = '; '.join(
                    f"{emoji}: {', '.join(str(u) for u in (r or {}).get('usernames', []))}"
                    for emoji, r in (m.get('reactions') or {}).items())
                starred = ', '.join(lk.username(s.get('_id')) for s in (m.get('starred') or [])
                                    if isinstance(s, dict))
                mentions = ', '.join(str(x.get('username', '')) for x in (m.get('mentions') or [])
                                     if isinstance(x, dict))
                data_list.append((
                    _dt(m.get('ts')), _dt(m.get('editedAt')), _dt(deleted),
                    user.get('username', ''), lk.room_label(rid),
                    _text(m.get('msg')),
                    media[0] if len(media) == 1 else (media or ''),
                    lk.room_type(rid), user.get('name', ''),
                    ', '.join(names), m.get('t', ''),
                    m.get('tmid', ''), _text(m.get('tcount')), reactions,
                    _yes(m.get('pinned')), starred, mentions,
                    (m.get('editedBy') or {}).get('username', ''),
                    origin, str(m.get('_id', '')), rid, label, f'{label} | {rid}',
                    str(m.get('parent', '')) if origin == _ORIGIN_HISTORY else '', encryption,
                    integrations.get(str((m.get('bot') or {}).get('i', '')), (m.get('bot') or {}).get('i', ''))
                    if isinstance(m.get('bot'), dict) else '',
                ))
    data_headers = (
        ('Sent', 'datetime'), ('Edited', 'datetime'), ('Deleted', 'datetime'),
        'Sender', 'Room', 'Message', ('Media', 'media'), 'Room Type', 'Sender Name',
        'Attachment', 'Message Type', 'Thread Parent', 'Thread Replies', 'Reactions', 'Pinned',
        'Starred By', 'Mentions', 'Edited By', 'Record Origin', 'Message ID', 'Room ID',
        'Archive', 'Conversation Key', 'Version Of', 'Encryption', 'Via Integration',
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerRooms(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            lk = _Lookups(arc, db)
            label = _archive_label(arc, db, context)
            teams = {str(t.get('_id')): t.get('name', '') for t in arc.get(db, 'rocketchat_team')}
            for origin, r in _with_trash(arc, db, 'rocketchat_room', 'room', lk):
                data_list.append((
                    _dt(r.get('ts')), _dt(r.get('lm')), _dt(r.get('_deletedAt')),
                    r.get('name', ''), r.get('fname', ''), _room_type(r.get('t')),
                    (r.get('u') or {}).get('username', ''),
                    ', '.join(str(u) for u in (r.get('usernames') or [])),
                    _text(r.get('usersCount')), _text(r.get('msgs')),
                    _text(r.get('topic')), _text(r.get('description')),
                    lk.room_label(r['prid']) if r.get('prid') else '',
                    _yes(r.get('ro')), origin, str(r.get('_id', '')), label,
                    _yes(r.get('encrypted')),
                    teams.get(str(r.get('teamId', '')), r.get('teamId', '')) if r.get('teamId') else '',
                    _yes(r.get('teamMain')),
                ))
    data_headers = (
        ('Created', 'datetime'), ('Last Message', 'datetime'), ('Deleted', 'datetime'),
        'Name', 'Display Name', 'Room Type', 'Creator', 'Members', ('Users', 'number'),
        ('Messages', 'number'), 'Topic', 'Description', 'Parent Room', 'Read Only',
        'Record Origin', 'Room ID', 'Archive', 'Encrypted', 'Team', 'Team Main Room',
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerMemberships(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            lk = _Lookups(arc, db)
            label = _archive_label(arc, db, context)
            for origin, s in _with_trash(arc, db, 'rocketchat_subscription', 'subscription', lk):
                rid = s.get('rid', '')
                data_list.append((
                    _dt(s.get('ts')), _dt(s.get('ls')), _dt(s.get('_deletedAt')),
                    (s.get('u') or {}).get('username', ''),
                    lk.room_label(rid, fallback=s), lk.room_type(rid, s.get('t', '')),
                    _text(s.get('unread')), _yes(s.get('alert')), _yes(s.get('open')),
                    ', '.join(str(x) for x in (s.get('roles') or [])),
                    origin, rid, str(s.get('_id', '')), label,
                    'yes' if s.get('E2EKey') else '',
                ))
    data_headers = (
        ('Joined', 'datetime'), ('Last Seen', 'datetime'), ('Removed', 'datetime'),
        'User', 'Room', 'Room Type', ('Unread', 'number'), 'Alert', 'Open', 'Roles',
        'Record Origin', 'Room ID', 'Subscription ID', 'Archive', 'Holds Room Key',
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerUsers(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            lk = _Lookups(arc, db)
            label = _archive_label(arc, db, context)
            avatars = {str(a.get('userId')): str(a.get('_id')) for a in arc.get(db, _AVATARS)
                       if str(a.get('store', 'GridFS')).startswith('GridFS') and 'contactId' not in a}
            recorded = {str(a.get('_id')) for a in arc.get(db, _AVATARS)}
            loose = [str(f.get('_id')) for f in arc.get(db, _AVATARS + '.files')
                     if str(f.get('_id')) not in recorded]
            pictures = _media_refs(arc, db, {fid: f'avatar-{fid}' for fid in list(avatars.values()) + loose},
                                   _AVATARS)
            for origin, u in _with_trash(arc, db, 'users', 'users', lk):
                emails = ', '.join(
                    f"{e.get('address', '')}{' (verified)' if e.get('verified') else ''}"
                    for e in (u.get('emails') or []) if isinstance(e, dict))
                active = u.get('active')
                data_list.append((
                    _dt(u.get('createdAt')), _dt(u.get('lastLogin')), _dt(u.get('_deletedAt')),
                    u.get('username', ''), u.get('name', ''), emails,
                    u.get('status', ''), u.get('statusText', ''),
                    ', '.join(str(x) for x in (u.get('roles') or [])),
                    'yes' if active is True else ('no' if active is False else ''),
                    u.get('type', ''), _text(u.get('utcOffset')),
                    origin, str(u.get('_id', '')), label,
                    'yes' if isinstance(u.get('e2e'), dict) and u['e2e'].get('public_key') else '',
                    pictures.get(avatars.get(str(u.get('_id', '')), ''), ''),
                ))
            for uid_, fid in sorted(avatars.items()):
                if uid_ not in lk.users:
                    data_list.append(('', '', '', '', '', '', '', '', '', '', '', '', _ORIGIN_FILE_ONLY,
                                      uid_, label, '', pictures.get(fid, '')))
            for fid in loose:
                data_list.append(('', '', '', '', '', '', '', '', '', '', '', '', _ORIGIN_FILE_ONLY,
                                  '', label, '', pictures.get(fid, '')))
    data_headers = (
        ('Created', 'datetime'), ('Last Login', 'datetime'), ('Deleted', 'datetime'),
        'Username', 'Name', 'Emails', 'Status', 'Status Text', 'Roles', 'Active', 'Type',
        'UTC Offset', 'Record Origin', 'User ID', 'Archive', 'E2EE Keys',
        ('Profile Picture', 'media'),
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerUploads(context):  # pylint: disable=too-many-locals
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            lk = _Lookups(arc, db)
            label = _archive_label(arc, db, context)
            records = arc.get(db, 'rocketchat_uploads')
            named = {str(up.get('_id', '')) for up in records}
            orphans = [gf for gf in arc.get(db, _BUCKET + '.files')
                       if str(gf.get('_id', '')) not in named]
            wanted = {str(up.get('_id', '')): up.get('name', '') for up in records
                      if str(up.get('store', '')).startswith('GridFS')}
            wanted.update({str(gf.get('_id', '')): gf.get('filename', '') for gf in orphans})
            refs = _media_refs(arc, db, wanted)
            for up in records:
                fid = str(up.get('_id', ''))
                data_list.append((
                    _dt(up.get('uploadedAt')), lk.username(up.get('userId')),
                    lk.room_label(up.get('rid', '')), up.get('name', ''), up.get('type', ''),
                    _text(up.get('size')), _text(up.get('description')), refs.get(fid, ''),
                    str(up.get('store', '')),
                    _ORIGIN_HIDDEN if up.get('_hidden') is True else _ORIGIN_LIVE,
                    fid, up.get('rid', ''), label,
                ))
            for gf in orphans:
                fid = str(gf.get('_id', ''))
                data_list.append((
                    _dt(gf.get('uploadDate')), '', '', gf.get('filename', ''),
                    gf.get('contentType', ''), _text(gf.get('length')), '', refs.get(fid, ''),
                    'GridFS', 'GridFS only', fid, '', label,
                ))
    data_headers = (
        ('Uploaded', 'datetime'), 'Uploader', 'Room', 'File Name', 'Type', ('Size', 'number'),
        'Description', ('Media', 'media'), 'Stored In', 'Record Origin', 'File ID', 'Room ID',
        'Archive',
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerLogins(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            lk = _Lookups(arc, db)
            label = _archive_label(arc, db, context)
            for s in arc.get(db, 'rocketchat_sessions'):
                dev = s.get('device') or {}
                device = ' '.join(str(x) for x in (dev.get('name'), dev.get('version'),
                                                   (dev.get('os') or {}).get('name')) if x)
                data_list.append((
                    _dt(s.get('loginAt')), _dt(s.get('lastActivityAt')), _dt(s.get('logoutAt')),
                    _dt(s.get('closedAt')), lk.username(s.get('userId')),
                    s.get('ip', ''), s.get('host', ''), device, s.get('type', ''), label,
                    lk.username(s.get('logoutBy')) if s.get('logoutBy') else '',
                ))
    data_headers = (
        ('Login', 'datetime'), ('Last Activity', 'datetime'), ('Logout', 'datetime'),
        ('Closed', 'datetime'), 'User', 'IP', 'Host', 'Device', 'Type', 'Archive', 'Logout By',
    )
    return data_headers, data_list, _source(archives, context)


def _plain(value):
    """A decoded BSON value made JSON-ready: a date as its UTC time, binary as hex."""
    if isinstance(value, BsonDate):
        return str(_dt(value))
    if isinstance(value, bytes):
        return value.hex()
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_plain(v) for v in value]
    return value


def _json_value(value):
    """A stored value written as JSON, so text, numbers, true/false and null stay apart."""
    return json.dumps(_plain(value), ensure_ascii=False, default=str)


_SETTING_KEYS = ('id', 'previous', 'current')


@artifact_processor
def rocketChatServerEvents(context):  # pylint: disable=too-many-locals
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            label = _archive_label(arc, db, context)
            events = arc.get(db, 'rocketchat_server_events')
            for e in sorted(events, key=lambda d: int(d['ts']) if isinstance(d.get('ts'), BsonDate) else -1):
                u = e.get('u') if isinstance(e.get('u'), dict) else {}
                actor = e.get('actor') if isinstance(e.get('actor'), dict) else {}
                by_user = actor if actor.get('type') == 'user' else {}
                uid = u.get('_id') or by_user.get('_id') or ''
                user = u.get('username') or by_user.get('username') or ''
                ip = e.get('ip')
                ip = '' if ip in (None, '', '0.0.0.0') else ip
                actor_type = actor.get('type', '')
                if actor_type == 'app' and actor.get('_id'):
                    actor_type = f"app {actor['_id']}"
                pairs = [d for d in (e.get('data') or []) if isinstance(d, dict) and 'key' in d]
                setting = previous = current = ''
                details = pairs
                if e.get('t') == 'settings.changed':
                    found = {d['key']: d.get('value') for d in pairs if d['key'] in _SETTING_KEYS}
                    setting = found.get('id', '')
                    previous = _json_value(found['previous']) if 'previous' in found else ''
                    current = _json_value(found['current']) if 'current' in found else ''
                    details = [d for d in pairs if d['key'] not in _SETTING_KEYS]
                data_list.append((
                    _dt(e.get('ts')), e.get('t', ''), user, uid, ip, actor_type,
                    actor.get('reason', ''), actor.get('useragent', ''), setting, previous, current,
                    '\n'.join(f"{d['key']}: {_json_value(d.get('value'))}" for d in details),
                    label,
                ))
    data_headers = (
        ('Time', 'datetime'), 'Event', 'User', 'User ID', 'IP', 'Actor Type', 'Reason',
        'User Agent', 'Setting', 'Previous Value', 'Current Value', 'Details', 'Archive',
    )
    return data_headers, data_list, _source(archives, context)


_TEAM_TYPES = {0: 'public', 1: 'private'}


def _team_type(value):
    if isinstance(value, int) and value in _TEAM_TYPES:
        return f'{_TEAM_TYPES[value]} ({value})'
    return _text(value)


def _join(values):
    return ', '.join(str(v) for v in (values or []) if v is not None) if isinstance(values, list) \
        else _text(values)


@artifact_processor
def rocketChatServerTeams(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            lk = _Lookups(arc, db)
            label = _archive_label(arc, db, context)
            rooms_by_team = {}
            for r in arc.get(db, 'rocketchat_room'):
                if r.get('teamId') and not r.get('teamMain'):
                    rooms_by_team.setdefault(str(r['teamId']), []).append(lk.room_label(r.get('_id')))
            members = {}
            for tm in arc.get(db, 'rocketchat_team_member'):
                members.setdefault(str(tm.get('teamId')), []).append(lk.username(tm.get('userId')))
            for t in arc.get(db, 'rocketchat_team'):
                tid = str(t.get('_id', ''))
                data_list.append((
                    _dt(t.get('createdAt')), t.get('name', ''), _team_type(t.get('type')),
                    (t.get('createdBy') or {}).get('username', ''),
                    lk.room_label(t.get('roomId', '')) if t.get('roomId') else '',
                    ', '.join(sorted(rooms_by_team.get(tid, []))),
                    ', '.join(sorted(members.get(tid, []))), len(members.get(tid, [])),
                    tid, label,
                ))
    data_headers = (
        ('Created', 'datetime'), 'Team', 'Team Type', 'Created By', 'Main Room', 'Other Rooms',
        'Members', ('Member Count', 'number'), 'Team ID', 'Archive',
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerTeamMembers(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            lk = _Lookups(arc, db)
            label = _archive_label(arc, db, context)
            teams = {str(t.get('_id')): t.get('name', '') for t in arc.get(db, 'rocketchat_team')}
            for tm in arc.get(db, 'rocketchat_team_member'):
                tid = str(tm.get('teamId', ''))
                data_list.append((
                    _dt(tm.get('createdAt')), teams.get(tid, tid), lk.username(tm.get('userId')),
                    _join(tm.get('roles')), (tm.get('createdBy') or {}).get('username', ''),
                    tid, str(tm.get('_id', '')), label,
                ))
    data_headers = (
        ('Added', 'datetime'), 'Team', 'User', 'Roles', 'Added By', 'Team ID', 'Member Record ID',
        'Archive',
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerModerationReports(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            lk = _Lookups(arc, db)
            label = _archive_label(arc, db, context)
            for rep in arc.get(db, 'rocketchat_moderation_reports'):
                msg = rep.get('message') if isinstance(rep.get('message'), dict) else None
                if msg:
                    kind = 'message'
                    reported = (msg.get('u') or {}).get('username', '')
                elif isinstance(rep.get('reportedUser'), dict):
                    kind = 'user'
                    reported = rep['reportedUser'].get('username', '')
                else:
                    kind, reported = '', ''
                data_list.append((
                    _dt(rep.get('ts')), (rep.get('reportedBy') or {}).get('username', ''), kind,
                    reported, _text(rep.get('description')),
                    _text(msg.get('msg')) if msg else '', _dt(msg.get('ts')) if msg else '',
                    lk.room_label(msg.get('rid', '')) if msg else '',
                    str(msg.get('_id', '')) if msg else '', _yes(rep.get('_hidden')),
                    str(rep.get('_id', '')), label,
                ))
    data_headers = (
        ('Reported', 'datetime'), 'Reported By', 'Report Type', 'Reported User', 'Description',
        'Reported Message', ('Message Sent', 'datetime'), 'Room', 'Message ID', 'Hidden',
        'Report ID', 'Archive',
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerDataExports(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            lk = _Lookups(arc, db)
            label = _archive_label(arc, db, context)
            files = {str(f.get('_id')): f for f in arc.get(db, 'rocketchat_user_data_files')}
            wanted = {fid: unquote(str(f.get('name', ''))) for fid, f in files.items()
                      if str(f.get('store', 'GridFS')).startswith('GridFS')}
            for gf in arc.get(db, _EXPORTS + '.files'):
                wanted.setdefault(str(gf.get('_id')), str(gf.get('filename', '')))
            refs = _media_refs(arc, db, wanted, _EXPORTS)
            requested = {str(op.get('fileId', '') or '') for op in arc.get(db, 'rocketchat_export_operations')}
            for op in arc.get(db, 'rocketchat_export_operations'):
                fid = str(op.get('fileId', '') or '')
                f = files.get(fid, {})
                full = op.get('fullExport')
                data_list.append((
                    _dt(op.get('createdAt')), _dt(op.get('_updatedAt')), lk.username(op.get('userId')),
                    _text(op.get('status')), 'yes' if full is True else ('no' if full is False else ''),
                    unquote(str(f.get('name', ''))) if f else '', _text(f.get('size')) if f else '',
                    refs.get(fid, ''), fid, str(op.get('_id', '')), label, _ORIGIN_LIVE,
                ))
            sizes = {str(gf.get('_id')): gf.get('length') for gf in arc.get(db, _EXPORTS + '.files')}
            for fid in sorted(set(wanted) - requested):
                f = files.get(fid, {})
                data_list.append((
                    '', _dt(f.get('_updatedAt')) if f else '', lk.username(f.get('userId')) if f.get('userId') else '',
                    '', '', wanted[fid], _text(f.get('size') if f else sizes.get(fid)),
                    refs.get(fid, ''), fid, '', label, _ORIGIN_FILE_ONLY,
                ))
    data_headers = (
        ('Requested', 'datetime'), ('Last Updated', 'datetime'), 'User', 'Status', 'Full Export',
        'File Name', ('File Size', 'number'), ('Export File', 'media'), 'File ID', 'Export ID',
        'Archive', 'Record Origin',
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerIntegrations(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            label = _archive_label(arc, db, context)
            for i in arc.get(db, 'rocketchat_integrations'):
                enabled = i.get('enabled')
                data_list.append((
                    _dt(i.get('_createdAt')), _dt(i.get('_updatedAt')), i.get('name', ''),
                    i.get('type', ''), 'yes' if enabled is True else ('no' if enabled is False else ''),
                    _text(i.get('event')), _join(i.get('channel')), _text(i.get('username')),
                    _join(i.get('urls')), _join(i.get('triggerWords')), _yes(i.get('scriptEnabled')),
                    (i.get('_createdBy') or {}).get('username', ''),
                    (i.get('_updatedBy') or {}).get('username', ''), str(i.get('_id', '')), label,
                ))
    data_headers = (
        ('Created', 'datetime'), ('Updated', 'datetime'), 'Name', 'Type', 'Enabled', 'Event',
        'Channel', 'Posts As', 'URLs', 'Trigger Words', 'Script Enabled', 'Created By',
        'Updated By', 'Integration ID', 'Archive',
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerIntegrationCalls(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for db in arc.rc_databases():
            label = _archive_label(arc, db, context)
            names = {str(x.get('_id')): x.get('name', '') for x in arc.get(db, 'rocketchat_integrations')}
            for h in arc.get(db, 'rocketchat_integration_history'):
                integ = h.get('integration') if isinstance(h.get('integration'), dict) else {}
                iid = str(integ.get('_id', ''))
                sent = h.get('httpCallData') if isinstance(h.get('httpCallData'), dict) else {}
                err = h.get('httpError')
                error = err.get('message', '') if isinstance(err, dict) else _text(err)
                if not error and h.get('error') is True:
                    error = 'yes (no error message stored)'
                elif not error and h.get('error') not in (None, False):
                    error = _text(h.get('error'))
                data_list.append((
                    _dt(h.get('_createdAt')), names.get(iid) or integ.get('name', ''), _text(h.get('event')),
                    _text(h.get('triggerWord')), _text(h.get('url')), _text(sent.get('user_name')),
                    _text(sent.get('channel_name')), _text(sent.get('text')), _text(sent.get('message_id')),
                    _text(h.get('step')), error, _text(h.get('httpResult')), iid,
                    str(h.get('_id', '')), label,
                ))
    data_headers = (
        ('Called', 'datetime'), 'Integration', 'Event', 'Trigger Word', 'URL', 'Sent User',
        'Sent Channel', 'Sent Text', 'Sent Message ID', 'Step', 'Error', 'Response',
        'Integration ID', 'Call ID', 'Archive',
    )
    return data_headers, data_list, _source(archives, context)


@artifact_processor
def rocketChatServerArchiveContents(context):
    archives = _archives(context)
    data_list = []
    for arc in archives:
        for (db, coll), ns in sorted(arc.namespaces.items()):
            if not ns.complete:
                check = 'not checked (incomplete)'
            elif ns.crc_skipped:
                check = 'not checked (over 64 MiB)'
            else:
                check = 'match' if ns.crc == ns.crc_expected else 'mismatch'
            data_list.append((
                context.get_relative_path(arc.path), db, coll, ns.docs, ns.bytes,
                'yes' if ns.complete else 'no', check, _PARSED_BY.get(coll, ''),
                arc.header.get('server_version', ''), arc.header.get('tool_version', ''),
            ))
    data_headers = (
        'Archive', 'Database', 'Collection', ('Documents', 'number'), ('Bytes', 'number'),
        'Complete', 'Checksum', 'Parsed By', 'Server Version', 'Tool Version',
    )
    return data_headers, data_list, _source(archives, context)
