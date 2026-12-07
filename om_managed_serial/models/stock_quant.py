from odoo import api, models


class StockQuant(models.Model):
    _inherit = "stock.quant"

    @api.model
    def _update_available_quantity(self, product_id, location_id, quantity=False,
                                   reserved_quantity=False, lot_id=None, package_id=None,
                                   owner_id=None, in_date=None):
        """Every change of the stock of a managed number passes here."""
        watched = bool(quantity and lot_id and lot_id.sudo().om_number)
        if watched:
            State = self.env["om.managed.serial.state"].sudo()
            state_id = State._lock(lot_id)
            State._check_present(lot_id, quantity, location_id, package_id, owner_id)
        result = super()._update_available_quantity(
            product_id, location_id, quantity=quantity, reserved_quantity=reserved_quantity,
            lot_id=lot_id, package_id=package_id, owner_id=owner_id, in_date=in_date)
        if watched:
            State._check_and_store(state_id, lot_id, quantity)
        return result
