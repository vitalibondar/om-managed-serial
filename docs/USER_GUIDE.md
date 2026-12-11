# Managed Serial Numbers — user guide

For a **managed** product Odoo gives every unit its own serial number `<internal reference>-NNN`
(`700645-001`, `700645-002`, …, after `-999` comes `-1000`). Nobody types or invents a new number.
One number is one unit, in all companies together, for good. Products without the "Managed Serial"
flag work exactly as before.

The same text is inside Odoo: **Inventory → Configuration → Managed Serials: How It Works**.
Buttons and fields of the addon have tooltips. Polish, Ukrainian and Russian are included.

## Warehouse staff

**Receipt.** Open the receipt → detailed operations → **Generate Serials/Lots** → enter how many units
→ Generate. The "First Serial Number" field is ignored: Odoo gives the next numbers itself. Print the
labels, put them on the things, validate.

- The number is taken when you press the button. A cancelled receipt does not give it back; the next
  receipt simply continues.
- Save the receipt once before you press Generate. Then pressing Generate again before the lines are
  saved returns the same numbers. On a receipt that was never saved, each press takes new numbers.

**A thing that already has a number** (a return from a customer, a repair at the vendor, a move
between companies, an old number such as `OLD 00018`): type or scan the number, or pick it from the
list. Existing numbers of the product are always found.

**Manufacturing.** In the manufacturing order, press the button next to the Lot/Serial Number field
that creates a new number. Batch production gives each unit its own number the same way. Both use
the same counter as receipts.

**Every line is one unit with one number.** A line without a number, or with a quantity above 1, is
refused when you validate — whatever the operation type says.

## Administrator

You need the group **Managed Serial Administrator** (Settings → Users → Groups). Nobody has it after
installation.

| Task | Where | Note |
|---|---|---|
| Make a product managed | Product → **Enable Managed Serial** | Tracking "By Unique Serial Number", internal reference filled in and unique. Numbers already in the form `<reference>-NNN` are adopted; the counter starts after the largest. Old numbers stay. Duplicates or almost-right names (`-0999`, `-000`, spaces) are listed: rename them first. |
| Labels printed ahead | Product → **Reconcile Counter** → "Raise Counter To" | The counter only grows. |
| Big jump (more than 1000) | same dialog, or **Correct Serial** | Odoo refuses once and shows where the counter would go. Tick **Confirm the jump** and apply again. |
| A number is really wrong | Serial number → **Correct Serial** | Reason required. Old and new name go to the history; the old name is never issued again. Only the name can be corrected, not the product. |
| Old number bound to one company | Serial number → **Share between Companies** | Only when it has no open operations or reservations. |
| Stop managing a product | Product → **Remove from Management** | Emergency exit, reason required. The numbers are no longer protected; the prefix and the counter stay reserved, so enabling again continues the numbering. |
| See all counters | Inventory → Configuration → **Serial Counters** | |

**Units in stock without a number** (before the product became managed) cannot be moved, delivered
or scrapped. Give them numbers once:

1. Give one person the group **Serial Recount** for this time.
2. That person counts these units down in Physical Inventory.
3. Make a receipt of the same quantity, press **Generate Serials/Lots**, label, validate.
4. Take the group away again.

The group allows nothing else without a number — not a delivery, not a move, not scrap.

## Typical refusals

| Odoo says | What it means | What to do |
|---|---|---|
| "… number … does not exist for it. Press Generate Serials/Lots" | A new number was typed, scanned or imported. | Press **Generate Serials/Lots**, or pick a number that exists. |
| "every unit needs a serial number" | A line has no number. | Generate, or pick an existing number. |
| "one serial number is exactly one unit" | A line has a quantity above 1. | Split it into lines of 1. |
| "is not in the source location" | In Odoo the number is somewhere else. | Pick the number that is here. If the thing really is here, first move it in Odoo with an internal transfer from where Odoo shows it. |
| "is already in use" | The number is already in stock, maybe in another company. The message does not say where. | Ask the administrator. |
| "left stock in another way (scrap, count, manufacturing)" | It was scrapped, counted out or consumed. It cannot be "received from a vendor". | Bring it back the same way: out of the same scrap location, by a count in the same company, by unbuilding. |
| "cannot be edited / duplicated / deleted" | Issued numbers do not change. | A real mistake: the administrator uses **Correct Serial**. An unused number does no harm: leave it. |
| "the counter does not know it" | Someone created this number around the checks. | Administrator: **Reconcile Counter**. |
| "would jump to …" | The counter would grow by more than 1000. | If that is right, tick **Confirm the jump** and apply again. |
| "the limit is 99999" | All numbers of the product are used. | Ask the administrator. |
| "Only a Managed Serial Administrator can do this" | The action needs the administrator group. | Ask the administrator. |

A thing lost in company A and found in company B: company A counts it back in and moves it to B.
A count in B is refused, because each company has its own inventory adjustment location.
