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

  // Keep the public surface deliberately narrow: anonymous visitors may read
  // reviews, but must not enumerate or modify users or other application data.
  const publicRole = await strapi
    .query('role', 'users-permissions')
    .findOne({ type: 'public' }, []);

  if (!publicRole) {
    throw new Error('The Strapi public role was not initialized');
  }

  for (const action of ['find', 'findone']) {
    const criteria = {
      role: publicRole.id,
      type: 'application',
      controller: 'review',
      action,
    };
    const permission = await strapi
      .query('permission', 'users-permissions')
      .findOne(criteria, []);

    if (permission) {
      await strapi
        .query('permission', 'users-permissions')
        .update({ id: permission.id }, { enabled: true, policy: '' });
    } else {
      await strapi.query('permission', 'users-permissions').create({
        ...criteria,
        enabled: true,
        policy: '',
      });
    }
  }

  // Seed the same three public customer reviews exposed by the original API.
  // Match on the unique display name so repeated container starts stay safe.
  const sampleReviews = [
    {
      name: 'wail',
      description: 'This is good service',
      stars: 4,
    },
    {
      name: 'doe',
      description: "i'm satisfied with the product",
      stars: 5,
    },
    {
      name: 'john',
      description: 'create service with minimum price i hop i can buy more in the futur',
      stars: 5,
    },
  ];

  for (const review of sampleReviews) {
    const existingReview = await strapi.query('review').findOne({
      name: review.name,
    });

    if (!existingReview) {
      await strapi.query('review').create(review);
    }
  }
};
