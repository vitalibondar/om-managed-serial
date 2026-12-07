from odoo import models


class StockLot(models.Model):
    _inherit = "stock.lot"

    def _om_lots_in_use(self):
        used = super()._om_lots_in_use()
        if self:
            used |= self.env["mrp.production"].sudo().search(
                [("lot_producing_id", "in", self.ids)]).lot_producing_id
        return used


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    def _om_origin(self):
        self.ensure_one()
        return "mrp.production:%s:product:%s" % (self.id, self.product_id.id)

    def _set_lot_producing(self):
        """Button "generate" and automatic assignment both end here."""
        self.ensure_one()
        if not self.product_id.sudo().managed_serial:
            return super()._set_lot_producing()
        if self.lot_producing_id:
            # One order, one unit, one number: pressing again changes nothing.
            return None
        self.lot_producing_id = self.env["om.managed.serial.counter"]._issue_for_origin(
            self.product_id, 1, self.company_id, self._om_origin())
        return None


class MrpBatchProduce(models.TransientModel):
    _inherit = "mrp.batch.produce"

    def action_generate_production_text(self):
        self.ensure_one()
        production = self.production_id
        if not production.product_id.sudo().managed_serial:
            return super().action_generate_production_text()
        # The "first number" field is ignored: numbers come from the counter.
        lots = self.env["om.managed.serial.counter"]._issue_for_origin(
            production.product_id, int(self.lot_qty or 0), production.company_id,
            production._om_origin())
        self.production_text = "\n".join(lots.mapped("name"))
        action = self.env["ir.actions.actions"]._for_xml_id("mrp.action_mrp_batch_produce")
        action["res_id"] = self.id
        return action
