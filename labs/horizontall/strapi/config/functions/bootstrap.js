'use strict';

module.exports = async () => {
  const existing = await strapi.query('administrator', 'admin').findOne({
    email: 'admin@horizontall.test',
  });

  if (!existing) {
    const password = await strapi.admin.services.auth.hashPassword('HorizontallAdmin2026!');
    await strapi.query('administrator', 'admin').create({
      username: 'admin',
      email: 'admin@horizontall.test',
      password,
      blocked: false,
    });
  }
};
