{
    "name": "Managed Serial Numbers",
    "version": "18.0.1.0.0",
    "summary": "Odoo issues serial numbers '<internal reference>-NNN' itself "
               "and accepts no other number for managed products",
    "category": "Inventory/Inventory",
    "license": "LGPL-3",
    "author": "OM",
    "depends": ["stock"],
    "data": [
        "security/groups.xml",
        "security/ir.model.access.csv",
        "wizard/wizard_views.xml",
        "views/product_views.xml",
        "views/stock_lot_views.xml",
        "views/counter_views.xml",
        "views/help_views.xml",
    ],
    "installable": True,
    "application": False,
}
