from odoo import _, api, fields, models
from odoo.exceptions import UserError

from .counter import check_admin, check_jump
from .tools import LIMIT, client_key, format_name, is_trusted, parse_name, trusted

REQUEST_KEY = "om_managed_serial_request_key"
# Fields of a managed number that only the issue function sets. Everything
# else a direct creation was given is written to the issued record.
ISSUED_FIELDS = ("name", "product_id", "company_id", "om_number", "om_request_id")


class StockLot(models.Model):
    _inherit = "stock.lot"

    om_number = fields.Integer(
        string="Managed Number", readonly=True, copy=False,
        help="Service number of a serial issued by Odoo for a managed product.")
    om_request_id = fields.Many2one(
        "om.managed.serial.request", string="Issue Request", readonly=True,
        copy=False, index="btree_not_null", ondelete="restrict",
        help="Request that issued this number. Set by Odoo.")
    om_product_managed = fields.Boolean(
        related="product_id.managed_serial", string="Managed Product",
        help="Odoo issues the serial numbers of this product itself.")

    def init(self):
        super().init()
        # Storage-level guarantees (partial unique indexes cannot be
        # declared through _sql_constraints).
        self.env.cr.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS stock_lot_om_product_number_uniq "
            "ON stock_lot (product_id, om_number) WHERE om_number > 0")
        self.env.cr.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS stock_lot_om_name_uniq "
            "ON stock_lot (name) WHERE om_number > 0")

    # ------------------------------------------------------------------
    # Guards
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        if is_trusted(self.env):
            return super().create(vals_list)
        default_product = self.env.context.get("default_product_id")
        product_ids = {vals.get("product_id") or default_product for vals in vals_list}
        managed = self.env["product.product"].sudo().browse(
            [pid for pid in product_ids if pid]).filtered("managed_serial")
        for vals in vals_list:
            if vals.get("om_number") or vals.get("om_request_id"):
                raise UserError(_(
                    "The managed number of a serial is set by Odoo only. Leave this field out of the request."))
        if not managed:
            return super().create(vals_list)

        Counter = self.env["om.managed.serial.counter"]
        # The key comes from the client: it lives in the key space of
        # direct requests and can never be the key of a document.
        key = client_key("create", self.env.context.get(REQUEST_KEY))
        # First pass: refuse before anything is issued; give every unit its
        # key by its place in the request.
        units = []
        for index, vals in enumerate(vals_list):
            product = managed.browse(vals.get("product_id") or default_product)
            if product not in managed:
                continue
            if vals.get("name"):
                raise UserError(_(
                    "Product %s is managed: a serial number cannot be typed or imported. "
                    "Press \"Generate Serials/Lots\" in the operation, the system will issue the number.",
                    product.display_name))
            if not key:
                raise UserError(_(
                    "Product %s is managed: create its serial numbers with "
                    "\"Generate Serials/Lots\" in the operation.", product.display_name))
            unit_key = key if not units else "%s#%s" % (key, len(units))
            units.append((product.id, index, unit_key))
        # Second pass: counters are locked by ascending product ID (5.3),
        # whatever the order of the request; all units or none (5.8).
        created = {}
        with self.env.cr.savepoint():
            for product_id, index, unit_key in sorted(units):
                vals = vals_list[index]
                company = self.env["res.company"].browse(vals.get("company_id")) or self.env.company
                lot = Counter._issue(managed.browse(product_id), 1, company, unit_key)
                # The other fields go through the ordinary write, with all
                # its guards; a refusal there takes the number back too.
                extra = {name: value for name, value in vals.items() if name not in ISSUED_FIELDS}
                if extra:
                    lot.write(extra)
                created[index] = lot.id
            for index, vals in enumerate(vals_list):
                if index not in created:
                    created[index] = super().create([vals]).id
        return self.browse([created[index] for index in range(len(vals_list))])

    def write(self, vals):
        if not is_trusted(self.env):
            if "om_number" in vals or "om_request_id" in vals:
                raise UserError(_(
                    "The managed number of a serial is set by Odoo only. Leave this field out of the request."))
            watched = [name for name in ("name", "product_id", "company_id") if name in vals]
            if watched:
                for lot in self.sudo():
                    changes = (
                        ("name" in vals and vals["name"] != lot.name)
                        or ("product_id" in vals and vals["product_id"] != lot.product_id.id)
                        or ("company_id" in vals and (vals["company_id"] or False) != (lot.company_id.id or False))
                    )
                    if changes and lot.product_id.managed_serial:
                        raise UserError(_(
                            "Serial number %(name)s of %(product)s cannot be edited. "
                            "Ask the administrator to use \"Correct Serial\".",
                            name=lot.name, product=lot.product_id.display_name))
                if "product_id" in vals:
                    target = self.env["product.product"].sudo().browse(vals["product_id"])
                    if target.managed_serial and any(lot.product_id != target for lot in self.sudo()):
                        raise UserError(_(
                            "Product %s is managed: an existing serial number cannot be moved to it. "
                            "Press \"Generate Serials/Lots\" in the operation to get a number for it.",
                            target.display_name))
        return super().write(vals)

    def unlink(self):
        for lot in self.sudo():
            if lot.product_id.managed_serial:
                raise UserError(_(
                    "Serial number %(name)s of %(product)s cannot be deleted: "
                    "numbers of managed products stay for good. An unused number does no harm: leave it.",
                    name=lot.name, product=lot.product_id.display_name))
        return super().unlink()

    def copy(self, default=None):
        for lot in self.sudo():
            if lot.product_id.managed_serial:
                raise UserError(_(
                    "Serial number %(name)s of %(product)s cannot be duplicated. "
                    "Press \"Generate Serials/Lots\" in the operation to get a new number.",
                    name=lot.name, product=lot.product_id.display_name))
        return super().copy(default)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _om_lots_in_use(self):
        """Lots that already appear in a saved operation line or in stock."""
        if not self:
            return self.sudo()
        used = self.env["stock.move.line"].sudo().search([("lot_id", "in", self.ids)]).lot_id
        used |= self.env["stock.quant"].sudo().search([("lot_id", "in", self.ids)]).lot_id
        return used

    @api.model
    def _om_find_existing(self, product, name, company=False):
        """Existing serial of this very product with this exact name, or nothing.

        Only a record of the company of the document, or a record shared
        between companies: a record of another company is never returned.
        """
        company = company or self.env.company
        lots = self.sudo().search([
            ("product_id", "=", product.id), ("name", "=", name),
            ("company_id", "in", [False, company.id])])
        return (lots.filtered(lambda lot: lot.company_id == company) or lots)[:1]

    # ------------------------------------------------------------------
    # Controlled corrections (administrator, reason required, logged)
    # ------------------------------------------------------------------
    def _om_correct_name(self, new_name, reason, confirm_jump=False):
        check_admin(self.env)
        self.ensure_one()
        reason = (reason or "").strip()
        if not reason:
            raise UserError(_("Write the reason for the correction."))
        lot = self.sudo()
        product = lot.product_id
        if not product.managed_serial:
            raise UserError(_("Product %s is not managed: edit the serial number as usual.", product.display_name))
        new_name = new_name or ""
        if not new_name or new_name != new_name.strip():
            raise UserError(_("Type the new serial number, without spaces at the ends."))
        if new_name == lot.name:
            raise UserError(_("The new serial number is the same as the current one. Type another number, or cancel."))
        prefix = product.managed_serial_prefix
        kind, number = parse_name(prefix, new_name)
        if kind == "bad":
            raise UserError(_(
                "%(name)s is not a valid number for %(product)s. Valid numbers look like %(sample)s. "
                "Type the number in this form.",
                name=new_name, product=product.display_name, sample=format_name(prefix, 1)))
        Retired = self.env["om.managed.serial.retired"].sudo()
        if Retired.search_count([("product_id", "=", product.id), ("name", "=", new_name)]):
            raise UserError(_(
                "Number %s was withdrawn by an earlier correction and cannot be used again. "
                "Choose another number.", new_name))
        if self.sudo().search_count(
                [("product_id", "=", product.id), ("name", "=", new_name), ("id", "!=", lot.id)]):
            raise UserError(_("Serial number %s already exists for this product. Choose another number.", new_name))
        self.env["om.managed.serial.counter"].flush_model()
        self.env.cr.execute(
            "SELECT id, last_number FROM om_managed_serial_counter WHERE product_id = %s FOR UPDATE",
            [product.id])
        counter_id, last = self.env.cr.fetchone()
        if kind == "om":
            if number > LIMIT:
                raise UserError(_("The counter cannot go above %s. Enter a smaller number.", LIMIT))
            check_jump(self.env, product, last, number, confirm_jump)
        old_name = lot.name
        if lot.om_number:
            trusted(Retired).create({
                "product_id": product.id, "name": old_name, "lot_id": lot.id, "reason": reason})
        if kind == "om":
            if number > last:
                trusted(self.env["om.managed.serial.counter"].sudo().browse(counter_id)).write(
                    {"last_number": number})
        trusted(lot).write({"name": new_name, "om_number": number or 0})
        if kind == "om":
            State = self.env["om.managed.serial.state"].sudo()
            if not State.search_count([("lot_id", "=", lot.id)]):
                trusted(State).create({"lot_id": lot.id})._refresh()
        body = _(
            "Serial number corrected by %(user)s: %(old)s → %(new)s. Reason: %(reason)s.",
            user=self.env.user.display_name, old=old_name, new=new_name, reason=reason)
        lot.message_post(body=body)
        product.message_post(body=body)
        return True

    def _om_make_shared(self, reason):
        """Turn a company-bound serial of a shared product into a shared record."""
        check_admin(self.env)
        self.ensure_one()
        reason = (reason or "").strip()
        if not reason:
            raise UserError(_("Write the reason for the change."))
        lot = self.sudo()
        product = lot.product_id
        if not product.managed_serial:
            raise UserError(_(
                "Product %s is not managed: change the company of its serial number as usual.",
                product.display_name))
        if not lot.company_id:
            raise UserError(_("Serial number %s is already shared between companies. Nothing to do.", lot.name))
        if product.company_id:
            raise UserError(_(
                "Product %s belongs to one company, so its serial numbers do too and cannot be shared.",
                product.display_name))
        open_lines = self.env["stock.move.line"].sudo().search_count(
            [("lot_id", "=", lot.id), ("state", "not in", ("done", "cancel"))])
        reserved = self.env["stock.quant"].sudo().search_count(
            [("lot_id", "=", lot.id), ("reserved_quantity", ">", 0)])
        if open_lines or reserved:
            raise UserError(_(
                "Serial number %s has open operations or reservations. Finish or cancel them first.",
                lot.name))
        if self.sudo().search_count(
                [("product_id", "=", product.id), ("name", "=", lot.name), ("id", "!=", lot.id)]):
            raise UserError(_(
                "Another record with number %s exists for this product. Correct one of them first.",
                lot.name))
        old_company = lot.company_id.display_name
        trusted(lot).write({"company_id": False})
        lot.message_post(body=_(
            "Made shared between companies by %(user)s (was %(company)s). Reason: %(reason)s.",
            user=self.env.user.display_name, company=old_company, reason=reason))
        return True

    def action_open_correct_serial(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "om.managed.serial.reason",
            "view_mode": "form",
            "target": "new",
            "name": _("Correct Serial"),
            "context": {"default_action": "correct", "default_lot_id": self.id,
                        "default_new_name": self.name},
        }

    def action_open_make_shared(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "om.managed.serial.reason",
            "view_mode": "form",
            "target": "new",
            "name": _("Share between Companies"),
            "context": {"default_action": "share", "default_lot_id": self.id},
        }
