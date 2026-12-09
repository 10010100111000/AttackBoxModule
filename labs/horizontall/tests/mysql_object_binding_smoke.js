'use strict';

// Non-exploit diagnostic: inspect how the exact mysqljs driver used by this
// Strapi build escapes an ordinary JavaScript object. No reset request is sent.
const mysql = require('/opt/strapi/myapi/node_modules/mysql');
const escaped = mysql.escape({ probe: 1 });
const tick = String.fromCharCode(96);
const expected = tick + 'probe' + tick + ' = 1';

if (escaped !== expected) {
  throw new Error('Unexpected mysql object escaping: ' + escaped);
}

console.log('mysqljs 2.18.1 object binding is escaped as a SQL assignment fragment:', escaped);
console.log('MongoDB comparison operators are not interpreted by this SQL driver.');
