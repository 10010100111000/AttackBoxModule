# Horizontall CVE-2019-18818 backend behavior

## Finding

The commonly documented reset-code object behavior is not limited to MongoDB. The SQL-backed Bookshelf adapter has its own plain-object filter behavior that explains the Strapi reset flaw.

Strapi 3.0.0-beta.17.4 passes the caller-supplied code value into the administrator query. Bookshelf 0.15.2 Sync.first(attributes) filters plain-object attributes before constructing the WHERE clause:

    const whereAttributes = _.omitBy(attributes, _.isPlainObject);

When the only search criterion is an object-valued resetPasswordToken, Bookshelf removes that criterion. It then applies LIMIT 1 and returns the first administrator record. This behavior is present in the upstream Bookshelf source:

https://github.com/bookshelf/bookshelf/blob/0.15.2/lib/sync.js

## Reconstruction controls

- Bookshelf 0.15.2 is pinned explicitly in the Strapi package dependencies.
- The source fingerprint checks the installed package version and exact object-filter implementation.
- The bootstrap does not seed a predictable reset token.
- An ordinary invalid string recovery code remains rejected.
- CI run 48403829313 invokes the real installed Bookshelf 0.15.2 Sync.first() implementation with both object and string criteria. It confirms the ORM behavior, but it does not invoke the Strapi HTTP reset controller. The exact HTTP reset-and-login path remains unverified; do not mark the password-reset stage accepted until that test passes. The latest passing run is 48405055109; it reruns the existing build/runtime suite but does not add an HTTP reset exploit test.
