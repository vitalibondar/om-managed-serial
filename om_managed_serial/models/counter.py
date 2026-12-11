from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError

from .tools import (
    JUMP_LIMIT, LIMIT, STOCK_USAGES, client_key, format_name, is_trusted, parse_name, trusted,
    untrusted)

ADMIN_GROUP = "om_managed_serial.group_managed_serial_admin"


def check_admin(env):
    if not (env.su or env.user.has_group(ADMIN_GROUP)):
        raise AccessError(env._(
            "Only a Managed Serial Administrator can do this. "
            "Ask your administrator."
        ))


def check_jump(env, product, last, new, confirmed):
    """The counter never goes back, so a big rise is asked twice.

    ``confirmed`` is an argument of the administrator action (the box of
    its dialog). It is never read from the context of the request (7.5).
    """
    if new - last <= JUMP_LIMIT or confirmed is True:
        return
    raise UserError(env._(
        "Product %(product)s: the counter is at %(last)s and would jump to %(new)s. "
        "The counter never goes back; %(left)s numbers would be left. "
        "If this is right, tick \"Confirm the jump\" and apply again.",
        product=product.sudo().display_name, last=last, new=new, left=LIMIT - new))


class ManagedSerialCounter(models.Model):
    """One row per managed product, shared by all companies.

    The row is the lock for issuing: it is locked with SELECT ... FOR UPDATE,
    never the product itself, so other work on the product is not slowed.
    """

    _name = "om.managed.serial.counter"
    _description = "Managed Serial Counter"
    _rec_name = "prefix"
    _order = "prefix"

    product_id = fields.Many2one(
        "product.product", string="Product", required=True, readonly=True,
        ondelete="restrict", index=True,
        help="Product that this counter numbers.")
    prefix = fields.Char(
        required=True, readonly=True,
        help="Internal reference of the product when it became managed. Every number starts with it.")
    last_number = fields.Integer(
        string="Last Issued Number", readonly=True,
        help="Last number the counter gave out. It only grows.")
    managed = fields.Boolean(
        related="product_id.managed_serial", string="Managed",
        help="Off when the product was removed from management. The prefix and the counter stay reserved.")

    _sql_constraints = [
        ("product_uniq", "unique(product_id)",
         "This product already has a serial counter."),
        ("prefix_uniq", "unique(prefix)",
         "This internal reference is already reserved as a serial prefix of another product. "
         "Give this product another internal reference."),
        ("last_number_range", "CHECK(last_number >= 0 AND last_number <= %d)" % LIMIT,
         "The serial counter is out of range."),
    ]

    # ------------------------------------------------------------------
    # Guards: rows change only through the methods of this module
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        if not is_trusted(self.env):
            raise UserError(_(
                "Serial counters are created by Odoo when a product becomes managed. "
                "Press \"Enable Managed Serial\" on the product."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_trusted(self.env):
            raise UserError(_("A serial counter cannot be edited. Use \"Reconcile Counter\" on the product."))
        return super().write(vals)

    def unlink(self):
        raise UserError(_(
            "A serial counter cannot be deleted: its prefix and numbers stay reserved. "
            "To stop numbering, press \"Remove from Management\" on the product."))

    # ------------------------------------------------------------------
    # Issuing: the only way to create a managed number
    # ------------------------------------------------------------------
    @api.model
    def issue_serials(self, product_id, quantity, request_key, company_id=None):
        """Public entry point (RPC). Returns ``[{'id': .., 'name': ..}]``.

        Calling it again with the same ``request_key`` and the same
        arguments returns the same serial numbers. The key is kept in the
        key space of client requests: it cannot collide with the key of a
        document, whatever text the client sends.
        """
        product = self.env["product.product"].browse(product_id)
        company = self.env["res.company"].browse(company_id) if company_id else self.env.company
        lots = self._issue(product, quantity, company, client_key("rpc", request_key))
        return [{"id": lot.id, "name": lot.name} for lot in lots]

    @api.model
    def _issue(self, product, quantity, company, request_key, origin=False, ordinal=0):
        env = self.env
        # 1. Rights and arguments.
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
            raise UserError(_("The number of serial numbers to issue must be a whole number, 1 or more."))
        if not request_key or not isinstance(request_key, str):
            raise UserError(_(
                "A request key is required to issue serial numbers. Send a new unique key with each request."))
        product = env["product.product"].browse(product.id)
        company = env["res.company"].browse(company.id)
        if not product.exists() or not company.exists():
            raise UserError(_("Product or company not found. Check the IDs sent in the request."))
        env["stock.lot"].check_access("create")
        product.check_access("read")
        if not env.su and company not in env.user.company_ids:
            raise AccessError(_(
                "You have no access to company %s. Choose a company you work in, "
                "or ask the administrator for access.", company.display_name))
        sproduct = product.sudo()
        if not sproduct.managed_serial:
            raise UserError(_(
                "Product %s is not managed: Odoo does not issue numbers for it. "
                "Create its serial numbers as usual.",
                sproduct.display_name))

        # 2. Same key: same answer, nothing new.
        Request = env["om.managed.serial.request"].sudo()
        request = Request.search([("key", "=", request_key)])
        if request:
            same = (
                request.product_id == sproduct
                and request.quantity == quantity
                and request.company_id == company
                and (request.origin or False) == (origin or False)
            )
            if not same:
                raise UserError(_(
                    "This request was already used for something else. "
                    "Start the operation again."))
            return untrusted(request.lot_ids.sorted("om_number"), env)

        # 3. Lock the counter row and read it again under the lock.
        self.flush_model()
        env.cr.execute(
            "SELECT id, last_number FROM om_managed_serial_counter "
            "WHERE product_id = %s FOR UPDATE", [product.id])
        row = env.cr.fetchone()
        if not row:
            raise UserError(_(
                "Product %s has no serial counter. Ask the administrator.",
                sproduct.display_name))
        counter_id, last = row

        # 4. Next numbers.
        if last + quantity > LIMIT:
            raise UserError(_(
                "Product %(product)s: the serial counter is at %(last)s and the limit is %(limit)s. "
                "No number was issued. Contact the administrator.",
                product=sproduct.display_name, last=last, limit=LIMIT))
        prefix = sproduct.managed_serial_prefix
        numbers = list(range(last + 1, last + quantity + 1))
        names = [format_name(prefix, number) for number in numbers]

        # 5. A record with one of these names must not exist anywhere.
        Lot = env["stock.lot"]
        clash = Lot.sudo().search(
            [("product_id", "=", product.id), ("name", "in", names)], limit=1)
        if clash:
            raise UserError(_(
                "Product %(product)s: number %(name)s already exists but the counter does not know it. "
                "No number was issued. Ask the administrator to reconcile the counter.",
                product=sproduct.display_name, name=clash.name))

        # 6. Request, serial numbers, state rows.
        request = trusted(Request).create({
            "key": request_key,
            "product_id": product.id,
            "quantity": quantity,
            "company_id": company.id,
            "origin": origin or False,
            "ordinal": ordinal,
        })
        lot_company = sproduct.company_id.id or False
        lots = trusted(Lot).create([{
            "name": name,
            "product_id": product.id,
            "om_number": number,
            "company_id": lot_company,
            "om_request_id": request.id,
        } for name, number in zip(names, numbers)])
        trusted(env["om.managed.serial.state"].sudo()).create(
            [{"lot_id": lot.id} for lot in lots])

        # 7. Counter.
        trusted(self.sudo().browse(counter_id)).write({"last_number": last + quantity})
        env.flush_all()
        return untrusted(lots, env)

    @api.model
    def _issue_for_origin(self, product, count, company, origin):
        """Issue ``count`` numbers for a document (``origin``).

        Every unit of the document has a stable key ``<origin>:<n>``.
        Numbers already issued for the document that were never saved in an
        operation line are handed out again first: pressing the button
        twice, or after a lost connection, does not burn numbers.

        All or nothing: when one unit cannot be issued, the units issued
        before it in this call are taken back, even if the caller catches
        the error and carries on in the same transaction.
        """
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise UserError(_("The number of serial numbers to issue must be a whole number, 1 or more."))
        Request = self.env["om.managed.serial.request"].sudo()
        requests = Request.search([("origin", "=", origin), ("product_id", "=", product.id)])
        issued = requests.lot_ids
        free = (issued - issued._om_lots_in_use()).sorted("om_number")[:count]
        next_ordinal = max(requests.mapped("ordinal"), default=0) + 1
        lots = untrusted(free, self.env)
        with self.env.cr.savepoint():
            for index in range(count - len(free)):
                ordinal = next_ordinal + index
                lots |= self._issue(
                    product, 1, company, "%s:%s" % (origin, ordinal),
                    origin=origin, ordinal=ordinal)
        return lots

    # ------------------------------------------------------------------
    # Existing numbers: scan, adopt, reconcile
    # ------------------------------------------------------------------
    @api.model
    def _scan_lots(self, product, prefix):
        """Return ``(numbers, problems)`` for all serial numbers of the product.

        ``numbers`` maps canonical lots to their number; ``problems`` is a
        list of names that block management (duplicates, non-canonical).
        """
        lots = self.env["stock.lot"].sudo().search([("product_id", "=", product.id)])
        numbers, problems, seen = {}, [], {}
        for lot in lots:
            kind, number = parse_name(prefix, lot.name)
            if kind == "bad":
                problems.append(lot.name)
            elif kind == "om":
                if number in seen:
                    problems.append(lot.name)
                else:
                    seen[number] = lot
                    numbers[lot] = number
        return numbers, sorted(set(problems))

    @api.model
    def _adopt_lots(self, numbers):
        """Write the service number into existing canonical lots."""
        State = self.env["om.managed.serial.state"].sudo()
        for lot, number in numbers.items():
            if lot.om_number != number:
                trusted(lot).write({"om_number": number})
            if not State.search_count([("lot_id", "=", lot.id)]):
                trusted(State).create({"lot_id": lot.id})._refresh()

    def action_reconcile(self, new_value=0, confirm_jump=False):
        """Re-read existing numbers and raise the counter. Never lowers it.

        A rise by more than ``JUMP_LIMIT`` numbers is refused unless
        ``confirm_jump`` is given."""
        check_admin(self.env)
        # Several counters: lock them by ascending product ID (5.3).
        for counter in self.sudo().sorted(lambda counter: counter.product_id.id):
            self.flush_model()
            self.env.cr.execute(
                "SELECT last_number FROM om_managed_serial_counter WHERE id = %s FOR UPDATE",
                [counter.id])
            last = self.env.cr.fetchone()[0]
            product = counter.product_id
            if new_value and new_value < last:
                raise UserError(_(
                    "Product %(product)s: the counter is at %(last)s and cannot be lowered. "
                    "Enter a higher value, or 0 to only re-read the existing numbers.",
                    product=product.display_name, last=last))
            if new_value > LIMIT:
                raise UserError(_("The counter cannot go above %s. Enter a smaller number.", LIMIT))
            numbers, problems = self._scan_lots(product, counter.prefix)
            if problems:
                raise UserError(_(
                    "Product %(product)s has serial numbers that a person must fix first:\n%(names)s\n"
                    "Correct them with \"Correct Serial\", then reconcile the counter again.",
                    product=product.display_name, names="\n".join(problems)))
            target = max([last, new_value or 0] + list(numbers.values()))
            check_jump(self.env, product, last, target, confirm_jump)
            self._adopt_lots(numbers)
            if target != last:
                trusted(counter).write({"last_number": target})
            product.message_post(body=_(
                "Serial counter reconciled by %(user)s: %(old)s → %(new)s.",
                user=self.env.user.display_name, old=last, new=target))
        return True


class ManagedSerialRequest(models.Model):
    """Remembers which numbers were issued for which request key."""

    _name = "om.managed.serial.request"
    _description = "Managed Serial Issue Request"
    _rec_name = "key"
    _order = "id desc"

    key = fields.Char(
        required=True, readonly=True, index=True,
        help="Identifies what the numbers were issued for. The same key always returns the same numbers.")
    product_id = fields.Many2one(
        "product.product", required=True, readonly=True, ondelete="restrict",
        help="Product the numbers were issued for.")
    quantity = fields.Integer(required=True, readonly=True, help="How many numbers were asked for.")
    company_id = fields.Many2one(
        "res.company", required=True, readonly=True,
        help="Company of the operation that asked for the numbers.")
    origin = fields.Char(readonly=True, index=True, help="Document the numbers were issued for.")
    ordinal = fields.Integer(readonly=True, help="Place of the unit in its document: 1, 2, 3…")
    lot_ids = fields.One2many(
        "stock.lot", "om_request_id", string="Serial Numbers", readonly=True,
        help="Serial numbers issued for this request.")

    _sql_constraints = [
        ("key_uniq", "unique(key)",
         "This request was already processed. Open the operation again to see its serial numbers."),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        if not is_trusted(self.env):
            raise UserError(_(
                "Issue requests are recorded by Odoo only. "
                "Get numbers with \"Generate Serials/Lots\" in the operation."))
        return super().create(vals_list)

    def write(self, vals):
        raise UserError(_("An issue request cannot be changed: it records numbers that were already issued."))

    def unlink(self):
        raise UserError(_("An issue request cannot be deleted: it records numbers that were already issued."))


class ManagedSerialState(models.Model):
    """One row per managed number, shared by all companies.

    Every change of the stock of the number locks this row, recomputes the
    quantity over internal and transit locations of all companies and
    stores it. Two concurrent transactions therefore conflict on this row
    and one of them is retried by Odoo with fresh data.
    """

    _name = "om.managed.serial.state"
    _description = "Managed Serial Stock State"
    _rec_name = "lot_id"

    lot_id = fields.Many2one(
        "stock.lot", required=True, readonly=True, ondelete="cascade", index=True,
        help="Managed serial number.")
    quantity = fields.Float(
        readonly=True, digits="Product Unit of Measure",
        help="Units of this number in internal and transit locations of all companies together. At most 1.")

    _sql_constraints = [
        ("lot_uniq", "unique(lot_id)", "This serial number already has a state row."),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        if not is_trusted(self.env):
            raise UserError(_(
                "Serial state rows are maintained by Odoo only. Move the unit with a stock operation."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_trusted(self.env):
            raise UserError(_(
                "Serial state rows are maintained by Odoo only. Move the unit with a stock operation."))
        return super().write(vals)

    def _total(self, lot_id):
        """Units of the number in internal and transit locations of all
        companies. Only real units count: a negative row (left from before
        the module) must not hide a unit that lies somewhere else."""
        self.env["stock.quant"].flush_model(["quantity", "lot_id", "location_id"])
        self.env.cr.execute(
            "SELECT COALESCE(SUM(GREATEST(q.quantity, 0)), 0) FROM stock_quant q "
            "JOIN stock_location l ON l.id = q.location_id "
            "WHERE q.lot_id = %s AND l.usage IN %s", [lot_id, STOCK_USAGES])
        return self.env.cr.fetchone()[0]

    def _quantity_at(self, lot, location, package=None, owner=None):
        """Quantity of the number in exactly this place (location, package, owner)."""
        self.env["stock.quant"].flush_model(
            ["quantity", "lot_id", "location_id", "package_id", "owner_id"])
        self.env.cr.execute(
            "SELECT COALESCE(SUM(quantity), 0) FROM stock_quant "
            "WHERE lot_id = %s AND location_id = %s "
            "AND package_id IS NOT DISTINCT FROM %s AND owner_id IS NOT DISTINCT FROM %s",
            [lot.id, location.id, package and package.id or None, owner and owner.id or None])
        return self.env.cr.fetchone()[0]

    def _refresh(self):
        for state in self:
            total = self._total(state.lot_id.id)
            self.env.cr.execute(
                "UPDATE om_managed_serial_state SET quantity = %s WHERE id = %s",
                [total, state.id])
        self.invalidate_recordset(["quantity"])

    @api.model
    def _lock(self, lot):
        """Lock the state row of ``lot`` and return its id."""
        self.flush_model()
        self.env.cr.execute(
            "SELECT id FROM om_managed_serial_state WHERE lot_id = %s FOR UPDATE", [lot.id])
        row = self.env.cr.fetchone()
        if row:
            return row[0]
        state = trusted(self.sudo()).create({"lot_id": lot.id})
        state.flush_recordset()
        return state.id

    @api.model
    def _check_present(self, lot, delta, location, package=None, owner=None):
        """Before a stock change: a number leaves an internal or transit
        location only if it is there (same package, same owner).

        Plain Odoo would take the unit from stock without a serial, or let
        the number go negative; a negative row then hides a real unit of
        the same number in another place or company (9.3)."""
        if delta >= 0 or location.usage not in STOCK_USAGES:
            return
        rounding = lot.sudo().product_id.uom_id.rounding or 0.01
        if self._quantity_at(lot, location, package, owner) + delta < -rounding / 2:
            raise UserError(_(
                "Serial number %(name)s of %(product)s is not in the source location. "
                "Pick the number that is there, or receive this one first.",
                name=lot.sudo().name, product=lot.sudo().product_id.display_name))

    @api.model
    def _check_and_store(self, state_id, lot, delta):
        """After a stock change: at most one unit in stock, all companies together."""
        total = self._total(lot.id)
        rounding = lot.sudo().product_id.uom_id.rounding or 0.01
        if delta > 0 and total > 1 + rounding / 2:
            raise UserError(_(
                "Serial number %(name)s of %(product)s is already in use: "
                "one number is one unit. Contact the administrator.",
                name=lot.sudo().name, product=lot.sudo().product_id.display_name))
        self.env.cr.execute(
            "UPDATE om_managed_serial_state SET quantity = %s WHERE id = %s", [total, state_id])
        self.browse(state_id).invalidate_recordset(["quantity"])


class ManagedSerialRetired(models.Model):
    """Names taken away by a correction. They are never given out again."""

    _name = "om.managed.serial.retired"
    _description = "Retired Managed Serial Name"
    _rec_name = "name"

    product_id = fields.Many2one(
        "product.product", required=True, readonly=True, ondelete="restrict", index=True,
        help="Product of the withdrawn name.")
    name = fields.Char(
        required=True, readonly=True,
        help="Name taken away by a correction. It is never given out again.")
    lot_id = fields.Many2one(
        "stock.lot", readonly=True, ondelete="set null",
        help="Serial number that carried this name before the correction.")
    reason = fields.Char(readonly=True, help="Reason given for the correction.")

    _sql_constraints = [
        ("name_uniq", "unique(product_id, name)", "This name is already retired. Choose another number."),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        if not is_trusted(self.env):
            raise UserError(_(
                "Retired names are recorded by Odoo only. Use \"Correct Serial\" on the serial number."))
        return super().create(vals_list)

    def write(self, vals):
        raise UserError(_("A retired name cannot be changed: it stays withdrawn for good."))

    def unlink(self):
        raise UserError(_("A retired name cannot be deleted: it stays withdrawn for good."))
