'use strict';

// Exercise Knex 0.19.5's actual binding escaper used by the Bookshelf/MySQL
// adapter. This is a diagnostic only: it does not call the reset endpoint.
const { makeEscape } = require('/opt/strapi/myapi/node_modules/knex/lib/query/string');
const escape = makeEscape();

const comparisonObject = {};
comparisonObject[String.fromCharCode(36) + 'gt'] = 0;
const escaped = escape(comparisonObject);
const expected = "'" + JSON.stringify(comparisonObject) + "'";

if (escaped !== expected) {
  throw new Error('Unexpected Knex object binding: ' + escaped);
}

console.log('Knex 0.19.5 binds the JSON object as a quoted string:', escaped);
console.log('The object is not passed to MySQL as a MongoDB comparison operator.');
