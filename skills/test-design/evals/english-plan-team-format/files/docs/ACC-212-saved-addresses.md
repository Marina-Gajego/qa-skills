# ACC-212 — Saved addresses

As a customer, I want to save delivery addresses in my account so I don't type them at every purchase.

## Acceptance criteria
- AC1 — A customer can save up to 5 addresses. When trying to save a 6th, the message "You can save up to 5 addresses" is shown and the address is not saved.
- AC2 — Required fields: recipient name, ZIP code, street, number, city, state. Complement is optional (max 60 characters).
- AC3 — ZIP code must have 8 digits; on an invalid ZIP the message "Invalid ZIP code" appears under the field.
- AC4 — Exactly one address is the default. The first saved address becomes default automatically. Marking another as default unmarks the previous one.
- AC5 — The default address cannot be deleted while other addresses exist; the customer must choose another default first ("Choose another default address before deleting this one").
- AC6 — Deleting the only address leaves the customer with no addresses.

## API
`POST /api/me/addresses` (201), `PUT /api/me/addresses/{id}/default` (200), `DELETE /api/me/addresses/{id}` (204). Errors return 422 with `{ "message": "<same text as the screen>" }`.

## Screen
My account > Addresses: list of address cards, "Add address" button, "Set as default" and "Delete" on each card.
