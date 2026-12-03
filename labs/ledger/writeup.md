# Ledger - Verified Solution

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## Application and starting point

Ledger is a Flask invoice management application. Sellers maintain their own customers, products and invoices; administrators manage seller accounts. The application stores the authenticated seller identifier and role in a signed Flask session. A valid session establishes identity, but every object read and write still needs an authorization check against that identity.

The target exposes one HTTP service on port 8000. The demonstration seller account is documented in the Lab README. The second seller, its customer and its product are ordinary records in the same application database. The three training Flags are stored in those records; they are not exposed through special-purpose endpoints.

The normal workflow is: sign in, select a customer, add one or more products to an invoice, submit the invoice, and open the resulting invoice detail page. This workflow is useful for understanding the two object-level authorization failures: the first affects a read operation, while the second affects a write operation.
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN invoice-flag -->
## Invoice archive - horizontal access across sellers

After signing in as the demonstration seller, open the invoice list and inspect the links to individual invoices. The detail route is `/invoice/<invoice_id>`. The identifier is a database primary key, so it is an object reference supplied by the client.

The upstream route loads the requested record with `db.session.get(Invoice, invoice_id)`. In the original application, the handler then compares `invoice.s_id` with the seller ID in the session. The training patch removes that owner comparison while retaining the login and seller-role decorators. The route therefore verifies that the caller is a seller, but not that the requested invoice belongs to that seller.

Keep the login session in a cookie jar and request another seller's invoice:

```sh
curl -i -c ledger.cookies \\
  -d 'email=alex@ledger.local&password=ledger2026' \\
  http://TARGET:8000/login

curl -i -b ledger.cookies http://TARGET:8000/invoice/2
```

The response contains the invoice details and its customer information. The finance customer's display name contains the first Flag. This is a horizontal Insecure Direct Object Reference (IDOR): the caller remains in the seller role but crosses into another seller's data by changing an object identifier.

The important distinction is between authentication and object authorization. Requiring a valid session is not sufficient when a route accepts a client-controlled identifier. A robust implementation scopes the lookup to the current seller:

```python
invoice = Invoice.query.filter_by(
    invoice_no=invoice_id,
    s_id=session["user_id"],
).first_or_404()
```

The server should return a not-found or forbidden response when no owned invoice matches. Hiding links in the interface is not a security boundary because the route remains directly addressable.
<!-- TTP-WRITEUP:STAGE:END invoice-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN inventory-flag -->
## Stock transfer - a foreign product in a seller's invoice

The invoice creation page displays only products belonging to the current seller. The GET handler builds that list using a seller-scoped query:

```python
products = Product.query.filter_by(s_id=session["user_id"]).all()
```

That filtering controls what appears in the HTML form, but it does not secure the POST handler. When processing each submitted line item, the upstream code resolves the submitted product identifier with an unscoped primary-key lookup:

```python
product = db.session.get(Product, product_id)
```

It checks that the product exists and that sufficient stock is available, but does not compare the product's seller ID with the authenticated seller. A client can therefore submit an identifier that was not present in its own product dropdown.

The following request illustrates the relevant form fields. In a browser, the first item row is created by the Add Item control; an intercepted request contains the corresponding indexed fields. The CI seed uses a foreign product with ID `P003`:

```sh
curl -i -b ledger.cookies -c ledger.cookies \\
  -d 'customer_id=C001' \\
  -d 'due_date=2030-01-01' \\
  -d 'product_1_id=P003' \\
  -d 'quantity_1=1' \\
  -d 'discount_1=0' \\
  http://TARGET:8000/seller/invoices/create
```

The application accepts the product, creates an invoice owned by the current seller, and stores an invoice item referencing the foreign product. Opening the newly created invoice uses the ordinary invoice detail page, which renders the product name. The second Flag is part of that restricted product's name.

This is an object-level authorization failure in a write workflow. The request passes through a real invoice creation transaction and changes business data; it is not a fabricated success response or a dedicated Flag API. The E2E first creates a normal invoice with the seller's own product, then repeats the workflow with the foreign product reference and verifies the resulting invoice.

The fix is to resolve every submitted product using both the product ID and the current seller ID, reject foreign products, and perform this check in the same transaction as stock validation and invoice creation. A dropdown filtered by seller is useful for usability, but the server must independently enforce the same ownership rule.
<!-- TTP-WRITEUP:STAGE:END inventory-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN office-flag -->
## Office directory - vertical role authorization failure

The application distinguishes ordinary sellers from administrators. The seller management directory at `/admin/sellers` is intended to be administrator-only. The upstream route originally uses both `@login_required` and `@role_required('admin')`. The training patch retains the login requirement but removes the administrator-role decorator from this read route.

A seller who already has a valid session can consequently request the directory:

```sh
curl -i -b ledger.cookies http://TARGET:8000/admin/sellers
```

The response lists seller records, including the confidential office record. Its address field contains the third Flag. The caller has not become an administrator; instead, the server failed to authorize the caller's role for this particular route. This is a vertical privilege-boundary failure.

The other seller-management routes retain their administrator-role checks. In particular, a seller session requesting `/admin/sellers/S002/edit` is redirected to the login page, while a real administrator session can open the edit form. The negative control matters: it shows that the lab isolates the missing check to the directory read route rather than removing the entire role system.

Restore the administrator decorator and apply deny-by-default authorization to every administrative route. Review both read and write operations; protecting only mutations still allows confidential information to leak. Also minimize the fields returned in directory views so an administrator sees only the information required for the task.
<!-- TTP-WRITEUP:STAGE:END office-flag -->

## Verification scope

The dedicated workflow uses one real target container and an independent HTTP client. It verifies normal seller login and tenant-scoped lists, creates a legitimate invoice, retrieves the three Flags through their intended business boundaries, checks that an ordinary seller cannot open the admin edit form, verifies that an administrator can, and tests SMTP-free seller registration.

Evidence: [Ledger HTTP and desktop browser smoke #47143215578](https://github.com/10010100111000/AttackBoxModule/actions/runs/47143215578). All three real HTTP Flag stages and normal business/authorization controls passed. A minimal desktop Chromium smoke also opened the real seller/admin pages, confirmed upstream CSS/JS delivery and exercised invoice controls. No mobile or product-design audit is performed.
