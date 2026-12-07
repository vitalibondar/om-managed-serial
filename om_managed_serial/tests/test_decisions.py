"""Three decisions taken after the review:

* a receipt consumes only a move out of the same kind (9.4);
* a jump of the counter by more than 1000 numbers needs an explicit
  confirmation (7.3, 7.4);
* a direct creation with a request key keeps the other fields it was given.
"""
from odoo.exceptions import AccessError, UserError
from odoo.fields import Command
from odoo.tests import tagged

from ..models.tools import JUMP_LIMIT, LIMIT
from .common import ManagedSerialCase

NO_MOVE_OUT = "does not continue a confirmed move out"
OTHER_WAY = "left stock in another way"


@tagged("post_install", "-at_install")
class TestSettleSameKind(ManagedSerialCase):
    """9.4: what a receipt may continue."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.make_product("700645")
        cls.user_a.groups_id = [Command.link(cls.env.ref("stock.group_stock_multi_locations").id)]
        cls.manager_b = cls.manager_a.copy({
            "login": "om_manager_b", "company_id": cls.company_b.id,
            "company_ids": [Command.set(cls.company_b.ids)]})

    # -- helpers ---------------------------------------------------------
    def incoming(self, user, company, lot, source=None):
        return self.move_with_lot(user, company, self.product, lot, "incoming", source=source)

    def outgoing(self, user, company, lot, destination=None):
        return self.move_with_lot(user, company, self.product, lot, "outgoing", destination=destination)

    def out_line(self, lot):
        """The last done line that took the number out of stock."""
        return self.env["stock.move.line"].sudo().search([
            ("lot_id", "=", lot.id), ("state", "=", "done"),
            ("location_id.usage", "in", ("internal", "transit")),
            ("location_dest_id.usage", "not in", ("internal", "transit")),
        ], order="id desc", limit=1)

    def scrap(self, lot, company=None):
        company = company or self.company_a
        scrap = self.env["stock.scrap"].with_company(company).create({
            "product_id": self.product.id, "scrap_qty": 1, "lot_id": lot.id,
            "location_id": self.warehouse(company).lot_stock_id.id})
        scrap.action_validate()
        self.assertEqual(scrap.state, "done")
        self.assertEqual(self.stock_of(lot), 0)
        return scrap

    def adjust(self, user, company, lot, quantity):
        """Inventory adjustment of the number in the stock of ``company``."""
        stock = self.warehouse(company).lot_stock_id
        Quant = self.env["stock.quant"].with_user(user).with_context(
            inventory_mode=True, allowed_company_ids=company.ids)
        quant = Quant.search([("lot_id", "=", lot.id), ("location_id", "=", stock.id)])
        if quant:
            quant.inventory_quantity = quantity
        else:
            quant = Quant.create({
                "product_id": self.product.id, "location_id": stock.id,
                "lot_id": lot.id, "inventory_quantity": quantity})
        quant.action_apply_inventory()

    def assert_refused(self, picking, lot, expected=OTHER_WAY):
        with self.assertRaises(UserError) as error:
            picking.button_validate()
        text = str(error.exception)
        self.assertIn(expected, text)
        self.assertIn(lot.name, text)
        self.assertEqual(self.stock_of(lot), 0)
        return text

    # -- refused: the thing left for good ----------------------------------
    def test_scrapped_is_not_received_from_vendor(self):
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        self.scrap(lot)
        scrapped = self.out_line(lot)
        self.assertTrue(scrapped.location_dest_id.scrap_location)
        for source in (self.supplier_loc, self.customer_loc):
            self.assert_refused(self.incoming(self.user_a, self.company_a, lot, source=source), lot)
            # 9.6: another company learns nothing about how the number left.
            text = self.assert_refused(
                self.incoming(self.user_b, self.company_b, lot, source=source), lot, expected=NO_MOVE_OUT)
            self.assertNotIn(OTHER_WAY, text)
            for secret in (self.company_a.name, scrapped.location_dest_id.complete_name,
                           self.warehouse(self.company_a).code):
                self.assertNotIn(secret, text)
        self.assertFalse(scrapped.om_settled_by_id, "the scrap line was not consumed")

    def test_consumed_is_not_received_from_vendor(self):
        """A unit used up in manufacturing (moved to the production location)."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        production = self.product.with_company(self.company_a).property_stock_production
        used = self.outgoing(self.user_a, self.company_a, lot, destination=production)
        used.button_validate()
        self.assertEqual(self.stock_of(lot), 0)
        self.assert_refused(self.incoming(self.user_a, self.company_a, lot), lot)
        self.assert_refused(
            self.incoming(self.user_b, self.company_b, lot, source=self.customer_loc), lot,
            expected=NO_MOVE_OUT)
        self.assertFalse(used.move_line_ids.om_settled_by_id)
        # The mirror operation, from the very same location, is accepted.
        back = self.incoming(self.user_a, self.company_a, lot, source=production)
        back.button_validate()
        self.assertEqual(self.stock_of(lot), 1)
        self.assertEqual(used.move_line_ids.om_settled_by_id, back.move_line_ids)

    def test_lost_by_adjustment(self):
        """Lost at a count: only a count with the same adjustment location
        brings it back."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        self.adjust(self.manager_a, self.company_a, lot, 0)
        self.assertEqual(self.stock_of(lot), 0)
        lost = self.out_line(lot)
        self.assertEqual(lost.location_dest_id.usage, "inventory")
        self.assert_refused(self.incoming(self.user_a, self.company_a, lot), lot)
        # The adjustment location of another company is another location.
        other = self.product.with_company(self.company_b).property_stock_inventory
        self.assertNotEqual(other, lost.location_dest_id)
        with self.assertRaises(UserError) as error:
            self.adjust(self.manager_b, self.company_b, lot, 1)
        self.assertIn(NO_MOVE_OUT, str(error.exception))
        self.assertEqual(self.stock_of(lot), 0)
        self.assertFalse(lost.om_settled_by_id)
        # Found again where it was lost.
        self.adjust(self.manager_a, self.company_a, lot, 1)
        self.assertEqual(self.stock_of(lot), 1)
        self.assertTrue(lost.om_settled_by_id)
        self.assertEqual(lost.om_settled_by_id.location_id, lost.location_dest_id)

    def test_scrap_location_is_matched_exactly(self):
        """Same usage is not enough: scrap and count are both "inventory"."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        self.scrap(lot)
        scrapped = self.out_line(lot)
        with self.assertRaises(UserError) as error:
            self.adjust(self.manager_a, self.company_a, lot, 1)
        self.assertIn(OTHER_WAY, str(error.exception))
        self.assertEqual(self.stock_of(lot), 0)
        # Back out of the scrap location itself.
        back = self.incoming(self.user_a, self.company_a, lot, source=scrapped.location_dest_id)
        back.button_validate()
        self.assertEqual(self.stock_of(lot), 1)
        self.assertEqual(scrapped.om_settled_by_id, back.move_line_ids)

    # -- accepted: partners are one kind -----------------------------------
    def test_sale_and_customer_return(self):
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        sold = self.outgoing(self.user_a, self.company_a, lot)
        sold.button_validate()
        back = self.incoming(self.user_a, self.company_a, lot, source=self.customer_loc)
        back.button_validate()
        self.assertEqual(self.stock_of(lot), 1)
        self.assertEqual(sold.move_line_ids.om_settled_by_id, back.move_line_ids)

    def test_sent_to_vendor_and_received_back(self):
        """Repair at the vendor: out to Vendors, in from Vendors."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        sent = self.outgoing(self.user_a, self.company_a, lot, destination=self.supplier_loc)
        sent.button_validate()
        back = self.incoming(self.user_a, self.company_a, lot)
        back.button_validate()
        self.assertEqual(self.stock_of(lot), 1)
        self.assertEqual(sent.move_line_ids.om_settled_by_id, back.move_line_ids)

    def test_between_companies_through_partners(self):
        """Company A sells through Customers, company B receives from Vendors."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        sold = self.outgoing(self.user_a, self.company_a, lot)
        sold.button_validate()
        received = self.incoming(self.user_b, self.company_b, lot)
        received.button_validate()
        self.assertEqual(self.stock_of(lot), 1)
        self.assertEqual(sold.move_line_ids.om_settled_by_id, received.move_line_ids)
        self.assertEqual(self.Lot.sudo().search_count([("product_id", "=", self.product.id)]), 1)

    # -- one move out, one return ------------------------------------------
    def test_settled_sale_does_not_cover_a_later_scrap(self):
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        sold = self.outgoing(self.user_a, self.company_a, lot)
        sold.button_validate()
        back = self.incoming(self.user_a, self.company_a, lot, source=self.customer_loc)
        back.button_validate()
        self.scrap(lot)
        self.assert_refused(self.incoming(self.user_a, self.company_a, lot), lot)
        self.assertEqual(sold.move_line_ids.om_settled_by_id, back.move_line_ids)

    def test_nothing_left_keeps_the_old_message(self):
        """No open move out at all: the answer does not hint at one."""
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        sold = self.outgoing(self.user_a, self.company_a, lot)
        sold.button_validate()
        self.incoming(self.user_b, self.company_b, lot).button_validate()
        self.env["stock.quant"]._update_available_quantity(
            self.product, self.warehouse(self.company_b).lot_stock_id, -1, lot_id=lot)
        again = self.incoming(self.user_a, self.company_a, lot)
        text = self.assert_refused(again, lot, expected=NO_MOVE_OUT)
        self.assertNotIn(OTHER_WAY, text)

    def test_first_receipt_from_anywhere(self):
        """A number that was never in stock enters by any way."""
        production = self.product.with_company(self.company_a).property_stock_production
        for index, source in enumerate((self.supplier_loc, self.customer_loc, production)):
            lot = self.Counter.with_user(self.user_a)._issue(
                self.product, 1, self.company_a, "first-%s" % index)
            self.incoming(self.user_a, self.company_a, lot, source=source).button_validate()
            self.assertEqual(self.stock_of(lot), 1)


@tagged("post_install", "-at_install")
class TestCounterJump(ManagedSerialCase):
    """A jump of more than 1000 numbers needs an explicit confirmation."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.make_product("K-1")
        cls.Wizard = cls.env["om.managed.serial.reason"].with_user(cls.serial_admin)

    def last(self):
        return self.counter(self.product).last_number

    def assert_jump_refused(self, call, last, new):
        with self.assertRaises(UserError) as error:
            call()
        text = str(error.exception)
        for part in (self.product.display_name, str(last), str(new), str(LIMIT - new), "Confirm"):
            self.assertIn(part, text)
        self.assertEqual(self.last(), last, "nothing changed")

    def test_reconcile_jump(self):
        self.set_counter(self.product, 12)
        counter = self.counter(self.product).with_user(self.serial_admin)
        # Up to the limit of the jump nothing is asked.
        counter.action_reconcile(12 + JUMP_LIMIT)
        self.assertEqual(self.last(), 12 + JUMP_LIMIT)
        last = self.last()
        self.assert_jump_refused(lambda: counter.action_reconcile(last + JUMP_LIMIT + 1), last, last + JUMP_LIMIT + 1)
        self.assert_jump_refused(lambda: counter.action_reconcile(LIMIT), last, LIMIT)
        counter.action_reconcile(last + JUMP_LIMIT + 1, confirm_jump=True)
        self.assertEqual(self.last(), last + JUMP_LIMIT + 1)

    def test_reconcile_jump_in_dialog(self):
        vals = {"action": "reconcile", "product_id": self.product.id, "new_value": 5000}
        self.assert_jump_refused(lambda: self.Wizard.create(vals).action_apply(), 0, 5000)
        wizard = self.Wizard.create(vals)
        self.assertFalse(wizard.confirm_jump)
        wizard.confirm_jump = True
        wizard.action_apply()
        self.assertEqual(self.last(), 5000)
        self.assertEqual(
            self.Counter.with_user(self.user_a)._issue(self.product, 1, self.company_a, "after").name,
            "K-1-5001")

    def test_correction_jump(self):
        lot = self.Counter.with_user(self.user_a)._issue(self.product, 1, self.company_a, "one")
        as_admin = lot.with_user(self.serial_admin)
        self.assert_jump_refused(lambda: as_admin._om_correct_name("K-1-99999", "typo"), 1, 99999)
        self.assertEqual(lot.name, "K-1-001")
        self.assertFalse(self.env["om.managed.serial.retired"].sudo().search(
            [("product_id", "=", self.product.id)]), "the old name was not withdrawn")
        # A small step is not a jump.
        as_admin._om_correct_name("K-1-%s" % (1 + JUMP_LIMIT), "label")
        self.assertEqual(self.last(), 1 + JUMP_LIMIT)
        # In the dialog, with the box ticked.
        vals = {"action": "correct", "lot_id": lot.id, "new_name": "K-1-5000", "reason": "label"}
        self.assert_jump_refused(lambda: self.Wizard.create(vals).action_apply(), 1 + JUMP_LIMIT, 5000)
        self.Wizard.create(dict(vals, confirm_jump=True)).action_apply()
        self.assertEqual(lot.name, "K-1-5000")
        self.assertEqual(self.last(), 5000)

    def test_correction_below_the_counter_is_no_jump(self):
        self.set_counter(self.product, 9000)
        lot = self.bypass_lot(self.product, "old-1")
        lot.with_user(self.serial_admin)._om_correct_name("K-1-100", "label")
        self.assertEqual(lot.name, "K-1-100")
        self.assertEqual(self.last(), 9000)

    def test_no_confirmation_by_client_flag(self):
        """7.5: the confirmation is the field of the dialog, never a flag
        in the context of the request."""
        lot = self.Counter.with_user(self.user_a)._issue(self.product, 1, self.company_a, "one")
        flags = ("confirm_jump", "default_confirm_jump", "om_confirm_jump", "om_managed_serial_token",
                 "om_managed_serial_confirm_jump", "force", "bypass")
        for value in (True, 1, "1"):
            context = dict.fromkeys(flags, value)
            counter = self.counter(self.product).with_user(self.serial_admin).with_context(**context)
            self.assert_jump_refused(lambda: counter.action_reconcile(5000), 1, 5000)
            as_admin = lot.with_user(self.serial_admin).with_context(**context)
            self.assert_jump_refused(lambda: as_admin._om_correct_name("K-1-5000", "typo"), 1, 5000)
            Wizard = self.Wizard.with_context(**context)
            for vals in ({"action": "reconcile", "product_id": self.product.id, "new_value": 5000},
                         {"action": "correct", "lot_id": lot.id, "new_name": "K-1-5000", "reason": "typo"}):
                wizard = Wizard.create(vals)
                self.assertFalse(wizard.confirm_jump, "a default from the context does not tick the box")
                self.assert_jump_refused(wizard.action_apply, 1, 5000)
        self.assertEqual(lot.name, "K-1-001")


@tagged("post_install", "-at_install")
class TestDirectCreateKeepsFields(ManagedSerialCase):
    """Direct creation with a request key: the other fields are kept."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.make_product("700645")

    def test_other_fields_reach_the_record(self):
        # A field as another module would add it.
        self.env["ir.model.fields"].create({
            "name": "x_om_test_asset", "model_id": self.env["ir.model"]._get_id("stock.lot"),
            "field_description": "Asset", "ttype": "char", "state": "manual"})
        self.addCleanup(self.registry.reset_changes)
        self.product.lot_properties_definition = [
            {"name": "colour", "type": "char", "string": "Colour"}]
        partner = self.env["res.partner"].create({"name": "Follower"})
        keyed = self.Lot.with_user(self.user_a).with_context(om_managed_serial_request_key="form-7")
        lot = keyed.create({
            "product_id": self.product.id,
            "ref": "INT-7",
            "note": "<p>from the form</p>",
            "x_om_test_asset": "A-17",
            "lot_properties": {"colour": "red"},
            "message_partner_ids": [Command.link(partner.id)],
        })
        self.assertEqual(lot.name, "700645-001")
        self.assertEqual(lot.ref, "INT-7")
        self.assertIn("from the form", lot.note)
        self.assertEqual(lot.x_om_test_asset, "A-17")
        self.assertEqual(dict(lot.lot_properties), {"colour": "red"})
        self.assertIn(partner, lot.sudo().message_partner_ids)

    def test_several_records_keep_their_own_fields(self):
        other = self.make_product("700646")
        plain = self.make_product("PLAIN-D", managed=False)
        keyed = self.Lot.with_user(self.user_a).with_context(om_managed_serial_request_key="form-8")
        lots = keyed.create([
            {"product_id": other.id, "ref": "second"},
            {"product_id": plain.id, "name": "typed", "ref": "plain"},
            {"product_id": self.product.id, "ref": "first"},
        ])
        self.assertEqual(lots.mapped("name"), ["700646-001", "typed", "700645-001"])
        self.assertEqual(lots.mapped("ref"), ["second", "plain", "first"])

    def test_managed_fields_of_the_request_change_nothing(self):
        """What the module sets cannot be set by the request."""
        keyed = self.Lot.with_user(self.serial_admin).with_context(om_managed_serial_request_key="form-9")
        # The company of the request is who asks; the record of a shared
        # product stays shared (9.2).
        lot = keyed.create({"product_id": self.product.id, "company_id": self.company_b.id, "ref": "R"})
        self.assertEqual(lot.name, "700645-001")
        self.assertFalse(lot.company_id)
        self.assertEqual(lot.om_number, 1)
        self.assertEqual(lot.product_id, self.product)
        request = lot.sudo().om_request_id
        self.assertEqual(request.key, "create:form-9")
        for vals in ({"name": "700645-777"}, {"om_number": 777}, {"om_request_id": request.id}):
            with self.assertRaises(UserError):
                self.Lot.with_user(self.serial_admin).with_context(
                    om_managed_serial_request_key="form-10").create(dict(vals, product_id=self.product.id))
        self.assertEqual(self.counter(self.product).last_number, 1)
        # The other fields pass through the ordinary write with its guards:
        # a value that the write refuses refuses the whole request.
        with self.assertRaises(Exception):
            self.Lot.with_user(self.serial_admin).with_context(
                om_managed_serial_request_key="form-11").create(
                    {"product_id": self.product.id, "x_no_such_field": 1})
        self.assertEqual(self.counter(self.product).last_number, 1)


@tagged("post_install", "-at_install")
class TestKnownLimitDirectQuant(ManagedSerialCase):
    """A known limit, written down as a test (not a guard of this module).

    Plain Odoo 18 lets every user of the Inventory "User" group write the
    quantity of a ``stock.quant`` through the API, outside the inventory
    mode and without a stock move. Such a write passes no path of this
    module: the shared state of the number does not see it. If a later
    version closes this way, this test fails and the README must change.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.make_product("700645")

    def test_who_can_write_a_quantity_directly(self):
        lot = self.receive(self.user_a, self.company_a, self.product, 1)
        state = self.env["om.managed.serial.state"].sudo().search([("lot_id", "=", lot.id)])
        self.assertEqual(state.quantity, 1)
        quant = self.env["stock.quant"].search(
            [("lot_id", "=", lot.id), ("location_id.usage", "=", "internal")])
        # Not an Inventory user: refused by the access rights of Odoo.
        outsider = self.env["res.users"].with_context(no_reset_password=True).create({
            "name": "om_outsider", "login": "om_outsider", "email": "om_outsider@example.com",
            "company_id": self.company_a.id, "company_ids": [Command.set(self.company_a.ids)],
            "groups_id": [Command.set([self.env.ref("base.group_user").id])]})
        with self.assertRaises(AccessError):
            quant.with_user(outsider).write({"quantity": 0})
        # An ordinary Inventory user of another company adds a second unit
        # of the same number without any operation.
        second = self.env["stock.quant"].with_user(self.user_b).with_context(
            allowed_company_ids=self.company_b.ids).create({
                "product_id": self.product.id, "lot_id": lot.id, "quantity": 1,
                "location_id": self.warehouse(self.company_b).lot_stock_id.id})
        self.assertEqual(self.stock_of(lot), 2, "plain Odoo accepted it")
        state.invalidate_recordset()
        self.assertEqual(state.quantity, 1, "the state of the number did not see it")
        # And an ordinary Inventory user changes a quantity in place.
        second.with_user(self.user_b).write({"quantity": 0})
        quant.with_user(self.user_a).write({"quantity": 0})
        self.assertEqual(self.stock_of(lot), 0)
        state.invalidate_recordset()
        self.assertEqual(state.quantity, 1)
        self.assertFalse(self.env["stock.move.line"].sudo().search_count(
            [("lot_id", "=", lot.id), ("location_id.usage", "=", "internal")]), "no move was made")
