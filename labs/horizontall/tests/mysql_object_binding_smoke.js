'use strict';

// Reproduce the actual mysqljs formatting step used by Knex's MySQL dialect.
// Knex sends SQL plus raw bindings to connection.query(); mysqljs then formats
// those bindings with SqlString.format. This diagnostic sends no network query.
const mysql = require('/opt/strapi/myapi/node_modules/mysql');
const comparisonObject = {};
comparisonObject[String.fromCharCode(36) + 'gt'] = 0;
const sql = mysql.format(
  'SELECT id FROM strapi_administrator WHERE resetPasswordToken = ?',
  [comparisonObject]
);
const tick = String.fromCharCode(96);
const expected = 'SELECT id FROM strapi_administrator WHERE resetPasswordToken = ' +
  tick + String.fromCharCode(36) + 'gt' + tick + ' = 0';

if (sql !== expected) {
  throw new Error('Unexpected mysqljs query formatting: ' + sql);
}

console.log('mysqljs 2.18.1 formats the object binding as SQL syntax:', sql);
console.log('This is not MongoDB operator evaluation; the emitted identifier is not a reset-token value.');
