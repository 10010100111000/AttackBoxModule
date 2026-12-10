'use strict';

const assert = require('assert');
const Sync = require('/opt/strapi/myapi/node_modules/bookshelf/lib/sync');

async function main() {
  let whereCriteria;
  let limitValue;
  const query = {
    where(criteria) {
      whereCriteria = criteria;
      return this;
    },
    limit(value) {
      limitValue = value;
      return this;
    },
  };
  const model = {
    idAttribute: 'id',
    tableName: 'strapi_administrator',
    relatedData: null,
    format(attributes) {
      return attributes;
    },
    query() {
      return query;
    },
    resetQuery() {
      return this;
    },
  };

  const sync = new Sync(model);
  sync.select = async () => [];

  await sync.first({ resetPasswordToken: { probe: 'object-type' } });
  assert.strictEqual(whereCriteria, undefined);
  assert.strictEqual(limitValue, 1);

  whereCriteria = undefined;
  limitValue = undefined;
  await sync.first({ resetPasswordToken: 'ordinary-invalid-string' });
  assert.deepStrictEqual(whereCriteria, {
    'strapi_administrator.resetPasswordToken': 'ordinary-invalid-string',
  });
  assert.strictEqual(limitValue, 1);

  console.log('Bookshelf 0.15.2 Sync.first omits plain-object criteria and retains string criteria.');
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
