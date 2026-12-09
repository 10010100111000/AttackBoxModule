'use strict';

module.exports = async () => {
  const existing = await strapi.query('administrator', 'admin').findOne({
    email: 'admin@horizontall.test',
  });

  if (!existing) {
    const seedPassword = process.env.STRAPI_ADMIN_PASSWORD;
    if (!seedPassword) {
      throw new Error('STRAPI_ADMIN_PASSWORD is required for the initial lab account');
    }

    const account = {
      username: 'admin',
      email: 'admin@horizontall.test',
      password: await strapi.admin.services.auth.hashPassword(seedPassword),
      blocked: false,
    };
    // Do not seed a known recovery code. The first stage must exercise the
    // upstream reset-handler behavior, not a predictable bootstrap shortcut.
    await strapi.query('administrator', 'admin').create(account);
  }
};
