const fs = require('fs');
const path = require('path');

const SALES_ROOT = '/home/dwight/sales';

function modeString(mode, isDirectory, isSymlink) {
  const bits = [
    [0o400, 'r'], [0o200, 'w'], [0o100, 'x'],
    [0o040, 'r'], [0o020, 'w'], [0o010, 'x'],
    [0o004, 'r'], [0o002, 'w'], [0o001, 'x']
  ];
  let value = bits.map((bit) => (mode & bit[0] ? bit[1] : '-')).join('');
  if (isDirectory) value = 'd' + value;
  else if (isSymlink) value = 'l' + value;
  else value = '-' + value;
  return value;
}

function accountNames() {
  const users = {};
  const groups = {};
  try {
    fs.readFileSync('/etc/passwd', 'utf8').split('\n').forEach((line) => {
      const fields = line.split(':');
      if (fields.length > 2) users[Number(fields[2])] = fields[0];
    });
    fs.readFileSync('/etc/group', 'utf8').split('\n').forEach((line) => {
      const fields = line.split(':');
      if (fields.length > 2) groups[Number(fields[2])] = fields[0];
    });
  } catch (error) {
    // Numeric ownership remains useful if account lookup is unavailable.
  }
  return { users, groups };
}

function resolveUserPath(input) {
  return path.resolve(SALES_ROOT, input || '.');
}

async function listDirectory(response, input) {
  const requested = input || '.';
  const resolved = resolveUserPath(requested);
  const entries = await fs.promises.readdir(resolved);
  const names = accountNames();
  const lines = [];

  for (const name of entries.sort()) {
    const fullPath = path.join(resolved, name);
    const stat = await fs.promises.lstat(fullPath);
    const mode = modeString(stat.mode, stat.isDirectory(), stat.isSymbolicLink());
    const owner = names.users[stat.uid] || String(stat.uid);
    const group = names.groups[stat.gid] || String(stat.gid);
    const date = stat.mtime.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    lines.push(mode + ' ' + owner + ' ' + group + ' ' + stat.size + ' ' + date + ' ' + name);
  }

  response.send('Fetching the directory listing of ' + requested + '/\n' + lines.join('\n'));
}

async function readFile(response, input) {
  const requested = input;
  const resolved = resolveUserPath(requested);
  try {
    const content = await fs.promises.readFile(resolved, 'utf8');
    response.send(
      '<!=====Contents of file ' + requested + '=====!>\n' +
      content.slice(0, 10000) +
      '\n<!=====End of file ' + requested + '=====!>'
    );
  } catch (error) {
    if (error.code === 'EACCES' || error.code === 'EPERM') {
      response.send('Access denied.');
      return;
    }
    response.send('Unable to read the requested file: ' + error.message);
  }
}

module.exports = function (robot) {
  robot.respond(/list(?:\s+(.+))?$/i, function (response) {
    listDirectory(response, response.match[1]).catch((error) => {
      response.send('Unable to list the requested directory: ' + error.message);
    });
  });

  robot.respond(/file\s+(.+)$/i, function (response) {
    readFile(response, response.match[1]).catch((error) => {
      response.send('Unable to read the requested file: ' + error.message);
    });
  });
};
