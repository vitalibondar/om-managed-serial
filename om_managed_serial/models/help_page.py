from odoo import models


class ManagedSerialHelp(models.TransientModel):
    """Opens the "How It Works" page. The page is the form view itself;
    its text is translated like any other view."""

    _name = "om.managed.serial.help"
    _description = "Managed Serials: How It Works"
