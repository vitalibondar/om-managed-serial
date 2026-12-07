from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.tests import tagged

from .common import ManagedSerialCase


@tagged("post_install", "-at_install")
class TestOperations(ManagedSerialCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.make_product("700645")
        cls.plain = cls.make_product("PLAIN", managed=False)
        cls.stock_a = cls.warehouse(cls.company_a).lot_stock_id

    def names(self, product=None):
        return sorted(self.Lot.sudo().search(
            [("product_id", "=", (product or self.product).id)]).mapped("name"))

    # -- 11.1 --------------------------------------------------------------
    def test_receipt_of_five(self):
        """11.1: receipt of 5 units: five numbers in a row, one unit each."""
        lots = self.receive(self.user_a, self.company_a, self.product, 5)
        self.assertEqual(sorted(lots.mapped("name")), ["700645-00%d" % n for n in range(1, 6)])
        for lot in lots:
            self.assertEqual(lot.product_qty, 1)
            self.assertEqual(self.stock_of(lot), 1)
        self.assertEqual(self.counter(self.product).last_number, 5)

    def test_generate_ignores_first_number(self):
        """Path "generate": the 'first number' typed by the user is ignored."""
        picking = self.picking(self.user_a, self.company_a, self.product, 2)
        vals = self.dialog_generate(picking, 2, first="HELLO-500")
        self.assertEqual([line["lot_name"] for line in vals], ["700645-001", "700645-002"])
        self.assertTrue(all(line["lot_id"]["id"] for line in vals))
        # Server-side variant of the same action.
        other = self.picking(self.user_a, self.company_a, self.product, 2)
        other.move_ids._generate_serial_numbers("HELLO-900", 2)
        self.assertEqual(sorted(other.move_line_ids.lot_id.mapped("name")), ["700645-003", "700645-004"])

    def test_generate_twice_gives_same_numbers(self):
        """11.3 in the interface: pressing again before saving burns nothing."""
        picking = self.picking(self.user_a, self.company_a, self.product, 3)
        first = [line["lot_name"] for line in self.dialog_generate(picking, 3)]
        again = [line["lot_name"] for line in self.dialog_generate(picking, 3)]
        self.assertEqual(first, again)
        self.assertEqual(self.counter(self.product).last_number, 3)
        # Once saved, the next press continues the row.
        self.dialog_save(picking, self.dialog_generate(picking, 3))
        more = [line["lot_name"] for line in self.dialog_generate(picking, 2)]
        self.assertEqual(more, ["700645-004", "700645-005"])

    # -- 11.5 --------------------------------------------------------------
    def test_typed_number(self):
        """11.5: a typed new number is never created; an existing one is found."""
        old = self.bypass_lot(self.product, "OLD 00018")
        picking = self.picking(self.user_a, self.company_a, self.product, 2)
        move = picking.move_ids
        move.move_line_ids.unlink()
        base = {"product_id": self.product.id, "product_uom_id": self.product.uom_id.id,
                "picking_id": picking.id, "quantity": 1,
                "location_id": move.location_id.id, "location_dest_id": move.location_dest_id.id}
        for typed in ("700645-001", "700645-123", "anything"):
            with self.assertRaises(UserError) as error:
                move.write({"move_line_ids": [Command.create(dict(base, lot_name=typed))]})
            self.assertIn("Generate Serials", str(error.exception))
        move.write({"move_line_ids": [Command.create(dict(base, lot_name="OLD 00018"))]})
        line = move.move_line_ids
        self.assertEqual(line.lot_id, old)
        with self.assertRaises(UserError):
            line.write({"lot_name": "700645-555"})
        issued = self.Counter.with_user(self.user_a).issue_serials(self.product.id, 1, "label")[0]
        line.write({"lot_name": issued["name"]})
        self.assertEqual(line.lot_id.id, issued["id"])
        move.picked = True
        picking.button_validate()
        self.assertEqual(self.names(), ["700645-001", "OLD 00018"])

    def test_typed_number_never_created_at_validation(self):
        """A name that slipped onto a line is still not created at validation."""
        picking = self.picking(self.user_a, self.company_a, self.product, 1)
        line = picking.move_line_ids or self.env["stock.move.line"].create({
            "move_id": picking.move_ids.id, "picking_id": picking.id,
            "product_id": self.product.id, "product_uom_id": self.product.uom_id.id,
            "location_id": picking.location_id.id, "location_dest_id": picking.location_dest_id.id})
        self.env.cr.execute(
            "UPDATE stock_move_line SET lot_name = '700645-001', quantity = 1 WHERE id = %s", [line[0].id])
        line.invalidate_recordset()
        picking.move_ids.picked = True
        with self.assertRaises(UserError):
            picking.button_validate()
        self.assertEqual(self.names(), [])

    def test_import_list_in_dialog(self):
        """Path "import a list": only existing numbers of this product."""
        self.bypass_lot(self.product, "OLD 00018")
        self.bypass_lot(self.plain, "FOREIGN-1")
        picking = self.picking(self.user_a, self.company_a, self.product, 2)
        for text in ("OLD 00018\n700645-050", "FOREIGN-1"):
            with self.assertRaises(UserError):
                self.dialog_generate(picking, 0, mode="import", text=text)
        vals = self.dialog_generate(picking, 0, mode="import", text="OLD 00018")
        self.assertEqual(vals[0]["lot_id"]["display_name"], "OLD 00018")
        self.assertEqual(self.names(), ["OLD 00018"])

    # -- 11.6 --------------------------------------------------------------
    def test_import_serial_file(self):
        """11.6: a file of serial numbers: refused for managed, fine for plain."""
        Lot = self.Lot.with_user(self.manager_a)
        result = Lot.load(["name", "product_id/.id"], [["700645-001", str(self.product.id)]])
        self.assertTrue(any(message["type"] == "error" for message in result["messages"]))
        self.assertEqual(self.names(), [])
        result = Lot.load(["name", "product_id/.id"], [["PL-001", str(self.plain.id)]])
        self.assertFalse(result["messages"])
        self.assertEqual(self.names(self.plain), ["PL-001"])

    def test_import_inventory_adjustment(self):
        """11.6: stock import: existing number passes, unknown or foreign is refused."""
        known = self.Lot.sudo().browse(
            self.Counter.with_user(self.user_a).issue_serials(self.product.id, 1, "k")[0]["id"])
        self.bypass_lot(self.plain, "FOREIGN-1")
        Quant = self.env["stock.quant"].with_user(self.manager_a).with_context(
            import_file=True, inventory_mode=True)
        fields_list = ["product_id/.id", "location_id/.id", "lot_id", "inventory_quantity"]

        def load(product, lot_name):
            return Quant.load(fields_list, [[str(product.id), str(self.stock_a.id), lot_name, "1"]])

        result = load(self.product, known.name)
        self.assertFalse(result["messages"], result["messages"])
        quant = self.env["stock.quant"].sudo().browse(result["ids"])
        self.assertEqual((quant.lot_id, quant.inventory_quantity), (known, 1))
        # A name nobody has: plain Odoo itself finds no record and refuses.
        result = load(self.product, "700645-077")
        self.assertTrue(any(message["type"] == "error" for message in result["messages"]))
        # A name that exists for another product: plain Odoo would create a
        # serial with this name for the product of the line. Here the module
        # is the one that refuses, for a canonical-looking name too.
        self.bypass_lot(self.plain, "700645-078")
        for foreign in ("FOREIGN-1", "700645-078"):
            result = load(self.product, foreign)
            errors = [message["message"] for message in result["messages"] if message["type"] == "error"]
            self.assertTrue(errors, foreign)
            self.assertTrue(any("cannot be typed or imported" in text for text in errors), errors)
        self.assertEqual(self.names(), [known.name], "nothing was created for the managed product")
        # The same import for a plain product creates the serial as Odoo always did.
        self.bypass_lot(self.product, "OLD 00018")
        result = load(self.plain, "OLD 00018")
        self.assertFalse(result["messages"], result["messages"])
        self.assertIn("OLD 00018", self.names(self.plain))

    # -- 11.7 --------------------------------------------------------------
    def test_operation_type_without_serials(self):
        """11.7: an operation type that asks for no serials still needs one."""
        warehouse = self.warehouse(self.company_a)
        loose = warehouse.in_type_id.copy({"use_create_lots": False, "use_existing_lots": False})
        for product, must_fail in ((self.product, True), (self.plain, False)):
            picking = self.picking(self.user_a, self.company_a, product, 1, picking_type=loose)
            picking.move_ids.quantity = 1
            picking.move_ids.picked = True
            if must_fail:
                with self.assertRaises(UserError):
                    picking.button_validate()
                self.assertNotEqual(picking.state, "done")
            else:
                picking.button_validate()
                self.assertEqual(picking.state, "done")

    def test_one_number_one_unit(self):
        """Validation: a line with a serial is exactly one unit.

        Checked with an old number as well: the rule "one unit in all
        companies" (9.3) does not watch old numbers, so only this check can
        refuse it; the message tells the two checks apart."""
        lot = self.Lot.sudo().browse(
            self.Counter.with_user(self.user_a).issue_serials(self.product.id, 1, "k")[0]["id"])
        old = self.bypass_lot(self.product, "OLD 00018")
        for serial in (old, lot):
            picking = self.move_with_lot(self.user_a, self.company_a, self.product, serial, "incoming")
            picking.move_line_ids.quantity = 2
            with self.assertRaises(UserError) as error:
                picking.button_validate()
            text = str(error.exception)
            self.assertIn("one serial number is exactly one unit", text)
            self.assertIn(serial.name, text)
            self.assertNotEqual(picking.state, "done")

    # -- 11.8 --------------------------------------------------------------
    def test_cancel_keeps_numbers(self):
        """11.8: cancelled after issuing: serials stay, the next issue goes on."""
        picking = self.picking(self.user_a, self.company_a, self.product, 3)
        self.dialog_save(picking, self.dialog_generate(picking, 3))
        picking.action_cancel()
        self.assertEqual(picking.state, "cancel")
        self.assertEqual(self.names(), ["700645-001", "700645-002", "700645-003"])
        lots = self.receive(self.user_a, self.company_a, self.product, 1)
        self.assertEqual(lots.name, "700645-004")

    # -- 11.12 -------------------------------------------------------------
    def test_recount(self):
        """11.12: only "Serial Recount" removes units without a serial, and only that."""
        Quant = self.env["stock.quant"]
        Quant._update_available_quantity(self.product, self.stock_a, 3)
        quant = Quant.search([("product_id", "=", self.product.id), ("location_id", "=", self.stock_a.id)])
        self.assertEqual((quant.quantity, quant.lot_id.id), (3, False))

        def count_down(user, target):
            record = quant.with_user(user).with_context(inventory_mode=True)
            record.inventory_quantity = target
            record.action_apply_inventory()

        with self.assertRaises(UserError):
            count_down(self.manager_a, 2)
        self.assertEqual(quant.quantity, 3)
        self.manager_a.groups_id = [Command.link(self.recount_group.id)]
        count_down(self.manager_a, 2)
        self.assertEqual(quant.quantity, 2)
        # With the right, any other move without a serial is still refused:
        # counting up, a delivery, an internal move.
        with self.assertRaises(UserError):
            count_down(self.manager_a, 5)
        for code in ("outgoing", "internal"):
            picking = self.picking(self.manager_a, self.company_a, self.product, 1, code=code)
            picking.move_ids.move_line_ids.unlink()
            picking.move_ids.write({"move_line_ids": [Command.create({
                "product_id": self.product.id, "product_uom_id": self.product.uom_id.id,
                "picking_id": picking.id, "quantity": 1,
                "location_id": picking.location_id.id, "location_dest_id": picking.location_dest_id.id})]})
            picking.move_ids.picked = True
            with self.assertRaises(UserError):
                picking.button_validate()
        # The unit comes back with a number: adjustment in, with an issued serial.
        lot = self.Lot.sudo().browse(
            self.Counter.with_user(self.manager_a).issue_serials(self.product.id, 1, "recount-1")[0]["id"])
        Quant.with_user(self.manager_a).with_context(inventory_mode=True).create({
            "product_id": self.product.id, "location_id": self.stock_a.id,
            "lot_id": lot.id, "inventory_quantity": 1}).action_apply_inventory()
        self.assertEqual(self.stock_of(lot), 1)

    def test_recount_group_is_empty_by_default(self):
        self.assertFalse(self.recount_group.users)
        self.assertFalse(self.admin_group.users - self.serial_admin)

    # -- 11.14 -------------------------------------------------------------
    def test_internal_return_scrap(self):
        """11.14: internal move, delivery, return, scrap: an existing serial is used."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        internal = self.move_with_lot(self.user_a, self.company_a, self.product, lot, "internal")
        internal.button_validate()
        self.assertEqual(internal.state, "done")
        self.assertEqual(self.stock_of(lot), 1)
        shelf = internal.location_dest_id
        # Delivery from the shelf.
        delivery = self.move_with_lot(self.user_a, self.company_a, self.product, lot, "outgoing")
        delivery.move_line_ids.location_id = shelf
        delivery.button_validate()
        self.assertEqual(self.stock_of(lot), 0)
        # Return of the delivery.
        wizard = self.env["stock.return.picking"].with_user(self.user_a).with_context(
            active_id=delivery.id, active_ids=delivery.ids, active_model="stock.picking").create({})
        wizard.product_return_moves.quantity = 1
        returned = self.env["stock.picking"].browse(wizard.action_create_returns()["res_id"])
        if not returned.move_line_ids.lot_id:
            returned.move_line_ids.unlink()
            returned.move_ids.write({"move_line_ids": [Command.create({
                "product_id": self.product.id, "product_uom_id": self.product.uom_id.id,
                "picking_id": returned.id, "lot_id": lot.id, "quantity": 1,
                "location_id": returned.location_id.id,
                "location_dest_id": returned.location_dest_id.id})]})
        returned.move_ids.picked = True
        returned.button_validate()
        self.assertEqual(returned.state, "done")
        self.assertEqual(returned.move_line_ids.lot_id, lot)
        self.assertEqual(self.stock_of(lot), 1)
        self.assertTrue(delivery.move_line_ids.om_settled_by_id)
        # Scrap: with the serial it works, without it is refused.
        Scrap = self.env["stock.scrap"].with_user(self.user_a)
        location = returned.move_line_ids.location_dest_id
        blind = Scrap.create({"product_id": self.product.id, "scrap_qty": 1, "location_id": location.id})
        with self.assertRaises(UserError):
            blind.do_scrap()
        self.assertNotEqual(blind.state, "done")
        scrap = Scrap.create({"product_id": self.product.id, "scrap_qty": 1,
                              "lot_id": lot.id, "location_id": location.id})
        scrap.action_validate()
        self.assertEqual(scrap.state, "done")
        self.assertEqual(self.stock_of(lot), 0)
        self.assertEqual(self.names(), ["700645-001"], "no serial appeared on the way")

    def test_done_line_is_frozen(self):
        """Path "edit a done line": the serial of a done line cannot be replaced."""
        lots = self.receive(self.user_a, self.company_a, self.product, 1)
        spare = self.Lot.sudo().browse(
            self.Counter.with_user(self.user_a).issue_serials(self.product.id, 1, "spare")[0]["id"])
        line = self.env["stock.move.line"].sudo().search([("lot_id", "=", lots.id)])
        for user in (self.user_a, self.manager_a, self.serial_admin):
            with self.assertRaises(UserError):
                line.with_user(user).write({"lot_id": spare.id})
            with self.assertRaises(UserError):
                line.with_user(user).write({"lot_name": spare.name})
            with self.assertRaises(UserError):
                line.with_user(user).write({"lot_id": False})
        self.assertEqual(line.lot_id, lots)

    def test_message_in_polish(self):
        """Section 10: the user sees the message in Polish, with the action."""
        self.env["res.lang"]._activate_lang("pl_PL")
        self.user_a.lang = "pl_PL"
        with self.assertRaises(UserError) as error:
            self.Lot.with_user(self.user_a).with_context(lang="pl_PL").create(
                {"name": "700645-001", "product_id": self.product.id})
        text = str(error.exception)
        self.assertIn("numerację zarządzaną", text)
        self.assertIn("Generuj numery serii/partii", text)
        self.assertIn("700645", text)

    # -- 11.16 -------------------------------------------------------------
    def test_plain_product_unchanged(self):
        """11.16: products without the flag behave as plain Odoo."""
        picking = self.picking(self.user_a, self.company_a, self.plain, 3)
        vals = self.dialog_generate(picking, 3, first="SN-0100")
        self.assertEqual([line["lot_name"] for line in vals], ["SN-0100", "SN-0101", "SN-0102"])
        self.dialog_save(picking, vals)
        picking.move_ids.picked = True
        picking.button_validate()
        self.assertEqual(self.names(self.plain), ["SN-0100", "SN-0101", "SN-0102"])
        # Typed name on a receipt creates the serial at validation.
        typed = self.picking(self.user_a, self.company_a, self.plain, 1)
        typed.move_line_ids.unlink()
        typed.move_ids.write({"move_line_ids": [Command.create({
            "product_id": self.plain.id, "product_uom_id": self.plain.uom_id.id, "picking_id": typed.id,
            "lot_name": "TYPED-1", "quantity": 1,
            "location_id": typed.location_id.id, "location_dest_id": typed.location_dest_id.id})]})
        typed.move_ids.picked = True
        typed.button_validate()
        self.assertIn("TYPED-1", self.names(self.plain))
        # Server-side generation, import list, rename, copy, delete.
        another = self.picking(self.user_a, self.company_a, self.plain, 2)
        another.move_ids._generate_serial_numbers("ZZ-01", 2)
        self.assertEqual(sorted(another.move_line_ids.mapped("lot_name")), ["ZZ-01", "ZZ-02"])
        listed = self.dialog_generate(another, 0, mode="import", text="NEW-A\nNEW-B")
        self.assertEqual([line["lot_name"] for line in listed], ["NEW-A", "NEW-B"])
        lot = self.Lot.with_user(self.user_a).create({"name": "FREE-1", "product_id": self.plain.id})
        lot.write({"name": "FREE-2"})
        self.assertTrue(lot.copy({"name": "FREE-3"}))
        lot.unlink()
        self.assertFalse(self.env["om.managed.serial.state"].sudo().search(
            [("lot_id.product_id", "=", self.plain.id)]))
        self.assertFalse(self.counter(self.plain))
