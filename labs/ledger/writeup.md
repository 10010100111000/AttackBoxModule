# Ledger - Solution

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## Application and starting point

Ledger is a Flask invoice management application. Sellers maintain their own customers, products and invoices; administrators manage seller accounts. A signed Flask session identifies the current user and role. Authentication does not authorize access to every record: each route must check object ownership and required role.

The target exposes one HTTP service on port 8000. A demonstration seller account is provided in the Lab README. Other seller records and their private business data are ordinary application records.
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN invoice-flag -->
## Invoice archive - cross-seller access

Authenticate as the demonstration seller and inspect the invoice list. The invoice detail route retrieves a record by primary key and requires a valid login. In the training build, it no longer compares the invoice seller ID with the seller ID in the session. Requesting another seller's invoice therefore crosses the tenant boundary.

The response renders the invoice customer details. The finance seller's customer record contains the first Flag in its ordinary display name. This is an Insecure Direct Object Reference (IDOR): the identifier selects an object, but the server checks only authentication, not authorization for that object.

Fix the lookup by scoping it to both invoice ID and current seller ID, returning 404 or 403 when no owned record matches. Hiding links in the UI is not authorization.
<!-- TTP-WRITEUP:STAGE:END invoice-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN inventory-flag -->
## Stock transfer - foreign product reference

Invoice creation is a normal seller operation. The browser submits a product identifier for each line item. The upstream handler loads the product by primary key but does not verify that its seller ID matches the current seller. Another seller's product can therefore be attached to the current seller's invoice.

The second Flag is part of the restricted product's ordinary name. After the invoice is committed, the standard invoice detail page renders that name. This is an object-level authorization failure in a write workflow, not an artificial flag endpoint.

Resolve each product using both product ID and current seller ID, and perform the check in the same transaction as stock validation and invoice creation. A filtered UI dropdown cannot replace server-side validation.
<!-- TTP-WRITEUP:STAGE:END inventory-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN office-flag -->
## Office directory - role boundary failure

The seller directory is intended for administrators. The training patch retains the login requirement but removes the admin role decorator from this read route. A seller with a valid session can therefore open the directory.

The directory renders all seller records, including a confidential office record whose address contains the third Flag. This is a vertical privilege-boundary failure: authentication succeeded, but the route did not authorize the caller's role.

Restore the administrator role check and apply deny-by-default authorization to every administrative endpoint. Sensitive fields should also be minimized in list views.
<!-- TTP-WRITEUP:STAGE:END office-flag -->
