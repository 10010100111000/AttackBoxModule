# Horizontall database-adapter compatibility investigation

## Why this is a blocker

The Strapi 3.0.0-beta.17.4 admin reset controller passes the request's code value directly into the following ORM lookup:

    findOne({ resetPasswordToken: code })

The upstream fix coerces code to a string. That establishes a type-validation defect, but it does not prove that every database adapter interprets a JSON object as a query operator.

The common public demonstration uses a MongoDB-style comparison object. This reconstruction instead uses:

- strapi-hook-bookshelf 3.0.0-beta.17.4
- Knex 0.19.5
- mysqljs 2.18.1
- MariaDB 10.5

In this stack, Knex 0.19.5 applies its own binding escaper before mysqljs receives the query. Knex serializes a plain JavaScript object with JSON.stringify and quotes it as a string value. The object is not interpreted as a MongoDB comparison operator. The earlier diagnostic incorrectly called mysqljs.escape directly; that is not the binding path used by Knex.

## What is proven

- The original vulnerable Strapi controller is present.
- The official Strapi fix changes the value to a string before the ORM lookup.
- The app is configured for Bookshelf/MySQL, not Mongoose/MongoDB.
- The bootstrap no longer pre-seeds a known reset token.
- An ordinary invalid string token is rejected.
- A benign diagnostic now calls Knex 0.19.5 makeEscape directly and verifies the actual object-binding representation.

## What is not proven

- That the commonly documented MongoDB operator payload can bypass the actual MySQL-backed admin reset route.
- That any alternate object shape produces a valid row match under the target MySQL schema.
- That the password reset stage can be used to obtain an admin JWT on this exact reconstructed database backend.

## Acceptance rule

Do not mark CVE-2019-18818 as exploitable until a disposable end-to-end test proves all of the following against the running container:

1. The initial admin has no known recovery token.
2. The real /admin/auth/reset-password route is used.
3. The actual Bookshelf/Knex/MySQL path returns an administrator record for an untrusted non-string code.
4. The route updates the administrator password and returns a valid JWT.
5. The new password can be used in a subsequent admin login.

If this cannot be demonstrated while retaining the original database engine, revise the attack path or disclose the reconstruction mismatch. Do not add a custom reset route, mock ORM, pre-seeded token, or MongoDB-only behavior to conceal the gap.
