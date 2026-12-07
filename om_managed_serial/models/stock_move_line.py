from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import float_compare

from .tools import PARTNER_USAGES, STOCK_USAGES

RECOUNT_GROUP = "om_managed_serial.group_serial_recount"

# Values that decide which serial a line carries, and values that decide
# what a done line did to the stock.
SERIAL_KEYS = ("lot_id", "lot_name", "quant_id")
STOCK_KEYS = ("quantity", "product_uom_id", "location_id", "location_dest_id")


class StockMoveLine(models.Model):
    _inherit = "stock.move.line"

    om_settled_by_id = fields.Many2one(
        "stock.move.line", string="Returned by", readonly=True, copy=False,
        index="btree_not_null", ondelete="set null",
        help="Incoming line that brought this managed serial back into stock.")

    # ------------------------------------------------------------------
    # Typed or scanned names: only existing serials of the same product
    # ------------------------------------------------------------------
    @api.model
    def _om_unknown_name_error(self, product, name):
        return UserError(_(
            "Product %(product)s is managed and number %(name)s does not exist for it. "
            "Press \"Generate Serials/Lots\", the system will issue the number.",
            product=product.sudo().display_name, name=name))

    @api.model
    def _om_lot_for_name(self, product, name, company):
        lot = self.env["stock.lot"]._om_find_existing(product, name, company)
        if not lot:
            raise self._om_unknown_name_error(product, name)
        return lot

    @api.model
    def _om_company_of_vals(self, vals):
        """Company of a line that is being created. Plain Odoo fills
        ``company_id`` from the move or the picking only later, in its own
        ``create``; the lookup of a typed name needs it now."""
        if vals.get("move_id"):
            return self.env["stock.move"].browse(vals["move_id"]).company_id
        if vals.get("picking_id"):
            return self.env["stock.picking"].browse(vals["picking_id"]).company_id
        return self.env["res.company"].browse(vals.get("company_id"))

    @api.model
    def _om_vals_are_done(self, vals):
        """Will the line be born done (on a done move or picking)?"""
        if vals.get("move_id"):
            return self.env["stock.move"].browse(vals["move_id"]).state == "done"
        if vals.get("picking_id"):
            return self.env["stock.picking"].browse(vals["picking_id"]).state == "done"
        return False

    @api.model_create_multi
    def create(self, vals_list):
        Product = self.env["product.product"]
        for vals in vals_list:
            if not (vals.get("lot_name") or vals.get("lot_id")):
                continue
            product = Product.browse(vals.get("product_id"))
            if not product and vals.get("move_id"):
                product = self.env["stock.move"].browse(vals["move_id"]).product_id
            if not product or not product.sudo().managed_serial:
                continue
            if not vals.get("lot_id"):
                company = self._om_company_of_vals(vals)
                vals["lot_id"] = self._om_lot_for_name(product, vals["lot_name"], company).id
            if vals.get("quantity") and self._om_vals_are_done(vals):
                uom = self.env["uom.uom"].browse(vals.get("product_uom_id")) or product.uom_id
                self._om_check_one_unit(
                    product.sudo(), self.env["stock.lot"].browse(vals["lot_id"]),
                    uom._compute_quantity(vals["quantity"], product.uom_id, rounding_method="HALF-UP"))
        lines = super().create(vals_list)
        # A line created on a done move or picking never passes through
        # ``_action_done``: plain Odoo moves its stock right here. It gets
        # the same checks as at validation.
        lines.filtered(lambda line: line.state == "done")._om_check_before_done()
        return lines

    def write(self, vals):
        if not any(name in vals for name in SERIAL_KEYS + STOCK_KEYS):
            return super().write(vals)
        Product = self.env["product.product"]
        new_product = Product.browse(vals["product_id"]) if vals.get("product_id") else None
        # "Pick From" (``quant_id``): plain Odoo copies the serial of the
        # chosen quant into the line, so it is a change of the serial too.
        lot_given = "lot_id" in vals
        new_lot_id = vals.get("lot_id") or False
        if vals.get("quant_id"):
            lot_given = True
            new_lot_id = self.env["stock.quant"].sudo().browse(vals["quant_id"]).lot_id.id or False
        rest = self
        done = self.browse()
        for line in self:
            product = new_product or line.product_id
            if not product.sudo().managed_serial:
                continue
            if line.state == "done":
                lot_changes = lot_given and new_lot_id != (line.lot_id.id or False)
                name_changes = "lot_name" in vals and (vals["lot_name"] or False) != (line.lot_name or False)
                if lot_changes or name_changes:
                    raise UserError(_(
                        "Product %s is managed: the serial number of a done operation cannot be replaced. "
                        "Ask the administrator to use \"Correct Serial\".",
                        product.sudo().display_name))
                if line.lot_id and ("quantity" in vals or "product_uom_id" in vals):
                    uom = self.env["uom.uom"].browse(vals["product_uom_id"]) \
                        if vals.get("product_uom_id") else line.product_uom_id
                    quantity = uom._compute_quantity(
                        vals.get("quantity", line.quantity), product.uom_id, rounding_method="HALF-UP")
                    self._om_check_one_unit(product.sudo(), line.lot_id, quantity)
                done |= line
            if vals.get("lot_name") and not vals.get("lot_id"):
                lot = self._om_lot_for_name(product, vals["lot_name"], line.company_id)
                super(StockMoveLine, line).write(dict(vals, lot_id=lot.id))
                rest -= line
        if rest:
            super(StockMoveLine, rest).write(vals)
        if done:
            # An edited done line has already changed the stock again: it
            # must still be a line that could have been validated.
            done._om_release_settled_if_empty()
            done._om_check_before_done()
        return True

    # ------------------------------------------------------------------
    # Validation of a move
    # ------------------------------------------------------------------
    def _action_done(self):
        self._om_check_before_done()
        return super()._action_done()

    @api.model
    def _om_check_one_unit(self, product, lot, quantity):
        """A line with a serial: quantity, in the unit of the product, is one."""
        rounding = product.uom_id.rounding
        if (float_compare(quantity, 0, precision_rounding=rounding) > 0
                and float_compare(quantity, 1.0, precision_rounding=rounding) != 0):
            raise UserError(_(
                "Product %(product)s is managed: one serial number is exactly one unit. "
                "Number %(name)s has quantity %(qty)s. Split it into lines of 1.",
                product=product.display_name, name=lot.sudo().name, qty=quantity))

    def _om_is_recount(self):
        """Removal from an internal location to the inventory adjustment
        location of the product. Scrap and other loss locations have the
        same usage in Odoo and are not a recount."""
        self.ensure_one()
        adjustment = self.product_id.with_company(self.company_id).sudo().property_stock_inventory
        return bool(
            self.location_id.usage == "internal"
            and adjustment
            and self.location_dest_id == adjustment
            and not self.location_dest_id.scrap_location)

    def _om_check_before_done(self):
        may_recount = None
        for line in self:
            product = line.product_id.sudo()
            if not product.managed_serial:
                continue
            if float_compare(line.quantity, 0, precision_rounding=line.product_uom_id.rounding) <= 0:
                continue
            if not line.lot_id and line.lot_name:
                line.lot_id = self._om_lot_for_name(line.product_id, line.lot_name, line.company_id)
            if not line.lot_id:
                if may_recount is None:
                    may_recount = self.env.user.has_group(RECOUNT_GROUP)
                if may_recount and line._om_is_recount():
                    continue
                raise UserError(_(
                    "Product %s is managed: every unit needs a serial number. "
                    "Press \"Generate Serials/Lots\" or pick an existing number.",
                    product.display_name))
            self._om_check_one_unit(product, line.lot_id, line.quantity_product_uom)
            if line.lot_id.sudo().om_number:
                line._om_settle_return()

    def _om_release_settled_if_empty(self):
        """A done receipt corrected to zero brought nothing back: the move
        out it had consumed is free again."""
        empty = self.filtered(lambda line: float_compare(
            line.quantity, 0, precision_rounding=line.product_uom_id.rounding) <= 0)
        if empty:
            self.env["stock.move.line"].sudo().search(
                [("om_settled_by_id", "in", empty.ids)]).om_settled_by_id = False

    def _om_settle_return(self):
        """A known managed number may re-enter stock only as the continuation
        of a real move out: the receipt consumes one confirmed outgoing line,
        and an outgoing line can be consumed only once.

        The move out must be of the same kind as the receipt. Vendors and
        customers are one kind: a sale, a return, a repair at the vendor,
        a sale by one company and a purchase by another. Anything else
        (scrap, count, manufacturing) comes back only from the very
        location it went to."""
        self.ensure_one()
        if (self.location_dest_id.usage not in STOCK_USAGES
                or self.location_id.usage in STOCK_USAGES):
            return
        Line = self.env["stock.move.line"].sudo()
        base = [("lot_id", "=", self.lot_id.id), ("state", "=", "done"),
                ("quantity", ">", 0), ("id", "!=", self.id)]
        if Line.search_count(base + [("om_settled_by_id", "=", self.id)], limit=1):
            # Checked again after an edit of the done line: already settled.
            return
        was_in_stock = Line.search_count(
            base + [("location_dest_id.usage", "in", STOCK_USAGES)], limit=1)
        if not was_in_stock:
            return
        left_stock = base + [
            ("location_id.usage", "in", STOCK_USAGES),
            ("location_dest_id.usage", "not in", STOCK_USAGES),
            ("om_settled_by_id", "=", False),
        ]
        if self.location_id.usage in PARTNER_USAGES:
            same_kind = [("location_dest_id.usage", "in", PARTNER_USAGES)]
        else:
            same_kind = [("location_dest_id", "=", self.location_id.id)]
        outgoing = Line.search(left_stock + same_kind, order="date desc, id desc", limit=1)
        if not outgoing:
            lot = self.lot_id.sudo()
            # The hint is given only about a move of the same company (9.6).
            if Line.search_count(left_stock + [("company_id", "=", self.company_id.id)], limit=1):
                raise UserError(_(
                    "Serial number %(name)s of %(product)s left stock in another way "
                    "(scrap, count, manufacturing) and cannot be received like this. "
                    "Bring it back the same way, or contact the administrator.",
                    name=lot.name, product=lot.product_id.display_name))
            raise UserError(_(
                "Serial number %(name)s of %(product)s is already in use: "
                "this receipt does not continue a confirmed move out. Contact the administrator.",
                name=lot.name, product=lot.product_id.display_name))
        outgoing.om_settled_by_id = self.id
