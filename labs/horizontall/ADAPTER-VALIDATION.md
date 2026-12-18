# Horizontall CVE-2019-18818 backend behavior

## Finding

The SQL-backed Bookshelf adapter has a plain-object filter behavior that explains why the Strapi administrator reset flow is affected; this is not MongoDB operator injection.

Strapi `3.0.0-beta.17.4` passes the caller-supplied reset code into the administrator query. Bookshelf 0.15.2 `Sync.first(attributes)` filters plain-object attributes before constructing the WHERE clause:

```js
const whereAttributes = _.omitBy(attributes, _.isPlainObject);
```

When a plain object is used as the sole `resetPasswordToken` criterion, Bookshelf removes that criterion and then applies `LIMIT 1`. The ORM behavior is present in the upstream source:

https://github.com/bookshelf/bookshelf/blob/0.15.2/lib/sync.js

## Reconstruction controls and evidence

- Bookshelf 0.15.2 is pinned explicitly in the Strapi package dependencies.
- The source fingerprint checks the installed package version and exact object-filter implementation.
- The bootstrap creates the administrator without assigning a recovery token.
- CI invokes the installed `Sync.first()` method with both plain-object and ordinary string criteria. It verifies the former is omitted and the latter is retained as a WHERE condition.
- CI #88 verifies that an ordinary invalid string recovery code is rejected, the bootstrap administrator can still log in with the original password, and the reset-token database field remains empty.
- These checks establish the ORM root cause and the negative HTTP behavior. The positive HTTP reset path is now independently verified by player E2E #50194378080: a fresh non-root player obtains the administrator JWT through the vulnerable reset controller, uses the authenticated plugin-install command path to obtain the `strapi` SSH foothold, and retrieves the exact User Flag. A second fresh target repeats that path and continues through Laravel Ignition 2.5.1 / CVE-2021-3129 to UID 0 and the exact Root Flag.

The upstream Strapi fix stringifies the code before querying:

https://github.com/strapi/strapi/pull/4443

Advisory: https://github.com/advisories/GHSA-6xc2-mj39-q599


## Positive player-side validation

CI #50194378080 passed on commit `8f0259f1ff0fb725c17e06144b769dd568b85edc`. The player reaches the Strapi reset controller over HTTP from the public IP entry, uses the real object-filter behavior to obtain an administrator session, executes the genuine plugin-install command path, and authenticates over SSH as `strapi`. The User-stage target stops after the exact User Flag and confirms Root Flag denial. A separate clean Root target repeats the full path and verifies the Ignition PHAR-to-Root chain. The ORM test remains a focused root-cause check; it is no longer the only evidence for the vulnerability.
