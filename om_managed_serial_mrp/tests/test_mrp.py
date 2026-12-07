from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.tests import tagged

from odoo.addons.om_managed_serial.tests.common import ManagedSerialCase


@tagged("post_install", "-at_install")
class TestManufacturing(ManagedSerialCase):
    """Check 11.14, manufacturing: the serial of a finished managed product
    is issued by the counter, by the button and automatically."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        mrp_user = cls.env.ref("mrp.group_mrp_user")
        cls.user_a.groups_id = [Command.link(mrp_user.id)]
        cls.product = cls.make_product("700800")
        cls.plain = cls.make_product("PLAIN-M", managed=False)
        cls.part = cls.env["product.product"].create(
            {"name": "Part", "default_code": "PART", "is_storable": True})
        cls.env["stock.quant"]._update_available_quantity(
            cls.part, cls.warehouse(cls.company_a).lot_stock_id, 100)
        for product in (cls.product, cls.plain):
            cls.env["mrp.bom"].create({
                "product_tmpl_id": product.product_tmpl_id.id,
                "product_qty": 1,
                "bom_line_ids": [Command.create({"product_id": cls.part.id, "product_qty": 1})],
            })

    def order(self, product, qty=1):
        env = self.env(user=self.user_a, context=dict(self.env.context, allowed_company_ids=self.company_a.ids))
        production = env["mrp.production"].create({"product_id": product.id, "product_qty": qty})
        production.action_confirm()
        return production

    def test_button_generates_from_counter(self):
        production = self.order(self.product)
        production.action_generate_serial()
        lot = production.lot_producing_id
        self.assertEqual((lot.name, lot.om_number), ("700800-001", 1))
        production.action_generate_serial()
        self.assertEqual(production.lot_producing_id, lot, "pressing again burns nothing")
        self.assertEqual(self.counter(self.product).last_number, 1)
        production.qty_producing = 1
        production.button_mark_done()
        self.assertEqual(production.state, "done")
        self.assertEqual(self.stock_of(lot.sudo()), 1)
        self.assertEqual(self.order(self.product)._om_origin()[:15], "mrp.production:")

    def test_automatic_assignment(self):
        """Marking as done without pressing the button: number from the counter or no production."""
        production = self.order(self.product)
        production._set_quantities()
        self.assertEqual(production.lot_producing_id.name, "700800-001")
        production.button_mark_done()
        self.assertEqual(production.state, "done")
        names = self.Lot.sudo().search([("product_id", "=", self.product.id)]).mapped("name")
        self.assertEqual(names, ["700800-001"])

    def test_typed_serial_refused(self):
        production = self.order(self.product)
        with self.assertRaises(UserError):
            production.lot_producing_id = self.Lot.with_user(self.user_a).create(
                {"name": "700800-050", "product_id": self.product.id})
        self.assertFalse(self.Lot.sudo().search([("product_id", "=", self.product.id)]))

    def test_without_serial_not_produced(self):
        """A finished unit without a serial is not produced: the quantity
        was set by hand, nobody pressed the button, and the order is refused."""
        production = self.order(self.product)
        production.qty_producing = 1
        production.move_raw_ids.picked = True
        self.assertFalse(production.lot_producing_id)
        with self.assertRaises(UserError) as error:
            production.with_context(skip_consumption=True).button_mark_done()
        self.assertIn("every unit needs a serial number", str(error.exception))
        self.assertNotEqual(production.state, "done")
        self.assertFalse(self.Lot.sudo().search([("product_id", "=", self.product.id)]))
        self.assertEqual(self.counter(self.product).last_number, 0)

    def test_order_generates_after_product_change(self):
        """The product is part of the request key of the order: after the
        product of a draft order changes, the button still works."""
        other = self.make_product("700801")
        self.env["mrp.bom"].create({
            "product_tmpl_id": other.product_tmpl_id.id, "product_qty": 1,
            "bom_line_ids": [Command.create({"product_id": self.part.id, "product_qty": 1})]})
        env = self.env(user=self.user_a, context=dict(self.env.context, allowed_company_ids=self.company_a.ids))
        production = env["mrp.production"].create({"product_id": self.product.id, "product_qty": 1})
        production._set_lot_producing()
        self.assertEqual(production.lot_producing_id.name, "700800-001")
        production.write({"lot_producing_id": False, "product_id": other.id,
                          "bom_id": self.env["mrp.bom"]._bom_find(other)[other].id})
        production._set_lot_producing()
        self.assertEqual(production.lot_producing_id.name, "700801-001")
        self.assertIn(":product:%s" % other.id, production._om_origin())

    def test_batch_wizard(self):
        production = self.order(self.product, qty=3)
        Wizard = self.env["mrp.batch.produce"].with_user(self.user_a).with_context(
            allowed_company_ids=self.company_a.ids)
        wizard = Wizard.create({"production_id": production.id, "lot_name": "HELLO-7", "lot_qty": 3})
        wizard.action_generate_production_text()
        self.assertEqual(wizard.production_text.split("\n"), ["700800-001", "700800-002", "700800-003"])
        wizard.action_generate_production_text()
        self.assertEqual(self.counter(self.product).last_number, 3, "second press reuses the numbers")
        wizard.action_prepare()
        orders = production.procurement_group_id.mrp_production_ids
        self.assertEqual(sorted(orders.lot_producing_id.mapped("name")),
                         ["700800-001", "700800-002", "700800-003"])
        # A typed list with an unknown number creates nothing.
        other = self.order(self.product, qty=2)
        typed = Wizard.create({"production_id": other.id, "production_text": "700800-090\n700800-091"})
        with self.assertRaises(UserError):
            typed.action_prepare()
        self.assertEqual(self.Lot.sudo().search_count([("product_id", "=", self.product.id)]), 3)

    def test_plain_product_unchanged(self):
        """11.16: manufacturing of a product without the flag works as before."""
        production = self.order(self.plain)
        production.action_generate_serial()
        first = production.lot_producing_id
        self.assertTrue(first.name)
        self.assertFalse(first.om_number)
        production.action_generate_serial()
        self.assertNotEqual(production.lot_producing_id, first, "plain Odoo makes a new serial each time")
        production.qty_producing = 1
        production.button_mark_done()
        self.assertEqual(production.state, "done")
        wizard = self.env["mrp.batch.produce"].with_user(self.user_a).create(
            {"production_id": self.order(self.plain, qty=2).id, "lot_name": "PM-01", "lot_qty": 2})
        wizard.action_generate_production_text()
        self.assertEqual(wizard.production_text.split("\n"), ["PM-01", "PM-02"])

    # -- 9.4: what was used up or taken apart comes back the same way ------
    def consume_component(self):
        """An order that uses up one managed component; returns (order, serial)."""
        component = self.make_product("700810")
        assembly = self.env["product.product"].create(
            {"name": "Assembly", "default_code": "ASSY", "is_storable": True})
        self.env["mrp.bom"].create({
            "product_tmpl_id": assembly.product_tmpl_id.id, "product_qty": 1,
            "bom_line_ids": [Command.create({"product_id": component.id, "product_qty": 1})]})
        lot = self.receive(self.user_a, self.company_a, component, 1)
        production = self.order(assembly)
        production.action_assign()
        self.assertEqual(production.move_raw_ids.move_line_ids.lot_id, lot)
        production.qty_producing = 1
        production.move_raw_ids.picked = True
        production.button_mark_done()
        self.assertEqual(production.state, "done")
        self.assertEqual(self.stock_of(lot), 0)
        return production, lot

    def test_consumed_component_is_not_received_again(self):
        production, lot = self.consume_component()
        used = production.move_raw_ids.move_line_ids
        self.assertEqual(used.location_dest_id.usage, "production")
        for company, user, source in ((self.company_a, self.user_a, self.supplier_loc),
                                      (self.company_a, self.user_a, self.customer_loc),
                                      (self.company_b, self.user_b, self.supplier_loc)):
            receipt = self.move_with_lot(user, company, lot.product_id, lot, "incoming", source=source)
            with self.assertRaises(UserError) as error:
                receipt.button_validate()
            self.assertIn(lot.name, str(error.exception))
            self.assertEqual(self.stock_of(lot), 0)
        self.assertFalse(used.om_settled_by_id)

    def test_unbuild_returns_the_component(self):
        """Taking the assembly apart is the mirror of using the component up."""
        production, lot = self.consume_component()
        used = production.move_raw_ids.move_line_ids
        stock = self.warehouse(self.company_a).lot_stock_id
        unbuild = self.env["mrp.unbuild"].with_user(self.user_a).with_context(
            allowed_company_ids=self.company_a.ids).create({
                "product_id": production.product_id.id, "mo_id": production.id, "product_qty": 1,
                "location_id": stock.id, "location_dest_id": stock.id})
        unbuild.action_unbuild()
        self.assertEqual(unbuild.state, "done")
        self.assertEqual(self.stock_of(lot), 1)
        self.assertTrue(used.om_settled_by_id)
        self.assertEqual(used.om_settled_by_id.location_id, used.location_dest_id)
        self.assertEqual(self.Lot.sudo().search_count([("product_id", "=", lot.product_id.id)]), 1)

    def test_unbuilt_finished_unit_is_not_received_again(self):
        """A finished managed unit taken apart went to the production
        location: a receipt from a vendor does not bring it back."""
        production = self.order(self.product)
        production.action_generate_serial()
        lot = production.lot_producing_id.sudo()
        production.qty_producing = 1
        production.button_mark_done()
        self.assertEqual(self.stock_of(lot), 1)
        stock = self.warehouse(self.company_a).lot_stock_id
        unbuild = self.env["mrp.unbuild"].with_user(self.user_a).with_context(
            allowed_company_ids=self.company_a.ids).create({
                "product_id": self.product.id, "mo_id": production.id, "lot_id": lot.id,
                "product_qty": 1, "location_id": stock.id, "location_dest_id": stock.id})
        unbuild.action_unbuild()
        self.assertEqual(unbuild.state, "done")
        self.assertEqual(self.stock_of(lot), 0)
        receipt = self.move_with_lot(self.user_a, self.company_a, self.product, lot, "incoming")
        with self.assertRaises(UserError) as error:
            receipt.button_validate()
        self.assertIn("left stock in another way", str(error.exception))
        self.assertEqual(self.stock_of(lot), 0)
