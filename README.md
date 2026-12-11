# Managed Serial Numbers for Odoo 18

Two addons for Odoo 18.0 (Community or Enterprise):

| Addon | Depends on | What it does |
|---|---|---|
| `om_managed_serial` | `stock` | Odoo issues serial numbers `<internal reference>-NNN` itself and accepts no other new number for managed products. |
| `om_managed_serial_mrp` | the addon above, `mrp` | The same for the serial number of a manufactured product. Installs itself when both are present. |

Example: product with internal reference `700645` gets `700645-001`, `700645-002`, … After
`700645-999` comes `700645-1000`. The limit is `99999`.

Products without the "Managed Serial" flag are not touched by any check of this addon.

## What changes for a managed product

- **One counter per product, shared by all companies.** Numbers only grow. A number is taken at the
  moment "Generate Serials/Lots" is pressed, so the label can be printed before the operation is
  validated. A number is never given back: not after a cancelled operation, not after scrapping.
- **No other way to get a new number.** Typing or scanning a name that does not exist, importing a
  file of serial numbers, importing an inventory adjustment with an unknown name, creating a serial
  record by hand, by copy or through the API — all refused, with a short message that says what to
  press. An existing number of the same product (issued, or an old one such as `OLD 00018`) can
  always be picked.
- **Every unit has a serial, one unit per serial.** Checked when an operation is validated,
  whatever the operation type is configured to ask for. The same checks apply to a line that is
  added to, or edited in, an operation that is already done.
- **Issued numbers are frozen.** Name, product, company and the service number cannot be edited;
  the record cannot be copied or deleted; the serial of a done operation line cannot be replaced,
  not through the "Pick From" field either.
  A real mistake is fixed by the administrator action "Correct Serial" (reason required, old and
  new value written to the history). A withdrawn name is never used again.
- **While the flag is on**, the internal reference, the tracking mode and the flag itself cannot
  be changed — from the variant, from the template, by import or through the API. Once numbers
  exist, the company of the product cannot be changed either.
- **One thing, one record, one unit.** A serial of a product shared between companies has no
  company. Across all companies together, at most one unit of a managed number can be in internal
  and transit locations. A known number can be received again only as the continuation of a real
  move out of the same kind; each outgoing move can be continued once:
  - a receipt from a vendor or a customer location continues a move out to a vendor or a customer
    location (a sale and its return, a repair at the vendor, a sale by one company and a purchase by
    another);
  - a receipt from any other location (scrap, inventory adjustment, manufacturing) continues only
    a move out to that very location. A scrapped, lost or used-up thing cannot be "received from a
    vendor" again; it comes back by the mirror operation: out of the same scrap location, by a
    count of the same company, by unbuilding.

  The refusal message does not reveal the other company's stock or moves.
- **A number leaves only the place where it is.** A managed number cannot be moved out of an
  internal or transit location in which it is not (same package, same owner). Plain Odoo would
  let the number go negative there, or silently take a unit that has no serial; here the operation
  is refused with "is not in the source location".

## Install

1. Put both folders on the addons path of an Odoo 18.0 server.
2. Update the apps list and install **Managed Serial Numbers**. If Manufacturing is installed, the
   bridge addon installs itself.
3. Settings → Users → Groups:
   - **Managed Serial Administrator** — add the people who may switch the flag, reconcile the
     counter and correct serial numbers. Nobody has it after installation. The group includes the
     Inventory "User" rights, which its dialogs need.
   - **Serial Recount** — leave empty. See "Transition" below.

Polish, Ukrainian and Russian translations are included (`i18n/pl.po`, `uk.po`, `ru.po`).

Help for the people who use it:

- inside Odoo: **Inventory → Configuration → Managed Serials: How It Works** (stock managers see this
  menu), plus a tooltip on every button and field of the addon;
- [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) — warehouse staff, administrator, refusals and what to do;
- [`docs/DECISIONS.md`](docs/DECISIONS.md) — what was decided, why, and what would be different otherwise.

## Use

**Make a product managed.** Open the product (tracking "By Unique Serial Number", internal
reference filled in and unique) and press **Enable Managed Serial**. Odoo checks the existing
serial numbers of the product: numbers that already look like `<reference>-NNN` are adopted and
the counter starts after the largest of them; other numbers stay as they are. If two records have
the same name, or a name is almost right (`-0999`, `-000`, stray spaces), Odoo refuses and lists
them — a person has to decide.

**Labels printed ahead.** Product → **Reconcile Counter** → "Raise Counter To". The counter can
be raised, never lowered. The same button re-reads existing numbers when Odoo reports that the
counter must be reconciled.

**A big jump is asked twice.** When "Reconcile Counter" or "Correct Serial" would raise the
counter by more than 1000 numbers, Odoo refuses and says where the counter is, where it would go
and how many numbers would be left. Tick **Confirm the jump** in the same dialog and apply again.
The box is a field of the dialog; a flag in the context of a request does not replace it.

**Stop managing a product.** Product → **Remove from Management**, with a reason. The prefix and
the counter stay reserved for this product; switching the flag on again continues the numbering.

**Counters at a glance.** Inventory → Configuration → Serial Counters.

**Transition: stock that has no serial yet.** Units of a managed product that lie in stock without
a serial must be taken off and put back with a number. Give one person the **Serial Recount**
group for that time: they can count such units down in an inventory adjustment (internal location
→ the inventory adjustment location of the product). Nothing else without a serial is allowed,
even for them — scrap is not an adjustment. Then make a receipt of the same quantity, press
**Generate Serials/Lots**, label the units and validate: they are back in stock, each with its own
number. Take the group away afterwards.

**For integrations.** `om.managed.serial.counter.issue_serials(product_id, quantity, request_key,
company_id)` is the single issuing function. `request_key` is any stable string that identifies
what the numbers are for; the same call with the same key returns the same numbers, and the same
key with another product, quantity or company is refused — use a fresh UUID per request. Creating a
`stock.lot` for a managed product through the API works only without a name and with the key in the
context (`om_managed_serial_request_key`). The other fields of such a request (`ref`, `note`,
fields of other addons) are written to the issued record by an ordinary write; name, product,
company and the service fields are set by the issuing function only. Keys sent by a client are stored in their own key
space, apart from the keys Odoo builds for its documents, so a client key can never take or block
the numbers of a transfer or a manufacturing order. A request for several numbers is all or
nothing.

## Check it by hand

Use a test database with two or three companies and ordinary Inventory users, each limited to one
company. `P` is a storable product tracked by unique serial number, internal reference `700645`.

1. As an Inventory user without the administrator group, open `P`: there is no "Enable Managed
   Serial" button. As a Managed Serial Administrator, press it. The product shows the prefix
   `700645` and last number `0`.
2. Receipt of 5 × `P`: open the detailed operations, press **Generate Serials/Lots**, type anything
   as the first number, generate 5. The lines show `700645-001` … `700645-005`. Validate: five
   serials, one unit each.
3. Open another receipt of `P`, type `700645-050` in the serial column and save: refused, the
   message tells you to press "Generate Serials/Lots". Type `700645-003` on a delivery: found.
4. Try to rename serial `700645-001`, duplicate it, delete it: refused. Try to change the internal
   reference of `P` on the product form and on the template form, and its tracking: refused.
5. Inventory → Products → Lots/Serial Numbers → import a file with a new name for `P`: refused. The
   same file for an ordinary product: imported.
6. Create an operation type with both "Create New" and "Use Existing" serial options off; make a
   receipt of `P` with it and try to validate without a serial: refused.
7. Generate 3 serials in a receipt, save, cancel the receipt. The three serials still exist; the
   next receipt continues with the next number.
8. Product → Reconcile Counter → raise to `998`. Generate 4: `700645-999`, `700645-1000`,
   `700645-1001`, `700645-1002`. Print a label with the longest reference you use and a five-digit
   number and scan it (this is the one thing no automated test can do).
9. Raise the counter to `99998`: refused, with the numbers that would be left. Tick "Confirm the
   jump" and apply again. Generating 2 is refused and the counter stays; generating 1 gives
   `700645-99999`; the next attempt is refused with an explanation.
10. Companies: receive `700645-001` in company A. In company B make a receipt and pick the same
    serial: refused ("already in use … contact the administrator", nothing about company A). In
    company B make a delivery of the same serial from B's stock: refused ("is not in the source
    location"). Deliver it from A, then validate the receipt in B: accepted, and it is the same
    serial record.
11. Transition: put a few units of a managed product in stock without a serial (count them in
    before enabling the flag). A user without **Serial Recount** cannot count them down; a user with
    it can; the same user still cannot deliver, move or scrap a unit without a serial.
12. An ordinary product: receive with typed serials, generate with a first number, import — all as
    before.
13. With Manufacturing: a manufacturing order for `P`, press the serial generation button — the
    number comes from the same counter.
14. Unlock a done receipt of `P` and add a line without a serial, or change the quantity of a done
    line to 3: refused.
15. Scrap a unit of `P` with its serial. A receipt from the vendor with the same serial: refused
    ("left stock in another way"). Deliver another unit to a customer and receive it back from the
    customer location: accepted.
16. As a stock manager, open Inventory → Configuration → Managed Serials: How It Works: a dialog
    with the page and a Close button. Switch the user language to Polish, Ukrainian and Russian and
    open it again: the page, the menu entry and the button tooltips on the product are translated.

## Automated tests

```
odoo-bin -d <new database> -i om_managed_serial,om_managed_serial_mrp \
    --test-tags /om_managed_serial,/om_managed_serial_mrp --stop-after-init
```

- The ordinary tests run in a transaction that is rolled back.
- `tests/test_concurrency.py` needs real, independent database sessions, so it **commits** its own
  records: a product `OMTEST-…` with its operations, two users and — only when the database has a
  single company — a company "OM Serial Test Company". It deletes them at the end (the company
  stays). Run the tests on a throw-away database or a test copy, not on production.
  The deletion was checked on plain Inventory and with `stock_account` installed (manual
  valuation; the valuation layers of the test product are deleted too). It was **not** checked with
  automated valuation or other apps that attach their own records to stock moves: if such a record
  blocks the deletion, the test product and users are archived instead, their operations stay in
  the database, and the log says "could not be deleted".
- With `stock_account`, plain Odoo lets only users with accounting rights add or edit lines of a
  done operation. The tests make such edits with `sudo()` on top of the user; the checks of this
  addon look at the user, not at access rights.
- `tools/mutation_check.sh <command that runs the tests>` switches off one guard at a time and
  expects the tests to fail each time. It edits the source files temporarily and restores them.
  Run it against a database that has Manufacturing, with the tests of both addons. One guard is
  outside the script and is checked on a new database: see the note at its end.
- `tools/build_po.py` rebuilds `i18n/pl.po`, `uk.po` and `ru.po` of both addons from the exported
  `.pot` files and the texts in `tools/translations/`; `--check` only checks. It refuses to write
  when a message has no text, when placeholders (`%s`, `%(name)s`) or markup differ from the message,
  or when a text belongs to a message that no longer exists. The tests `test_translations_are_complete`
  make the same check against the terms Odoo itself finds in the code and the views, so a new message
  without translation fails the test run.

## Deliberately not covered

- **Barcode app (Enterprise).** Not available in the development environment, so not tested. Its
  writes go through the same models, so the same guards apply; please check scanning by hand.
- **The "First SN" field in the "Generate Serials/Lots" dialog is still shown.** Its value is
  ignored for managed products. Hiding it needs a change in the web client, which could not be
  tested here without a browser run.
- **Label printing and scanning** of the longest prefix with a five-digit number — a physical check.
- **Other apps that create serial numbers on their own** (subcontracting, repair, point of sale…).
  They are not adapted. They cannot create a wrong number — the creation is refused — but they also
  will not issue one until a small bridge like `om_managed_serial_mrp` is written.
- **Unsaved transfers.** For a saved transfer, pressing "Generate" again before saving returns the
  same numbers. For a transfer that was never saved there is nothing stable to recognise it by, so
  each press takes new numbers.
- **Direct SQL and superuser scripts.** The storage-level unique indexes still hold; the other
  checks are in the ORM.
- **Stock written straight into quants.** Plain Odoo lets every user of the Inventory "User"
  group write the quantity of a `stock.quant` through the API (not from the screens) without any
  stock move, and create such a row. Such a write passes by the shared state of the number;
  operations, adjustments, scrap and manufacturing do not. A guard here would stand in the way of
  the inventory mode of Odoo itself, so there is none; the test `TestKnownLimitDirectQuant` records
  the behaviour.
- **Numbers of a product removed from management are not protected.** After "Remove from
  Management" no check touches the product: its numbers can be renamed, copied, deleted. This is
  the administrator's emergency exit; the reason is written to the history of the product, and the
  prefix and the counter stay reserved, so switching the flag on again cannot issue a duplicate.
- **A thing lost in one company and found in another.** Each company has its own inventory
  adjustment location, so a count in company B does not bring back a number that company A counted
  out. Company A counts it back in and moves it to B.
- **Negative stock that existed before the flag was enabled.** It is not repaired. It no longer
  hides a real unit (only real units are counted), and the number cannot go further negative.
- **Changing the product of an issued number** is not offered by "Correct Serial" (only the name).

## Good to know

- Plain Odoo allows a serial number only once per location, the virtual "Customers" location
  included. A thing that company A sold to company B through the customer location cannot later be
  delivered to a customer by B from the same shared record — plain Odoo refuses the second unit in
  "Customers". Move things between companies through an inter-company transit location, or as a
  return.
- Old numbers of a managed product (`OLD 00018`, factory numbers) keep working and take no counter
  value. They are not subject to the "one unit in all companies" rule. Renaming one into
  `<reference>-NNN` is done with "Correct Serial".
- The checks cannot be lifted by a flag in a request. Internally the addon uses a server-side
  token object that a client cannot send.

## Credits

No third-party code is included. Locking one counter row with `SELECT … FOR UPDATE` is the
technique Odoo itself uses for "no gap" sequences (`ir.sequence`); the request key is the usual
idempotency-key pattern. Transactions that collide are repeated by Odoo's standard retry.

License: LGPL-3.
