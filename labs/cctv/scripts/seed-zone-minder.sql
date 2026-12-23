USE zm;

UPDATE Users
SET `Password` = '$2y$10$cmytVWFRnt1XfqsItsJRVe/ApxWxcIFQcURnm5N.rhlULwM0jrtbm',
    `Name` = 'admin',
    `Enabled` = 1,
    `Stream` = 'View',
    `Events` = 'Edit',
    `Control` = 'Edit',
    `Monitors` = 'Edit',
    `Groups` = 'Edit',
    `Devices` = 'Edit',
    `Snapshots` = 'Edit',
    `System` = 'Edit',
    `APIEnabled` = 0
WHERE `Username` = 'admin';

INSERT INTO Users (
  `Username`, `Password`, `Name`, `Email`, `Enabled`, `Stream`, `Events`, `Control`,
  `Monitors`, `Groups`, `Devices`, `Snapshots`, `System`, `TokenMinExpiry`, `APIEnabled`, `HomeView`
)
VALUES
(
  'mark',
  '$2y$10$prZGnazejKcuTv5bKNexXOgLyQaok0hq07LW7AJ/QNqZolbXKfFG.',
  'mark',
  '',
  1,
  'View',
  'View',
  'View',
  'View',
  'View',
  'View',
  'View',
  'None',
  0,
  0,
  ''
),
(
  'superadmin',
  '$2y$10$t5z8uIT.n9uCdHCNidcLf.39T1Ui9nrlCkdXrzJMnJgkTiAvRUM8m',
  'superadmin',
  '',
  1,
  'View',
  'Edit',
  'Edit',
  'Create',
  'Edit',
  'Edit',
  'Edit',
  'Edit',
  0,
  0,
  ''
);

INSERT INTO Monitors (
  `Name`, `Notes`, `Type`, `Function`, `Enabled`, `Path`, `Width`, `Height`,
  `Protocol`, `Method`, `Host`, `Port`, `SubPath`, `Colours`, `Palette`, `Orientation`
)
VALUES (
  'CAM 01',
  'Front entrance camera covering the public reception area.',
  'Ffmpeg',
  'Monitor',
  1,
  'rtsp://127.0.0.1:8554/cctv',
  640,
  480,
  'RTSP',
  'TCP',
  '127.0.0.1',
  '8554',
  '/cctv',
  3,
  0,
  'ROTATE_0'
);

INSERT INTO Events (
  `MonitorId`, `Name`, `Cause`, `StartDateTime`, `EndDateTime`,
  `Width`, `Height`, `Length`, `Frames`, `AlarmFrames`, `TotScore`, `AvgScore`, `MaxScore`,
  `Archived`, `Videoed`, `Uploaded`, `Emailed`, `Messaged`, `Executed`, `Notes`, `StateId`
)
VALUES
(
  1,
  'Front Entrance Motion Review',
  'Motion',
  DATE_SUB(NOW(), INTERVAL 12 MINUTE),
  DATE_SUB(NOW(), INTERVAL 10 MINUTE),
  640,
  480,
  120,
  120,
  12,
  100,
  5,
  10,
  0,
  0,
  0,
  0,
  0,
  0,
  'Front entrance activity review.',
  1
),
(
  1,
  'Reception Activity',
  'Motion',
  DATE_SUB(NOW(), INTERVAL 35 MINUTE),
  DATE_SUB(NOW(), INTERVAL 33 MINUTE),
  640,
  480,
  120,
  120,
  9,
  80,
  4,
  8,
  0,
  0,
  0,
  0,
  0,
  0,
  'Reception area activity review.',
  1
),
(
  1,
  'Archived maintenance review',
  'Motion',
  DATE_SUB(NOW(), INTERVAL 7 DAY),
  DATE_SUB(NOW(), INTERVAL 7 DAY) + INTERVAL 2 MINUTE,
  640,
  480,
  120,
  120,
  12,
  100,
  5,
  10,
  1,
  0,
  0,
  0,
  0,
  0,
  'Legacy camera maintenance review.',
  1
);

INSERT INTO Tags (`Name`)
VALUES ('Migration Review');

INSERT INTO Events_Tags (`TagId`, `EventId`, `AssignedBy`)
SELECT T.Id, E.Id, 1
FROM Tags AS T
JOIN Events AS E ON E.Name IN ('Front Entrance Motion Review', 'Reception Activity')
WHERE T.Name = 'Migration Review';

-- Keep the Web Flag in an orphaned Event_Data row: ZoneMinder 1.37.63
-- renders Event_Data for real events, but the classic UI has no event page
-- for this unreferenced EventId. Per-user API access is disabled above.
INSERT INTO Event_Data (`EventId`, `MonitorId`, `FrameId`, `Timestamp`, `Data`)
VALUES (999999, NULL, NULL, NOW(3), 'TTP{cctv_web_monitor_notes_8e4d6f2a}');
