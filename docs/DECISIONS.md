# Managed Serial Numbers — decisions

Each entry: what was decided, why, and what would be different otherwise. The behaviour itself is
described in the [README](../README.md); this file keeps the reasons, so that a later change can
weigh them.

## Numbers

**1. Odoo issues the number; nobody types or invents a new one.**
Why: when people make up numbers, several numbering styles appear side by side, and labels stop
matching records. Otherwise: every rule below would be advice, not a guarantee.

**2. Format `<internal reference>-NNN`, at least three digits, no reset after 999, limit 99999.**
Why: the reference ties the number to one product and is readable on a label; growing past 999
keeps the numbers unique without a second scheme. Otherwise: a reset would repeat numbers; a fixed
width would stop at 999. The label must fit the longest reference plus five digits — a physical
check, not a test.

**3. Opt-in per product (the "Managed Serial" flag); products without it are not touched by any check.**
Why: products are moved over one by one, and products with lots, factory serials or other schemes
keep working. Otherwise: one switch for all would break every product that numbers differently.

**4. The prefix is the internal reference at the moment the flag is switched on, and it is reserved
for that product for good — also after the flag is switched off.** While the flag is on, the
reference, the tracking and the flag cannot be changed by any path; once numbers exist, neither can
the company of the product. Why: a number must keep pointing to one product; a changed or reused
reference would make new numbers look like another product's. Otherwise: two products could issue
the same name.

**5. One counter per product, shared by all companies; it only grows; a number is taken when
"Generate" is pressed and never given back** (not after a cancelled operation, not after scrap).
Why: labels are printed before validation, so a given-back number might already be on a label.
Otherwise: no gaps, but duplicates on labels.

**6. One issuing function, with a request key and a lock on the counter row.** The same key returns
the same numbers; the same key with other parameters is refused; client keys live apart from the
keys Odoo builds for its documents; a request for several numbers is all or nothing. Concurrent
requests wait on the counter row (not on the product) and are repeated by Odoo's standard retry.
Why: a double click or a lost connection must not take new numbers; users in different companies
must get distinct numbers; locking the product would slow unrelated work. Otherwise: duplicates
under load, or numbers lost to retries.

**7. The key rules are also storage-level unique indexes** (product + number, name among managed
numbers, one counter per product, one request per key, one product per prefix). Why: they hold even
when code is bypassed. Not covered: direct SQL and superuser scripts can do anything except break
these indexes.

**8. Every way a serial can appear either goes through the issuing function or picks an existing
record.** A typed, scanned or imported name that does not exist, a copy, a record created by hand or
through the API — refused, with a message naming the button to press. Why: one third way would
reopen invented numbers. Otherwise: the guarantee leaks at the weakest path (usually import).

## Existing data

**9. Enabling adopts numbers that are already canonical and starts the counter after the largest;
old numbers stay usable and take no counter value; ambiguous names are listed, not fixed.**
Why: from an old "001" nobody can tell whether it meant `<reference>-001`; a person decides from the
label. Otherwise: a mass rename would guess, and a wrong guess cannot be undone without a trace.

**10. Units already in stock without a serial are taken off once and received again with a number,
through a temporary right ("Serial Recount") that allows only that count-down.** The group is empty
after installation. Why: such units would otherwise stay unnumbered for good; a broader right would
reopen the hole. Otherwise: either the rule "every unit has a serial" cannot be switched on, or it
has a permanent exception.

## Issued numbers

**11. Issued numbers are frozen. A real mistake is fixed only by "Correct Serial": administrator,
reason, old and new name in the history; a withdrawn name is never issued again; the counter can
only rise.** Only the name can be corrected, not the product. Why: the label and the record must
stay the same thing; reusing a name would make two things share it over time. Otherwise: silent
edits that nobody can trace back to a label.

**12. A counter jump of more than 1000 is asked twice, through a box in the dialog.** Why: the counter
never goes down, so a typo such as `99999` would end numbering for the product. The box is a field
of the dialog, not a flag in the request, so a script cannot tick it by accident (see 13).

**13. No flag in a request can lift a check.** The addon trusts itself through a server-side object
that a client cannot send. Why: any flag a client can send, a client can abuse.

## Companies

**14. One thing has one record and one number in all companies.** A serial of a product shared
between companies has no company; across all companies together at most one unit of a managed
number can be in internal and transit locations. The refusal does not reveal the other company's
stock or moves. Why: a shared record alone does not stop two companies from receiving the same thing
twice; the message must not leak data between companies.

**15. A known number comes back into stock only as the continuation of a real move out of the same
kind, and each move out can be continued once.** A receipt from a vendor or customer location
continues a move out to a vendor or customer location (a sale and its return, a repair at the vendor,
a sale by one company and a purchase by another); a receipt from any other location continues only a
move out to that very location. Why: a scrapped, lost or consumed thing must not be "received from a
vendor" again, which is how a second physical thing would get the same number. Consequence: a thing
lost in company A and found in company B is counted back in by A and moved to B.

**16. A number leaves only the place where it is.** Plain Odoo would let the stock of the number go
to −1 there, or silently take a unit without a serial. Why: a −1 in one company would hide a second
real unit in another, and the one-unit rule would be bypassed by two ordinary operations.
Consequence: when Odoo shows a number on the wrong shelf, the stock is corrected first. Negative
stock that existed before the flag is not repaired; only real units are counted.

**17. Every unit has a serial and every serial is one unit, checked at validation whatever the
operation type says — and again when a line of a done operation is added or edited.**
Why: operation type settings can be changed by many people; done operations can be unlocked.

## Deliberate limits

**18. "Remove from Management" really removes the protection.** Why: a product without the flag is
untouched by any check (decision 3); keeping guards would make the flag meaningless. The prefix and
the counter stay reserved, so switching the flag on again cannot issue a duplicate. It is the
administrator's emergency exit, with a reason in the history.

**19. Quantities written straight into stock quants through the API are not guarded.** Plain Odoo
allows this to every Inventory user (not from the screens). Why: a guard there would stand in the way
of Odoo's own inventory mode. A test records the behaviour, so a future Odoo that closes this path
will show it.

**20. Manufacturing is a separate bridge addon that installs itself; other apps are not adapted.**
Subcontracting, repair, point of sale and similar apps cannot create a wrong number — the creation
is refused — but they do not issue one either. Why: the core must run without those apps; each of
them needs its own small bridge, written when it is really used with managed products.

**21. The "First Serial Number" field of the Generate dialog stays visible and is ignored.** Why:
hiding it needs a change in the web client, which was not verified in a browser. Otherwise: an
unverified client change in every receipt.

**22. Not covered without a manual check:** the Barcode app (its writes go through the same models,
so the same checks should apply), label printing and scanning, unsaved transfers (no stable
identifier, so each press of Generate takes new numbers).

## Good to know

- Plain Odoo allows a serial only once per location, the virtual "Customers" location included. A
  thing that company A sold to company B through "Customers" cannot later be delivered by B to a
  customer from the same record. Move things between companies through a transit location, or as a
  return.
- Old numbers of a managed product keep working, are not subject to the one-unit rule, and are
  renamed into `<reference>-NNN` only with "Correct Serial".

## Help and translations

**23. Messages are short and say what to press or whom to ask; each names the product and, where
it helps, the number.** English in the code, translations in `.po` files (Polish, Ukrainian,
Russian); stock terms are the ones Odoo's own translations use. Why: the people who meet a refusal
are not the people who wrote the addon.

**24. The help page is a form view with static text, opened as a dialog from Inventory →
Configuration.** Why: it is translated by the standard mechanism, needs no JavaScript and no new
dependency, and a test can open it in every language. The menu is where stock managers look; other
users see the tooltips and the refusal messages.
