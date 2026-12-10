'use strict';

module.exports = {
  async find(ctx) {
    ctx.send(await strapi.query('review').find({ _sort: 'created_at:DESC' }));
  },
  async findOne(ctx) {
    const record = await strapi.query('review').findOne({ id: ctx.params.id });
    if (!record) return ctx.notFound();
    ctx.send(record);
  },
};
