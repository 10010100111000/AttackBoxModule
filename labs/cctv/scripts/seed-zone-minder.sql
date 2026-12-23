USE zm;

UPDATE Users
SET Password = '$2y$10$t5z8uIT.n9uCdHCNidcLf.39T1Ui9nrlCkdXrzJMnJgkTiAvRUM6m',
    Name = 'admin',
    Enabled = 1,
    Stream = 'View',
    Events = 'Edit',
    Control = 'Edit',
    Monitors = 'Edit',
    Groups = 'Edit',
    Devices = 'Edit',
    Snapshots = 'Edit',
    System = 'Edit'
WHERE Username = 'admin';

INSERT INTO Users (Username, Password, Name, Email, Enabled, Stream, Events, Control, Monitors, Groups, Devices, Snapshots, System, TokenMinExpiry, APIEnabled, HomeView)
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
  1,
  ''
),
(
  'superadmin',
  '$2y$10$cmytVWFRnt1XfqsItsJRVe/ApxWxcIFQcURnm5N.rhlULwM0jrtbm',
  '',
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
  1,
  ''
);

INSERT INTO Monitors (
  Name, Notes, Type, Function, Enabled, Path, Width, Height,
  Protocol, Method, Host, Port, SubPath, Colours, Palette, Orientation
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
  MonitorId, StateId, Name, Cause, StartDateTime, EndDateTime,
  Width, Height, Length, Frames, AlarmFrames, TotScore, AvgScore, MaxScore,
  Archived, Videoed, Uploaded, Emailed, Messaged, Executed, Notes
)
VALUES (
  1,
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
  'TTP{cctv_web_monitor_notes_8e4d6f2a}'
);

INSERT INTO Events (
  MonitorId, StateId, Name, Cause, StartDateTime, EndDateTime,
  Width, Height, Length, Frames, AlarmFrames, TotScore, AvgScore, MaxScore,
  Archived, Videoed, Uploaded, Emailed, Messaged, Executed, Notes
)
VALUES (
  1,
  1,
  'Front entrance activity',
  'Motion',
  DATE_SUB(NOW(), INTERVAL 10 MINUTE),
  DATE_SUB(NOW(), INTERVAL 8 MINUTE),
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
  'Routine front entrance monitoring activity.'
);

SET @cctv_visible_event_id = LAST_INSERT_ID();

INSERT INTO Events (
  MonitorId, StateId, Name, Cause, StartDateTime, EndDateTime,
  Width, Height, Length, Frames, AlarmFrames, TotScore, AvgScore, MaxScore,
  Archived, Videoed, Uploaded, Emailed, Messaged, Executed, Notes
)
VALUES (
  1,
  1,
  'Side entrance activity',
  'Motion',
  DATE_SUB(NOW(), INTERVAL 20 MINUTE),
  DATE_SUB(NOW(), INTERVAL 18 MINUTE),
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
  'Routine side entrance monitoring activity.'
);

SET @cctv_secondary_event_id = LAST_INSERT_ID();
INSERT INTO Tags (Name, CreatedBy, LastAssignedDate)
VALUES ('Migration Review', 1, NOW());
SET @cctv_tag_id = LAST_INSERT_ID();
INSERT INTO Events_Tags (TagId, EventId, AssignedBy)
VALUES
  (@cctv_tag_id, @cctv_visible_event_id, 1),
  (@cctv_tag_id, @cctv_secondary_event_id, 1);
