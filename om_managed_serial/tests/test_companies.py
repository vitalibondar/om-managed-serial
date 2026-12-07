from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.tests import tagged

from .common import ManagedSerialCase

# Two different rules can refuse a second unit of a number. Their messages
# start alike (9.6: nothing about the other company is revealed) and end
# differently, so a test knows which rule answered.
NO_MOVE_OUT = "does not continue a confirmed move out"     # 9.4
ONE_UNIT = "one number is one unit"                        # 9.3


@tagged("post_install", "-at_install")
class TestCompanies(ManagedSerialCase):
    """Section 9 and check 11.13: one thing, one record, one unit in all companies."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.make_product("700645")

    def incoming(self, user, company, lot, source=None):
        return self.move_with_lot(user, company, self.product, lot, "incoming", source=source)

    def outgoing(self, user, company, lot, destination=None):
        return self.move_with_lot(user, company, self.product, lot, "outgoing", destination=destination)

    def test_thing_moves_between_companies(self):
        """11.13: same number and record in the other company; never two at once."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        self.assertFalse(lot.company_id)
        self.assertEqual(lot.with_user(self.user_b).name, "700645-001", "visible to the other company")

        # While it is in company A, company B cannot receive it.
        attempt = self.incoming(self.user_b, self.company_b, lot)
        with self.assertRaises(UserError) as error:
            attempt.button_validate()
        text = str(error.exception)
        self.assertIn("700645-001", text)
        self.assertIn("already in use", text)
        self.assertIn("administrator", text)
        self.assertIn(NO_MOVE_OUT, text)
        warehouse_a = self.warehouse(self.company_a)
        for secret in (self.company_a.name, warehouse_a.name, warehouse_a.code,
                       warehouse_a.lot_stock_id.complete_name):
            self.assertNotIn(secret, text, "the message must not reveal the other company's stock (9.6)")
        self.assertEqual(self.stock_of(lot), 1)

        # A really ships it; now B receives the very same record.
        shipped = self.outgoing(self.user_a, self.company_a, lot)
        shipped.button_validate()
        self.assertEqual(self.stock_of(lot), 0)
        attempt.button_validate()
        self.assertEqual(attempt.state, "done")
        self.assertEqual(attempt.move_line_ids.lot_id, lot)
        self.assertEqual(self.Lot.sudo().search_count([("product_id", "=", self.product.id)]), 1)
        self.assertEqual(self.stock_of(lot), 1)
        self.assertEqual(shipped.move_line_ids.om_settled_by_id, attempt.move_line_ids)
        state = self.env["om.managed.serial.state"].sudo().search([("lot_id", "=", lot.id)])
        self.assertEqual(state.quantity, 1)

        # A second receipt of the same number: same location, or back in A.
        for user, company in ((self.user_b, self.company_b), (self.user_a, self.company_a)):
            again = self.incoming(user, company, lot)
            with self.assertRaises(UserError) as error:
                again.button_validate()
            self.assertIn(NO_MOVE_OUT, str(error.exception))
        self.assertEqual(self.stock_of(lot), 1)

        # And back: B returns it to where it came from, A takes it back.
        # (Plain Odoo allows a serial only once per location, the customer
        # location included, so the way back is a return, not a second sale.)
        sent_back = self.outgoing(self.user_b, self.company_b, lot, destination=self.supplier_loc)
        sent_back.button_validate()
        back = self.incoming(self.user_a, self.company_a, lot, source=self.customer_loc)
        back.button_validate()
        self.assertEqual(back.state, "done")
        self.assertEqual(self.stock_of(lot), 1)
        self.assertEqual(self.Lot.sudo().search_count([("product_id", "=", self.product.id)]), 1)

    def test_same_number_twice_in_one_receipt(self):
        """9.3: two lines with one number in one receipt: only one unit can exist."""
        row = self.Counter.with_user(self.user_a).issue_serials(self.product.id, 1, "k")[0]
        lot = self.Lot.sudo().browse(row["id"])
        picking = self.picking(self.user_a, self.company_a, self.product, 2)
        move = picking.move_ids
        move.move_line_ids.unlink()
        line = {"product_id": self.product.id, "product_uom_id": self.product.uom_id.id,
                "picking_id": picking.id, "lot_id": lot.id, "quantity": 1,
                "location_id": move.location_id.id, "location_dest_id": move.location_dest_id.id}
        # Two different shelves: plain Odoo only looks at one location at a
        # time, so only the shared state row can notice the second unit.
        stock = move.location_dest_id
        shelves = self.env["stock.location"].create([
            {"name": "Shelf %s" % n, "usage": "internal", "location_id": stock.id,
             "company_id": self.company_a.id} for n in (1, 2)])
        move.write({"move_line_ids": [
            Command.create(dict(line, location_dest_id=shelves[0].id)),
            Command.create(dict(line, location_dest_id=shelves[1].id)),
        ]})
        move.picked = True
        with self.assertRaises(UserError) as error:
            picking.button_validate()
        # The number was never in stock, so rule 9.4 has nothing to say:
        # the refusal comes from the shared state row alone.
        text = str(error.exception)
        self.assertIn(ONE_UNIT, text)
        self.assertNotIn(NO_MOVE_OUT, text)
        self.assertEqual(self.stock_of(lot), 0)

    def test_second_unit_by_adjustment(self):
        """An inventory adjustment cannot add a second unit of a number.

        Two rules stand in the way, one behind the other: the adjustment is
        a receipt that continues no move out (9.4), and, would that rule be
        gone, the shared state row still counts two units (9.3)."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        other_stock = self.warehouse(self.company_b).lot_stock_id
        manager_b = self.manager_a.copy({
            "login": "om_manager_b", "company_id": self.company_b.id,
            "company_ids": [Command.set(self.company_b.ids)]})
        with self.assertRaises(UserError) as error:
            self.env["stock.quant"].with_user(manager_b).with_context(inventory_mode=True).create({
                "product_id": self.product.id, "location_id": other_stock.id,
                "lot_id": lot.id, "inventory_quantity": 1}).action_apply_inventory()
        self.assertIn(NO_MOVE_OUT, str(error.exception))
        self.assertEqual(self.stock_of(lot), 1)
        # The state row on its own: the stock change itself, no operation line.
        with self.assertRaises(UserError) as error:
            self.env["stock.quant"]._update_available_quantity(self.product, other_stock, 1, lot_id=lot)
        self.assertIn(ONE_UNIT, str(error.exception))
        self.assertEqual(self.stock_of(lot), 1)

    def test_transit_counts_as_stock(self):
        """9.3: internal and transit locations of all companies are counted together."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        transit = self.env["stock.location"].create(
            {"name": "Between companies", "usage": "transit", "company_id": False})
        to_transit = self.outgoing(self.user_a, self.company_a, lot, destination=transit)
        to_transit.button_validate()
        self.assertEqual(self.stock_of(lot), 1, "on the way is still one unit")
        # What the module itself counts (not the helper of this test): the
        # state row holds the total over internal AND transit locations.
        State = self.env["om.managed.serial.state"].sudo()
        state = State.search([("lot_id", "=", lot.id)])
        self.assertEqual(state.quantity, 1, "the unit in transit is counted")
        self.assertEqual(State._total(lot.id), 1)
        # A second unit while the first is on the way: refused by the state
        # row (9.3). No operation line here, so rule 9.4 cannot be the one.
        other_stock = self.warehouse(self.company_b).lot_stock_id
        with self.assertRaises(UserError) as error:
            self.env["stock.quant"]._update_available_quantity(self.product, other_stock, 1, lot_id=lot)
        self.assertIn(ONE_UNIT, str(error.exception))
        # A receipt "from a supplier" in B while the thing is on the way is
        # refused too: a move into transit is not a move out (9.4).
        ghost = self.incoming(self.user_b, self.company_b, lot)
        with self.assertRaises(UserError) as error:
            ghost.button_validate()
        self.assertIn(NO_MOVE_OUT, str(error.exception))
        # The real continuation: from transit into B.
        arrival = self.incoming(self.user_b, self.company_b, lot, source=transit)
        arrival.button_validate()
        self.assertEqual(arrival.state, "done")
        self.assertEqual(self.stock_of(lot), 1)
        self.assertEqual(state.quantity, 1)

    def test_old_numbers_are_not_limited(self):
        """8.1: old numbers of a managed product move as before, no state row."""
        old = self.bypass_lot(self.product, "OLD 00018")
        self.incoming(self.user_a, self.company_a, old).button_validate()
        self.assertEqual(old.product_qty, 1)
        self.assertFalse(self.env["om.managed.serial.state"].sudo().search([("lot_id", "=", old.id)]))
        self.assertEqual(self.counter(self.product).last_number, 0, "old numbers take no counter value")
