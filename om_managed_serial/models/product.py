from odoo import _, api, fields, models
from odoo.exceptions import UserError

from .counter import check_admin
from .tools import is_trusted, trusted

SERVICE_FIELDS = ("managed_serial", "managed_serial_prefix")


class ProductProduct(models.Model):
    _inherit = "product.product"

    managed_serial = fields.Boolean(
        string="Managed Serial", readonly=True, copy=False, tracking=True,
        help="Odoo issues serial numbers '<internal reference>-NNN' for this product "
             "and accepts no other new number.")
    managed_serial_prefix = fields.Char(
        string="Serial Prefix", readonly=True, copy=False,
        help="Internal reference at the moment the product became managed. Reserved for this product for good.")
    managed_serial_last_number = fields.Integer(
        string="Last Issued Number", compute="_compute_managed_serial_last_number",
        help="Last number the counter gave out. The next serial number gets this number plus one.")

    def _compute_managed_serial_last_number(self):
        counters = self.env["om.managed.serial.counter"].sudo().search(
            [("product_id", "in", self.ids)])
        by_product = {counter.product_id.id: counter.last_number for counter in counters}
        for product in self:
            product.managed_serial_last_number = by_product.get(product.id, 0)

    # ------------------------------------------------------------------
    # Guards
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        if not is_trusted(self.env):
            for vals in vals_list:
                if any(vals.get(name) for name in SERVICE_FIELDS):
                    raise UserError(_(
                        "A product cannot be created as managed. "
                        "Create it first, then press \"Enable Managed Serial\"."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_trusted(self.env):
            if any(name in vals for name in SERVICE_FIELDS):
                raise UserError(_(
                    "Managed Serial is switched with the buttons \"Enable Managed Serial\" "
                    "and \"Remove from Management\" on the product, by the administrator."))
            if "default_code" in vals:
                for product in self.sudo().filtered("managed_serial"):
                    if (vals["default_code"] or False) != (product.default_code or False):
                        raise UserError(_(
                            "Product %s is managed: its internal reference is the prefix of its "
                            "serial numbers and cannot be changed. Ask the administrator.",
                            product.display_name))
        return super().write(vals)

    def unlink(self):
        counters = self.env["om.managed.serial.counter"].sudo().search(
            [("product_id", "in", self.ids)])
        if counters:
            raise UserError(_(
                "Product %s has a reserved serial prefix and cannot be deleted. Archive it instead.",
                counters[0].product_id.display_name))
        return super().unlink()

    # ------------------------------------------------------------------
    # Enable / remove
    # ------------------------------------------------------------------
    def action_enable_managed_serial(self):
        check_admin(self.env)
        for product in self.sorted("id"):
            product._enable_managed_serial()
        return True

    def _enable_managed_serial(self):
        self.ensure_one()
        Counter = self.env["om.managed.serial.counter"].sudo()
        product = self.sudo()
        if product.managed_serial:
            raise UserError(_("Product %s is already managed. Nothing to do.", product.display_name))
        if product.tracking != "serial":
            raise UserError(_(
                "Product %s: set tracking to \"By Unique Serial Number\" first.",
                product.display_name))
        code = product.default_code
        if not code or code != code.strip():
            raise UserError(_(
                "Product %s: fill in the internal reference, without spaces at the ends, first.",
                product.display_name))
        twin = product.with_context(active_test=False).search(
            [("default_code", "=", code), ("id", "!=", product.id)], limit=1)
        if twin:
            raise UserError(_(
                "Internal reference %(code)s is also used by another product (%(other)s). "
                "Make it unique first.", code=code, other=twin.display_name))
        counter = Counter.search([("product_id", "=", product.id)])
        if counter and counter.prefix != code:
            raise UserError(_(
                "Product %(product)s was managed with prefix %(prefix)s. "
                "Set its internal reference back to %(prefix)s first.",
                product=product.display_name, prefix=counter.prefix))
        if Counter.search_count([("prefix", "=", code), ("product_id", "!=", product.id)]):
            raise UserError(_(
                "Internal reference %s is reserved as the serial prefix of another product. "
                "Give this product another internal reference.", code))
        numbers, problems = Counter._scan_lots(product, code)
        if problems:
            raise UserError(_(
                "Product %(product)s has serial numbers that a person must fix first:\n%(names)s\n"
                "Rename them, then press \"Enable Managed Serial\" again.",
                product=product.display_name, names="\n".join(problems)))
        found = max(numbers.values(), default=0)
        if counter:
            Counter.flush_model()
            self.env.cr.execute(
                "SELECT last_number FROM om_managed_serial_counter WHERE id = %s FOR UPDATE",
                [counter.id])
            start = max(self.env.cr.fetchone()[0], found)
            trusted(counter).write({"last_number": start})
        else:
            start = found
            trusted(Counter).create({
                "product_id": product.id, "prefix": code, "last_number": start})
        Counter._adopt_lots(numbers)
        trusted(product).write({"managed_serial": True, "managed_serial_prefix": code})
        product.message_post(body=_(
            "Managed Serial enabled by %(user)s. Prefix %(prefix)s, counter starts at %(start)s.",
            user=self.env.user.display_name, prefix=code, start=start))

    def _disable_managed_serial(self, reason):
        check_admin(self.env)
        reason = (reason or "").strip()
        if not reason:
            raise UserError(_("Write the reason for removing the product from management."))
        for product in self.sudo():
            if not product.managed_serial:
                raise UserError(_("Product %s is not managed. Nothing to remove.", product.display_name))
            trusted(product).write({"managed_serial": False})
            product.message_post(body=_(
                "Removed from Managed Serial by %(user)s. Reason: %(reason)s. "
                "Prefix %(prefix)s and the counter stay reserved.",
                user=self.env.user.display_name, reason=reason,
                prefix=product.managed_serial_prefix))
        return True

    def action_open_disable_managed_serial(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "om.managed.serial.reason",
            "view_mode": "form",
            "target": "new",
            "name": _("Remove from Management"),
            "context": {"default_action": "disable", "default_product_id": self.id},
        }

    def action_open_reconcile_managed_serial(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "om.managed.serial.reason",
            "view_mode": "form",
            "target": "new",
            "name": _("Reconcile Counter"),
            "context": {"default_action": "reconcile", "default_product_id": self.id},
        }


class ProductTemplate(models.Model):
    _inherit = "product.template"

    managed_serial = fields.Boolean(
        string="Managed Serial", compute="_compute_managed_serial",
        help="Odoo issues serial numbers '<internal reference>-NNN' for this product "
             "and accepts no other new number.")

    @api.depends("product_variant_ids.managed_serial")
    def _compute_managed_serial(self):
        for template in self:
            template.managed_serial = any(
                template.with_context(active_test=False).sudo().product_variant_ids.mapped("managed_serial"))

    def write(self, vals):
        if not is_trusted(self.env) and ("tracking" in vals or "company_id" in vals):
            # Compare with the template's own values: when the write comes
            # through a variant, the variant already shows the new value.
            for template in self.with_context(active_test=False).sudo():
                managed = template.product_variant_ids.filtered("managed_serial")
                if not managed:
                    continue
                if "tracking" in vals and vals["tracking"] != template.tracking:
                    raise UserError(_(
                        "Product %s is managed: its tracking cannot be changed. "
                        "Ask the administrator.", template.display_name))
                if "company_id" in vals and (vals["company_id"] or False) != (template.company_id.id or False):
                    if self.env["stock.lot"].sudo().search_count(
                            [("product_id", "in", managed.ids), ("om_number", ">", 0)], limit=1):
                        raise UserError(_(
                            "Product %s is managed and has issued serial numbers: "
                            "its company cannot be changed. Ask the administrator.",
                            template.display_name))
        return super().write(vals)

    def action_enable_managed_serial(self):
        # Active variants only, like the button's own visibility rule: an
        # archived variant must not stop the product from becoming managed.
        return self.product_variant_ids.action_enable_managed_serial()

    def action_open_disable_managed_serial(self):
        self.ensure_one()
        return self.product_variant_id.action_open_disable_managed_serial()

    def action_open_reconcile_managed_serial(self):
        self.ensure_one()
        return self.product_variant_id.action_open_reconcile_managed_serial()
