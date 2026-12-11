from odoo import _, api, fields, models
from odoo.exceptions import UserError


class ManagedSerialReason(models.TransientModel):
    """Small dialog for the administrator actions that need a reason."""

    _name = "om.managed.serial.reason"
    _description = "Managed Serial: Administrator Action"

    action = fields.Selection([
        ("disable", "Remove from Management"),
        ("reconcile", "Reconcile Counter"),
        ("correct", "Correct Serial"),
        ("share", "Share between Companies"),
    ], required=True, readonly=True, help="Administrator action that this dialog carries out.")
    product_id = fields.Many2one("product.product", readonly=True, help="Product the action applies to.")
    lot_id = fields.Many2one("stock.lot", readonly=True, help="Serial number the action applies to.")
    reason = fields.Char(help="Why you do this. It is written to the history.")
    new_name = fields.Char(
        string="New Serial Number",
        help="Name the serial number gets. A managed number looks like '<internal reference>-NNN'; "
             "a name that was taken away by a correction cannot be used.")
    new_value = fields.Integer(
        string="Raise Counter To",
        help="Leave 0 to only re-read the existing numbers. "
             "Use a higher value when labels are already printed but not yet in Odoo.")

    confirm_jump = fields.Boolean(
        string="Confirm the jump",
        help="Needed when the counter rises by more than 1000 numbers. "
             "The counter never goes back.")

    @api.model
    def default_get(self, fields_list):
        # The box is ticked by a person in the dialog, never by a default
        # sent in the context of a request.
        values = super().default_get(fields_list)
        if "confirm_jump" in values:
            values["confirm_jump"] = False
        return values

    def action_apply(self):
        self.ensure_one()
        if self.action == "disable":
            self.product_id._disable_managed_serial(self.reason)
        elif self.action == "reconcile":
            counter = self.env["om.managed.serial.counter"].search(
                [("product_id", "=", self.product_id.id)])
            if not counter:
                raise UserError(_(
                    "Product %s has no serial counter. Press \"Remove from Management\", then "
                    "\"Enable Managed Serial\": the counter is rebuilt from the existing numbers.",
                    self.product_id.display_name))
            counter.action_reconcile(self.new_value, confirm_jump=self.confirm_jump)
        elif self.action == "correct":
            self.lot_id._om_correct_name(self.new_name, self.reason, confirm_jump=self.confirm_jump)
        elif self.action == "share":
            self.lot_id._om_make_shared(self.reason)
        return {"type": "ir.actions.act_window_close"}
