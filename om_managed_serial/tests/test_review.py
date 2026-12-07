"""Regression tests for the defects found by the independent code review."""
from unittest.mock import patch

from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.tests import tagged

from .common import ManagedSerialCase

NOT_THERE = "is not in the source location"
ONE_UNIT = "Split it into lines of 1"
NEEDS_SERIAL = "every unit needs a serial number"


@tagged("post_install", "-at_install")
class TestReview(ManagedSerialCase):
    """Edits of done lines are made with ``sudo()`` on top of the user: with
    ``stock_account`` installed plain Odoo needs accounting rights for them,
    and the checks of this module look at the user, not at access rights."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.make_product("700645")
        cls.stock_a = cls.warehouse(cls.company_a).lot_stock_id
        cls.stock_b = cls.warehouse(cls.company_b).lot_stock_id

    def issued(self, key, product=None, user=None):
        user = user or self.user_a
        row = self.Counter.with_user(user).issue_serials((product or self.product).id, 1, key)[0]
        return self.Lot.sudo().browse(row["id"])

    def done_line(self, lot):
        return self.env["stock.move.line"].sudo().search(
            [("lot_id", "=", lot.id), ("state", "=", "done")])

    def line_vals(self, picking, **extra):
        move = picking.move_ids
        return dict({
            "product_id": move.product_id.id, "product_uom_id": move.product_id.uom_id.id,
            "picking_id": picking.id, "quantity": 1,
            "location_id": move.location_id.id, "location_dest_id": move.location_dest_id.id,
        }, **extra)

    # -- 1: a done line and the "Pick From" field ---------------------------
    def test_done_line_frozen_against_pick_from(self):
        """The serial of a done line cannot be swapped through ``quant_id``:
        plain Odoo copies the serial of the chosen quant into the line."""
        first = self.receive(self.user_a, self.company_a, self.product, 1)
        second = self.receive(self.user_a, self.company_a, self.product, 1)
        shipped = self.move_with_lot(self.user_a, self.company_a, self.product, first, "outgoing")
        shipped.button_validate()
        line = shipped.move_line_ids
        other_quant = self.env["stock.quant"].sudo().search(
            [("lot_id", "=", second.id), ("location_id", "=", self.stock_a.id)])
        self.assertEqual(other_quant.quantity, 1)
        for user in (self.user_a, self.manager_a, self.serial_admin):
            with self.assertRaises(UserError) as error:
                line.with_user(user).sudo().write({"quant_id": other_quant.id})
            self.assertIn("cannot be replaced", str(error.exception))
        self.assertEqual(line.lot_id, first)
        self.assertEqual((self.stock_of(first), self.stock_of(second)), (0, 1))
        # The quant of the very same serial changes nothing and is accepted.
        back = self.move_with_lot(
            self.user_a, self.company_a, self.product, first, "incoming", source=self.customer_loc)
        back.button_validate()
        own_quant = self.env["stock.quant"].sudo().search(
            [("lot_id", "=", second.id), ("location_id", "=", self.stock_a.id)])
        second_line = self.done_line(second)
        self.assertEqual(second_line.lot_id, second)
        self.assertTrue(own_quant)

    # -- 2: lines created or edited after validation ------------------------
    def test_line_added_to_done_picking_is_checked(self):
        """A line created on a done picking passes the same checks as at
        validation: plain Odoo moves its stock at once, without validating."""
        self.receive(self.user_a, self.company_a, self.product, 1)
        picking = self.env["stock.picking"].search(
            [("product_id", "=", self.product.id), ("state", "=", "done")]).with_user(self.user_a)
        move = picking.move_ids.sudo()

        def add(**extra):
            move.write({"move_line_ids": [Command.create(self.line_vals(picking, **extra))]})

        with self.assertRaises(UserError) as error:
            add()
        self.assertIn(NEEDS_SERIAL, str(error.exception))
        spare = self.issued("spare")
        with self.assertRaises(UserError) as error:
            add(lot_id=spare.id, quantity=2)
        self.assertIn(ONE_UNIT, str(error.exception))
        old = self.bypass_lot(self.product, "OLD 00018")
        with self.assertRaises(UserError) as error:
            add(lot_id=old.id, quantity=2)
        self.assertIn(ONE_UNIT, str(error.exception))
        self.assertEqual(len(move.move_line_ids), 1)
        # A proper line (issued number, one unit) is still accepted.
        add(lot_id=spare.id)
        self.assertEqual(self.stock_of(spare), 1)

    def test_line_added_to_done_picking_settles_return(self):
        """9.4 on a done picking: a known number comes back only as the
        continuation of a move out, and that move is consumed once."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        shipped = self.move_with_lot(self.user_a, self.company_a, self.product, lot, "outgoing")
        shipped.button_validate()
        other = self.receive(self.user_b, self.company_b, self.product, 1)
        picking = self.env["stock.picking"].search(
            [("move_line_ids.lot_id", "=", other.id)]).with_user(self.user_b)
        picking.move_ids.sudo().write(
            {"move_line_ids": [Command.create(self.line_vals(picking, lot_id=lot.id))]})
        added = picking.move_line_ids.filtered(lambda line: line.lot_id == lot)
        self.assertEqual(shipped.move_line_ids.om_settled_by_id, added)
        self.assertEqual(self.stock_of(lot), 1)

    def test_recount_right_on_done_picking(self):
        """The recount right opens nothing else on a done picking either."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        self.manager_a.groups_id = [Command.link(self.recount_group.id)]
        shipped = self.move_with_lot(self.manager_a, self.company_a, self.product, lot, "outgoing")
        shipped.button_validate()
        self.env["stock.quant"]._update_available_quantity(self.product, self.stock_a, 1)
        with self.assertRaises(UserError) as error:
            shipped.move_ids.sudo().write({"move_line_ids": [Command.create(self.line_vals(shipped))]})
        self.assertIn(NEEDS_SERIAL, str(error.exception))

    def test_quantity_of_done_line(self):
        """A done line of a managed product stays one unit per number."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        line = self.done_line(lot).with_user(self.user_a).sudo()
        with self.assertRaises(UserError) as error:
            line.quantity = 3
        self.assertIn(ONE_UNIT, str(error.exception))
        self.assertEqual(self.stock_of(lot), 1)
        old = self.bypass_lot(self.product, "OLD 00018")
        receipt = self.move_with_lot(self.user_a, self.company_a, self.product, old, "incoming")
        receipt.button_validate()
        with self.assertRaises(UserError) as error:
            receipt.move_line_ids.sudo().quantity = 3
        self.assertIn(ONE_UNIT, str(error.exception))
        self.assertEqual(old.product_qty, 1)

    def test_done_line_without_serial_cannot_be_redirected(self):
        """A recount line (no serial, to the adjustment location) cannot be
        pointed somewhere else after validation."""
        self.env["stock.quant"]._update_available_quantity(self.product, self.stock_a, 2)
        self.manager_a.groups_id = [Command.link(self.recount_group.id)]
        quant = self.env["stock.quant"].search(
            [("product_id", "=", self.product.id), ("location_id", "=", self.stock_a.id)])
        record = quant.with_user(self.manager_a).with_context(inventory_mode=True)
        record.inventory_quantity = 1
        record.action_apply_inventory()
        line = self.env["stock.move.line"].search(
            [("product_id", "=", self.product.id), ("state", "=", "done")]).with_user(self.manager_a).sudo()
        self.assertEqual((len(line), line.lot_id.id), (1, False))
        with self.assertRaises(UserError) as error:
            line.location_dest_id = self.customer_loc
        self.assertIn(NEEDS_SERIAL, str(error.exception))

    def test_zeroed_receipt_releases_the_move_out(self):
        """A receipt corrected to zero after validation gives the move out
        back, so the real receipt can still be made."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        shipped = self.move_with_lot(self.user_a, self.company_a, self.product, lot, "outgoing")
        shipped.button_validate()
        wrong = self.move_with_lot(self.user_b, self.company_b, self.product, lot, "incoming")
        wrong.button_validate()
        self.assertEqual(shipped.move_line_ids.om_settled_by_id, wrong.move_line_ids)
        wrong.move_line_ids.sudo().quantity = 0
        self.assertFalse(shipped.move_line_ids.om_settled_by_id)
        self.assertEqual(self.stock_of(lot), 0)
        right = self.move_with_lot(self.user_a, self.company_a, self.product, lot, "incoming")
        right.button_validate()
        self.assertEqual(shipped.move_line_ids.om_settled_by_id, right.move_line_ids)
        self.assertEqual(self.stock_of(lot), 1)

    # -- 3: negative stock of a number --------------------------------------
    def test_number_cannot_leave_a_place_where_it_is_not(self):
        """9.3: a number of a managed product never goes negative. Without
        this, a delivery from the wrong company followed by a receipt leaves
        two real units and a negative "ghost" that hides one of them."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        ghost = self.move_with_lot(self.user_b, self.company_b, self.product, lot, "outgoing")
        with self.assertRaises(UserError) as error:
            ghost.button_validate()
        text = str(error.exception)
        self.assertIn(NOT_THERE, text)
        self.assertIn("700645-001", text)
        self.assertNotIn(self.company_a.name, text)
        self.assertNotEqual(ghost.state, "done")
        self.env["stock.quant"].flush_model()
        self.env.cr.execute(
            "SELECT count(*) FROM stock_quant q JOIN stock_location l ON l.id = q.location_id "
            "WHERE q.lot_id = %s AND q.quantity < 0 AND l.usage IN ('internal', 'transit')", [lot.id])
        self.assertEqual(self.env.cr.fetchone()[0], 0)
        self.assertEqual(self.stock_of(lot), 1)
        # Same company, wrong shelf: refused as well.
        shelf = self.env["stock.location"].create({
            "name": "Empty shelf", "usage": "internal", "location_id": self.stock_a.id,
            "company_id": self.company_a.id})
        wrong = self.move_with_lot(self.user_a, self.company_a, self.product, lot, "outgoing", source=shelf)
        with self.assertRaises(UserError) as error:
            wrong.button_validate()
        self.assertIn(NOT_THERE, str(error.exception))
        # Old numbers are not touched by the rule (8.1).
        old = self.bypass_lot(self.product, "OLD 00018")
        self.move_with_lot(self.user_a, self.company_a, self.product, old, "outgoing").button_validate()
        self.assertEqual(old.product_qty, -1)

    def test_untracked_stock_does_not_lend_a_number(self):
        """A unit without a serial does not stand in for a number that is not
        in the location: it is recounted and put back with a number (6)."""
        lot = self.issued("label")
        self.env["stock.quant"]._update_available_quantity(self.product, self.stock_a, 1)
        delivery = self.move_with_lot(self.user_a, self.company_a, self.product, lot, "outgoing")
        with self.assertRaises(UserError) as error:
            delivery.button_validate()
        self.assertIn(NOT_THERE, str(error.exception))
        untracked = self.env["stock.quant"].search(
            [("product_id", "=", self.product.id), ("location_id", "=", self.stock_a.id)])
        self.assertEqual((untracked.lot_id.id, untracked.quantity), (False, 1))

    def test_negative_quant_does_not_hide_a_unit(self):
        """9.3: the total counts real units only. A negative row left from
        before the module does not make room for a second unit."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        self.env.flush_all()
        self.env.cr.execute(
            "INSERT INTO stock_quant (product_id, company_id, location_id, lot_id, quantity, reserved_quantity, in_date) "
            "VALUES (%s, %s, %s, %s, -1, 0, now())",
            [self.product.id, self.company_b.id, self.stock_b.id, lot.id])
        self.env.invalidate_all()
        State = self.env["om.managed.serial.state"].sudo()
        self.assertEqual(State._total(lot.id), 1)
        shelf = self.env["stock.location"].create({
            "name": "Shelf B", "usage": "internal", "location_id": self.stock_b.id,
            "company_id": self.company_b.id})
        with self.assertRaises(UserError) as error:
            self.env["stock.quant"]._update_available_quantity(self.product, shelf, 1, lot_id=lot)
        self.assertIn("one number is one unit", str(error.exception))

    # -- 4: prefix with a space inside --------------------------------------
    def test_prefix_with_space_inside(self):
        """3.2 forbids spaces at the ends only: "AB 12" is a valid prefix."""
        product = self.make_product("AB 12", managed=False)
        seventh = self.bypass_lot(product, "AB 12-007")
        self.bypass_lot(product, "OLD 1")
        product.with_user(self.serial_admin).action_enable_managed_serial()
        self.assertEqual(self.counter(product).last_number, 7, "existing numbers are recognised")
        self.assertEqual(seventh.om_number, 7)
        eighth = self.issued("s1", product=product)
        self.assertEqual((eighth.name, eighth.om_number), ("AB 12-008", 8))
        # Reconcile: a number created around the checks is adopted.
        rogue = self.bypass_lot(product, "AB 12-020")
        self.counter(product).with_user(self.serial_admin).action_reconcile()
        self.assertEqual((rogue.om_number, self.counter(product).last_number), (20, 20))
        # Correction of a name: canonical is accepted, non-canonical refused.
        old = self.Lot.sudo().search([("product_id", "=", product.id), ("name", "=", "OLD 1")])
        old.with_user(self.serial_admin)._om_correct_name("AB 12-030", "label says 030")
        self.assertEqual((old.om_number, self.counter(product).last_number), (30, 30))
        for bad in ("AB 12-0031", "AB 12 -031", "AB12-031", "AB  12-031"):
            with self.assertRaises(UserError, msg=bad):
                eighth.with_user(self.serial_admin)._om_correct_name(bad, "typo")

    def test_prefix_with_space_blocks_bad_names(self):
        product = self.make_product("AB 12", managed=False)
        self.bypass_lot(product, "AB 12-0999")
        with self.assertRaises(UserError) as error:
            product.with_user(self.serial_admin).action_enable_managed_serial()
        self.assertIn("AB 12-0999", str(error.exception))

    # -- 5: request keys -----------------------------------------------------
    def test_move_generates_after_product_change(self):
        """A move without a picking keeps generating after its product changes."""
        other = self.make_product("700646")
        move = self.env["stock.move"].with_user(self.user_a).create({
            "name": "loose", "product_id": self.product.id, "product_uom_qty": 1,
            "product_uom": self.product.uom_id.id,
            "location_id": self.supplier_loc.id, "location_dest_id": self.stock_a.id})
        move._generate_serial_numbers("", 1)
        self.assertEqual(move.move_line_ids.lot_id.name, "700645-001")
        move.move_line_ids.unlink()
        move.product_id = other
        move._generate_serial_numbers("", 1)
        self.assertEqual(move.move_line_ids.lot_id.name, "700646-001")

    def test_client_key_cannot_block_a_document(self):
        """A key sent by a client lives in its own space: it can never take
        the key of somebody else's document."""
        picking = self.picking(self.user_a, self.company_a, self.product, 2)
        for ordinal in (1, 2):
            key = "stock.picking:%s:product:%s:%s" % (picking.id, self.product.id, ordinal)
            self.Counter.with_user(self.user_b).issue_serials(self.product.id, 1, key)
            self.Lot.with_user(self.user_b).with_context(
                om_managed_serial_request_key=key).create({"product_id": self.product.id})
        self.assertEqual(self.counter(self.product).last_number, 4)
        vals = self.dialog_generate(picking, 2)
        self.assertEqual([line["lot_name"] for line in vals], ["700645-005", "700645-006"])
        # The same client key still gives the same answer.
        key = "stock.picking:%s:product:%s:1" % (picking.id, self.product.id)
        again = self.Counter.with_user(self.user_b).issue_serials(self.product.id, 1, key)
        self.assertEqual(again[0]["name"], "700645-001")

    # -- 6: template button with archived variants ---------------------------
    def test_template_button_with_archived_variant(self):
        product = self.make_product("700700", managed=False)
        template = product.product_tmpl_id
        archived = self.env["product.product"].create(
            {"product_tmpl_id": template.id, "active": False})
        self.assertEqual(template.product_variant_count, 1, "the button is shown")
        template.with_user(self.serial_admin).action_enable_managed_serial()
        self.assertTrue(product.managed_serial)
        self.assertFalse(archived.managed_serial)

    # -- 7: recount right and scrap ------------------------------------------
    def test_recount_right_does_not_open_scrap(self):
        """6: the recount right covers the adjustment location only. Scrap
        locations have the same usage in Odoo and must stay closed."""
        self.env["stock.quant"]._update_available_quantity(self.product, self.stock_a, 2)
        self.manager_a.groups_id = [Command.link(self.recount_group.id)]
        scrap = self.env["stock.scrap"].with_user(self.manager_a).create(
            {"product_id": self.product.id, "scrap_qty": 1, "location_id": self.stock_a.id})
        self.assertEqual(scrap.scrap_location_id.usage, "inventory")
        with self.assertRaises(UserError) as error:
            scrap.do_scrap()
        self.assertIn(NEEDS_SERIAL, str(error.exception))
        # Any other "inventory" location is closed too.
        loss = self.env["stock.location"].create(
            {"name": "Other loss", "usage": "inventory", "company_id": self.company_a.id})
        # (An operation type that asks for no serials: otherwise plain Odoo
        # refuses first and the right of this module is not what is tested.)
        loose = self.warehouse(self.company_a).int_type_id.copy(
            {"use_create_lots": False, "use_existing_lots": False})
        picking = self.picking(self.manager_a, self.company_a, self.product, 1,
                               code="internal", picking_type=loose, destination=loss)
        picking.move_ids.move_line_ids.unlink()
        picking.move_ids.write({"move_line_ids": [Command.create(self.line_vals(picking))]})
        picking.move_ids.picked = True
        with self.assertRaises(UserError) as error:
            picking.button_validate()
        self.assertIn(NEEDS_SERIAL, str(error.exception))
        # The real recount still works.
        quant = self.env["stock.quant"].search(
            [("product_id", "=", self.product.id), ("location_id", "=", self.stock_a.id)])
        record = quant.with_user(self.manager_a).with_context(inventory_mode=True)
        record.inventory_quantity = 1
        record.action_apply_inventory()
        self.assertEqual(quant.quantity, 1)

    # -- 8: the administrator group ------------------------------------------
    def test_admin_group_alone_is_enough(self):
        """A Managed Serial Administrator needs no separate Inventory right
        for the administrator dialogs."""
        admin = self.env["res.users"].with_context(no_reset_password=True).create({
            "name": "only admin", "login": "om_only_admin",
            "company_id": self.company_a.id, "company_ids": [Command.set(self.company_a.ids)],
            "groups_id": [Command.set([self.env.ref("base.group_user").id, self.admin_group.id])]})
        self.assertIn(self.env.ref("stock.group_stock_user"), self.admin_group.implied_ids)
        self.bypass_lot(self.product, "700645-004")
        Wizard = self.env["om.managed.serial.reason"].with_user(admin)
        Wizard.create({"action": "reconcile", "product_id": self.product.id}).action_apply()
        self.assertEqual(self.counter(self.product).last_number, 4)
        lot = self.Lot.sudo().search([("product_id", "=", self.product.id)])
        Wizard.create({"action": "correct", "lot_id": lot.id, "new_name": "700645-005",
                       "reason": "label"}).action_apply()
        self.assertEqual(lot.name, "700645-005")
        Wizard.create({"action": "disable", "product_id": self.product.id,
                       "reason": "test"}).action_apply()
        self.assertFalse(self.product.managed_serial)

    # -- 9: lock order --------------------------------------------------------
    def test_counters_are_locked_in_product_order(self):
        """5.3: several products in one request: counters are locked by
        ascending product ID, whatever the order of the request."""
        second = self.make_product("700646")
        self.assertLess(self.product.id, second.id)
        Counter = type(self.Counter)
        original = Counter._issue
        order = []

        def spy(self, product, *args, **kwargs):
            order.append(product.id)
            return original(self, product, *args, **kwargs)

        Lot = self.Lot.with_user(self.user_a).with_context(om_managed_serial_request_key="batch-1")
        with patch.object(Counter, "_issue", spy):
            lots = Lot.create([
                {"product_id": second.id}, {"product_id": self.product.id}, {"product_id": second.id}])
        self.assertEqual(order, [self.product.id, second.id, second.id])
        self.assertEqual(lots.mapped("name"), ["700646-001", "700645-001", "700646-002"],
                         "records come back in the order of the request")
        self.assertEqual(Lot.create([
            {"product_id": second.id}, {"product_id": self.product.id}, {"product_id": second.id}]), lots,
            "the same request gives the same records")

    def test_direct_create_is_all_or_nothing(self):
        """5.8: several records in one direct request: all or nothing, even
        when the caller catches the error and goes on."""
        self.set_counter(self.product, 99998)
        Lot = self.Lot.with_user(self.user_a).with_context(om_managed_serial_request_key="batch-2")
        failed = False
        try:
            Lot.create([{"product_id": self.product.id}, {"product_id": self.product.id}])
        except UserError:
            failed = True
        self.assertTrue(failed)
        self.assertEqual(self.counter(self.product).last_number, 99998)
        self.assertFalse(self.Lot.sudo().search([("product_id", "=", self.product.id)]))

    # -- 10: typed old number and the company of the document ----------------
    def test_typed_old_number_of_the_document_company(self):
        """A typed old number is looked up in the company of the document,
        never in another company."""
        in_a = self.bypass_lot(self.product, "OLD 7", company=self.company_a)
        picking = self.picking(self.user_b, self.company_b, self.product, 1)
        move = picking.move_ids
        move.move_line_ids.unlink()
        vals = self.line_vals(picking, lot_name="OLD 7")
        self.assertNotIn("company_id", vals)
        with self.assertRaises(UserError) as error:
            move.write({"move_line_ids": [Command.create(vals)]})
        self.assertIn("does not exist for it", str(error.exception))
        in_b = self.bypass_lot(self.product, "OLD 7", company=self.company_b)
        self.assertLess(in_a.id, in_b.id)
        move.write({"move_line_ids": [Command.create(vals)]})
        self.assertEqual(move.move_line_ids.lot_id, in_b)
        # A user who works in several companies at once, the current one
        # being A: the company of the document decides, not the current one.
        both = (self.company_a | self.company_b).ids
        multi = move.with_user(self.serial_admin).with_context(allowed_company_ids=both)
        self.assertEqual(multi.env.company, self.company_a)
        multi.move_line_ids.unlink()
        multi.write({"move_line_ids": [Command.create(vals)]})
        self.assertEqual(move.move_line_ids.lot_id, in_b)
        # A shared record is found from any company.
        shared = self.bypass_lot(self.product, "OLD 8")
        move.move_line_ids.unlink()
        move.write({"move_line_ids": [Command.create(self.line_vals(picking, lot_name="OLD 8"))]})
        self.assertEqual(move.move_line_ids.lot_id, shared)
        # Import list in the dialog: same rule.
        with self.assertRaises(UserError):
            self.dialog_generate(
                self.picking(self.user_c_like_b(), self.company_c, self.product, 1), 0,
                mode="import", text="OLD 7")

    def user_c_like_b(self):
        return self.user_b.copy({
            "login": "om_user_c", "company_id": self.company_c.id,
            "company_ids": [Command.set(self.company_c.ids)]})
