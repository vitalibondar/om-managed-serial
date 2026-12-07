from odoo.fields import Command
from odoo.tests.common import TransactionCase

from ..models.tools import trusted


class ManagedSerialCase(TransactionCase):
    """Three companies; ordinary stock users who see only their own company."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.company_a = cls.env.company
        cls.company_b = cls.env["res.company"].create({"name": "Test Company B"})
        cls.company_c = cls.env["res.company"].create({"name": "Test Company C"})
        cls.companies = cls.company_a | cls.company_b | cls.company_c
        cls.admin_group = cls.env.ref("om_managed_serial.group_managed_serial_admin")
        cls.recount_group = cls.env.ref("om_managed_serial.group_serial_recount")
        stock_user = cls.env.ref("stock.group_stock_user")
        stock_manager = cls.env.ref("stock.group_stock_manager")
        lots = cls.env.ref("stock.group_production_lot")
        base = cls.env.ref("base.group_user")

        def user(login, company, groups, companies=None):
            return cls.env["res.users"].with_context(no_reset_password=True).create({
                "name": login, "login": login, "email": "%s@example.com" % login,
                "company_id": company.id,
                "company_ids": [Command.set((companies or company).ids)],
                "groups_id": [Command.set([group.id for group in groups])],
            })

        cls.user_a = user("om_user_a", cls.company_a, [base, stock_user, lots])
        cls.user_b = user("om_user_b", cls.company_b, [base, stock_user, lots])
        cls.manager_a = user("om_manager_a", cls.company_a, [base, stock_manager, lots])
        cls.serial_admin = user(
            "om_serial_admin", cls.company_a, [base, stock_manager, lots, cls.admin_group],
            companies=cls.companies)
        cls.Counter = cls.env["om.managed.serial.counter"]
        cls.Lot = cls.env["stock.lot"]
        cls.supplier_loc = cls.env.ref("stock.stock_location_suppliers")
        cls.customer_loc = cls.env.ref("stock.stock_location_customers")

    # -- helpers --------------------------------------------------------
    @classmethod
    def warehouse(cls, company):
        return cls.env["stock.warehouse"].search([("company_id", "=", company.id)], limit=1)

    @classmethod
    def make_product(cls, code, managed=True, tracking="serial", company=False, name=None):
        product = cls.env["product.product"].create({
            "name": name or "Device %s" % code,
            "default_code": code,
            "is_storable": True,
            "tracking": tracking,
            "company_id": company and company.id or False,
        })
        if managed:
            product.with_user(cls.serial_admin).action_enable_managed_serial()
        return product

    @classmethod
    def counter(cls, product):
        return cls.Counter.sudo().search([("product_id", "=", product.id)])

    @classmethod
    def set_counter(cls, product, value):
        cls.counter(product).with_user(cls.serial_admin).action_reconcile(value, confirm_jump=True)

    @classmethod
    def bypass_lot(cls, product, name, company=False):
        """A serial created around the checks (as before the module existed)."""
        lot = trusted(cls.Lot.sudo()).create({
            "name": name, "product_id": product.id, "company_id": company and company.id or False})
        return lot.with_env(cls.env)

    def picking(self, user, company, product, qty, code="incoming", picking_type=None,
                source=None, destination=None):
        warehouse = self.warehouse(company)
        picking_type = picking_type or {
            "incoming": warehouse.in_type_id,
            "outgoing": warehouse.out_type_id,
            "internal": warehouse.int_type_id,
        }[code]
        shelf = self.env["stock.location"].search(
            [("location_id", "=", warehouse.lot_stock_id.id), ("usage", "=", "internal")], limit=1)
        if not shelf:
            shelf = self.env["stock.location"].create({
                "name": "Shelf", "usage": "internal", "location_id": warehouse.lot_stock_id.id,
                "company_id": company.id})
        source = source or {"incoming": self.supplier_loc, "outgoing": warehouse.lot_stock_id,
                            "internal": warehouse.lot_stock_id}[code]
        destination = destination or {"incoming": warehouse.lot_stock_id, "outgoing": self.customer_loc,
                                      "internal": shelf}[code]
        env = self.env(user=user, context=dict(self.env.context, allowed_company_ids=company.ids))
        picking = env["stock.picking"].create({
            "picking_type_id": picking_type.id,
            "location_id": source.id,
            "location_dest_id": destination.id,
            "move_ids": [Command.create({
                "name": product.display_name,
                "product_id": product.id,
                "product_uom_qty": qty,
                "product_uom": product.uom_id.id,
                "location_id": source.id,
                "location_dest_id": destination.id,
            })],
        })
        picking.action_confirm()
        return picking

    def dialog_context(self, picking):
        """Context the web client sends from the 'Generate Serials' dialog."""
        move = picking.move_ids
        return {
            "default_company_id": picking.company_id.id,
            "default_picking_id": picking.id,
            "default_picking_type_id": picking.picking_type_id.id,
            "default_location_id": move.location_id.id,
            "default_location_dest_id": move.location_dest_id.id,
            "default_product_id": move.product_id.id,
            "default_tracking": move.has_tracking,
            "default_quantity": move.product_qty,
        }

    def dialog_generate(self, picking, count, mode="generate", first="", text=""):
        """Press 'Generate' in the dialog; returns the line values, not saved."""
        return picking.env["stock.move"].action_generate_lot_line_vals(
            self.dialog_context(picking), mode, first, count, text)

    def dialog_save(self, picking, vals_list):
        """What the client does on save: create the lines it got."""
        move = picking.move_ids
        move.move_line_ids.unlink()
        fields_ok = picking.env["stock.move.line"]._fields
        commands = []
        for vals in vals_list:
            clean = {}
            for key, value in vals.items():
                if key not in fields_ok:
                    continue
                clean[key] = value["id"] if isinstance(value, dict) else value
            commands.append(Command.create(clean))
        move.write({"move_line_ids": commands})
        return move.move_line_ids

    def receive(self, user, company, product, qty):
        """Receipt of ``qty`` units with generated serials; returns the lots."""
        picking = self.picking(user, company, product, qty)
        lines = self.dialog_save(picking, self.dialog_generate(picking, qty))
        picking.move_ids.picked = True
        picking.button_validate()
        self.assertEqual(picking.state, "done")
        return lines.lot_id.sudo()

    def move_with_lot(self, user, company, product, lot, code, source=None, destination=None):
        """A one-unit operation that uses an existing serial; not validated."""
        picking = self.picking(user, company, product, 1, code=code, source=source, destination=destination)
        move = picking.move_ids
        move.move_line_ids.unlink()
        move.write({"move_line_ids": [Command.create({
            "product_id": product.id, "product_uom_id": product.uom_id.id,
            "picking_id": picking.id, "lot_id": lot.id, "quantity": 1,
            "location_id": move.location_id.id, "location_dest_id": move.location_dest_id.id,
        })]})
        move.picked = True
        return picking

    def stock_of(self, lot):
        self.env["stock.quant"].flush_model()
        self.env.cr.execute(
            "SELECT COALESCE(SUM(q.quantity), 0) FROM stock_quant q "
            "JOIN stock_location l ON l.id = q.location_id "
            "WHERE q.lot_id = %s AND l.usage IN ('internal', 'transit')", [lot.id])
        return self.env.cr.fetchone()[0]
