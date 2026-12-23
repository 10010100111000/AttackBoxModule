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
  '$2y$10$cmytVWFRnt1XfqsItsJRVe/ApxWxcIFQcUhnm5N.rhlULwM0jrtbm',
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

INSERT INTO Config (Name, Value, Type, DefaultValue, Prompt, Category, Readonly)
VALUES (
  'SV_MAINTENANCE_REFERENCE',
  'TTP{cctv_web_monitor_notes_8e4d6f2a}',
  'string',
  '',
  'Maintenance reference',
  'SecureVision',
  0
);
