import uuid

from odoo import _, api, models
from odoo.exceptions import UserError, ValidationError


class StockMove(models.Model):
    _inherit = "stock.move"

    def _om_origin(self):
        self.ensure_one()
        if self.picking_id:
            return "stock.picking:%s:product:%s" % (self.picking_id.id, self.product_id.id)
        # The product is part of the key: after the product of a document
        # changes, its numbers are a new request, not a clash with the old one.
        return "stock.move:%s:product:%s" % (self.id, self.product_id.id)

    def _generate_serial_numbers(self, next_serial, next_serial_count=False, location_id=False):
        self.ensure_one()
        if not self.product_id.sudo().managed_serial:
            return super()._generate_serial_numbers(
                next_serial, next_serial_count=next_serial_count, location_id=location_id)
        # ``next_serial`` (the "first number" typed by the user) is ignored.
        count = int(next_serial_count or self.next_serial_count or 0)
        if not count:
            raise ValidationError(_("The number of Serial Numbers to generate must be greater than zero."))
        lots = self.env["om.managed.serial.counter"]._issue_for_origin(
            self.product_id, count, self.company_id, self._om_origin())
        field_data = [{"lot_name": lot.name, "lot_id": lot.id, "quantity": 1} for lot in lots]
        self.move_line_ids = self._generate_serial_move_line_commands(field_data)
        return True

    def _create_lot_ids_from_move_line_vals(self, vals_list, product_id, company_id=False):
        product = self.env["product.product"].browse(product_id)
        if product.sudo().managed_serial:
            Line = self.env["stock.move.line"]
            company = self.env["res.company"].browse(company_id)
            for vals in vals_list:
                if vals.get("lot_name") and not vals.get("lot_id"):
                    vals["lot_id"] = Line._om_lot_for_name(product, vals["lot_name"], company).id
            return None
        return super()._create_lot_ids_from_move_line_vals(vals_list, product_id, company_id=company_id)

    @api.model
    def action_generate_lot_line_vals(self, context, mode, first_lot, count, lot_text):
        product = self.env["product.product"].browse(context.get("default_product_id"))
        if not product or not product.sudo().managed_serial:
            return super().action_generate_lot_line_vals(context, mode, first_lot, count, lot_text)
        assert mode in ("generate", "import")
        defaults = {
            key[len("default_"):]: value
            for key, value in context.items() if key.startswith("default_")
        }
        company = self.env["res.company"].browse(defaults.get("company_id")) or self.env.company
        Line = self.env["stock.move.line"]
        if mode == "generate":
            # ``first_lot`` is ignored: the number comes from the counter.
            if defaults.get("picking_id"):
                origin = "stock.picking:%s:product:%s" % (defaults["picking_id"], product.id)
            else:
                origin = "adhoc:%s" % uuid.uuid4().hex
            lots = self.env["om.managed.serial.counter"]._issue_for_origin(
                product, int(count or 0), company, origin)
            lines = [{"lot_name": lot.name, "lot_id": lot.id, "quantity": 1} for lot in lots]
        else:
            lines = self.split_lots(lot_text)
            unknown = []
            for line in lines:
                lot = self.env["stock.lot"]._om_find_existing(product, line["lot_name"], company)
                if lot:
                    line["lot_id"] = lot.id
                    line["quantity"] = 1
                else:
                    unknown.append(line["lot_name"])
            if unknown:
                raise UserError(_(
                    "Product %(product)s is managed and these numbers do not exist for it:\n%(names)s\n"
                    "Use \"Generate Serials/Lots\", the system will issue the numbers.",
                    product=product.sudo().display_name, names="\n".join(unknown)))
        location_dest = self.env["stock.location"].browse(defaults.get("location_dest_id"))
        vals_list = []
        for line in lines:
            destination = location_dest._get_putaway_strategy(product, line["quantity"])
            vals_list.append({
                **defaults, **line,
                "location_dest_id": destination.id,
                "product_uom_id": product.uom_id.id,
            })
        for values in vals_list:
            for key, value in values.items():
                if key in Line and isinstance(Line[key], models.Model):
                    values[key] = {"id": value, "display_name": Line[key].browse(value).display_name}
        return vals_list
