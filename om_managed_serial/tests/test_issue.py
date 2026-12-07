import psycopg2

from odoo.exceptions import AccessError, UserError
from odoo.tests import tagged
from odoo.tools import mute_logger

from ..models.tools import trusted
from .common import ManagedSerialCase


@tagged("post_install", "-at_install")
class TestIssue(ManagedSerialCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.make_product("700645")

    def issue(self, qty, key, user=None, product=None, company=None):
        user = user or self.user_a
        return self.Counter.with_user(user).issue_serials(
            (product or self.product).id, qty, key, (company or user.company_id).id)

    def test_format_and_sequence(self):
        """11.1 (core part): numbers come in a row, padded to three digits."""
        names = [row["name"] for row in self.issue(5, "k1")]
        self.assertEqual(names, ["700645-00%d" % n for n in range(1, 6)])
        self.assertEqual(self.counter(self.product).last_number, 5)
        lots = self.Lot.sudo().search([("product_id", "=", self.product.id)])
        self.assertEqual(sorted(lots.mapped("om_number")), [1, 2, 3, 4, 5])
        self.assertFalse(lots.company_id, "shared product: serials have no company (9.2)")

    def test_same_request_twice(self):
        """11.3: the same request returns the same records, no new numbers."""
        first = self.issue(3, "retry-key")
        second = self.issue(3, "retry-key")
        self.assertEqual(first, second)
        self.assertEqual(self.counter(self.product).last_number, 3)
        self.assertEqual(self.Lot.sudo().search_count([("product_id", "=", self.product.id)]), 3)
        with self.assertRaises(UserError):
            self.issue(2, "retry-key")
        other = self.make_product("700646")
        with self.assertRaises(UserError):
            self.issue(3, "retry-key", product=other)
        with self.assertRaises(UserError):
            self.issue(3, "retry-key", user=self.serial_admin, company=self.company_b)
        self.assertEqual(self.counter(self.product).last_number, 3)

    def test_past_999(self):
        """11.4: after 999 the numbering goes on with four digits."""
        self.set_counter(self.product, 998)
        names = [row["name"] for row in self.issue(4, "k")]
        self.assertEqual(names, ["700645-999", "700645-1000", "700645-1001", "700645-1002"])

    def test_limit(self):
        """11.15: the limit stops issuing; nothing is reset, nothing half-done."""
        self.set_counter(self.product, 99998)
        with self.assertRaises(UserError):
            self.issue(2, "two")
        self.assertEqual(self.counter(self.product).last_number, 99998)
        self.assertEqual(self.issue(1, "one")[0]["name"], "700645-99999")
        with self.assertRaises(UserError) as error:
            self.issue(1, "next")
        self.assertIn("99999", str(error.exception))
        self.assertEqual(self.counter(self.product).last_number, 99999)

    def test_limit_via_document(self):
        """11.15 through an operation: two units over the limit, nothing issued.

        The error is caught by hand, not by ``assertRaises``: Odoo's
        ``assertRaises`` rolls back to a savepoint of its own and would hide
        a first unit that was issued before the second one failed. Here the
        transaction simply goes on, as it would for a caller that catches
        the error, and the request must have left nothing behind."""
        self.set_counter(self.product, 99998)
        picking = self.picking(self.user_a, self.company_a, self.product, 2)
        refused = False
        try:
            self.dialog_generate(picking, 2)
        except UserError as error:
            refused = True
            self.assertIn("99999", str(error))
        self.assertTrue(refused)
        self.env.invalidate_all()
        self.assertEqual(self.counter(self.product).last_number, 99998)
        self.assertFalse(self.Lot.sudo().search([("product_id", "=", self.product.id)]))
        self.assertFalse(self.env["om.managed.serial.request"].sudo().search(
            [("product_id", "=", self.product.id)]))
        # The same through the public function: one request for two units.
        refused = False
        try:
            self.issue(2, "two-at-once")
        except UserError:
            refused = True
        self.assertTrue(refused)
        self.env.invalidate_all()
        self.assertEqual(self.counter(self.product).last_number, 99998)
        self.assertFalse(self.Lot.sudo().search([("product_id", "=", self.product.id)]))
        # One unit still fits.
        self.assertEqual(
            [line["lot_name"] for line in self.dialog_generate(picking, 1)], ["700645-99999"])

    def test_conflict_stops_issue(self):
        """11.11: a record with the next name, created around the checks."""
        self.issue(1, "a")
        rogue = self.bypass_lot(self.product, "700645-002")
        with self.assertRaises(UserError) as error:
            self.issue(1, "b")
        self.assertIn("reconcile", str(error.exception).lower())
        self.assertEqual(self.counter(self.product).last_number, 1)
        # The administrator reconciles: the record is adopted, issuing resumes.
        self.counter(self.product).with_user(self.serial_admin).action_reconcile()
        self.assertEqual(rogue.om_number, 2)
        self.assertEqual(self.issue(1, "b")[0]["name"], "700645-003")

    def test_rights(self):
        """Step 1 of the function: operation, product, company."""
        internal = self.env["res.users"].with_context(no_reset_password=True).create({
            "name": "no stock", "login": "om_nostock",
            "groups_id": [(6, 0, [self.env.ref("base.group_user").id])]})
        with self.assertRaises(AccessError):
            self.issue(1, "x", user=internal)
        with self.assertRaises(AccessError):
            self.issue(1, "y", user=self.user_a, company=self.company_b)
        plain = self.make_product("PLAIN-1", managed=False)
        with self.assertRaises(UserError):
            self.issue(1, "z", product=plain)
        for bad in (0, -1, 1.5, True, "2"):
            with self.assertRaises(UserError):
                self.issue(bad, "q-%s" % bad)
        with self.assertRaises(UserError):
            self.issue(1, "")
        self.assertEqual(self.counter(self.product).last_number, 0)

    def test_company_bound_product(self):
        """9.2: a product bound to a company gives serials of that company."""
        product = self.make_product("B-ONLY", company=self.company_b)
        row = self.issue(1, "b1", user=self.user_b, product=product)[0]
        self.assertEqual(self.Lot.sudo().browse(row["id"]).company_id, self.company_b)

    def test_prefix_with_dash(self):
        """4.3: the number is read only after the whole prefix."""
        product = self.make_product("AB-12", managed=False)
        self.bypass_lot(product, "AB-12-007")
        self.bypass_lot(product, "AB-12")
        product.with_user(self.serial_admin).action_enable_managed_serial()
        self.assertEqual(self.counter(product).last_number, 7)
        self.assertEqual(self.issue(1, "d", product=product)[0]["name"], "AB-12-008")

    def test_storage_guarantees(self):
        """Uniqueness lives in the database, not only in the code."""
        self.env.cr.execute(
            "SELECT indexname FROM pg_indexes WHERE tablename = 'stock_lot' AND indexdef LIKE 'CREATE UNIQUE%'")
        indexes = {row[0] for row in self.env.cr.fetchall()}
        self.assertLessEqual(
            {"stock_lot_om_product_number_uniq", "stock_lot_om_name_uniq"}, indexes)
        row = self.issue(1, "u")[0]
        lot = self.Lot.sudo().browse(row["id"])
        other = self.make_product("OTHER-9", managed=False)
        self.env.flush_all()
        duplicates = [
            ("INSERT INTO stock_lot (name, product_id, om_number) VALUES ('other', %s, 1)", [self.product.id]),
            ("INSERT INTO om_managed_serial_counter (product_id, prefix, last_number) VALUES (%s, 'zzz', 0)",
             [self.product.id]),
            ("INSERT INTO om_managed_serial_counter (product_id, prefix, last_number) VALUES (%s, '700645', 0)",
             [other.id]),
            ("INSERT INTO om_managed_serial_request (key, product_id, quantity, company_id) "
             "VALUES ('rpc:u', %s, 1, %s)", [self.product.id, self.company_a.id]),
            ("INSERT INTO om_managed_serial_state (lot_id) VALUES (%s)", [lot.id]),
        ]
        for query, params in duplicates:
            with self.assertRaises(psycopg2.IntegrityError), mute_logger("odoo.sql_db"), self.cr.savepoint():
                self.env.cr.execute(query, params)

    def test_no_bypass_by_client_flag(self):
        """7.5: nothing a client can put into the context lifts the checks."""
        for value in (True, 1, "1", "token", {}, []):
            Lot = self.Lot.with_user(self.user_a).with_context(om_managed_serial_token=value)
            with self.assertRaises(UserError):
                Lot.create({"name": "700645-001", "product_id": self.product.id})
            with self.assertRaises(UserError):
                self.Counter.with_user(self.serial_admin).with_context(
                    om_managed_serial_token=value).create(
                        {"product_id": self.product.id, "prefix": "x"})
        # The server-side token itself does work (this is what the module uses).
        lot = trusted(self.Lot.sudo()).create({"name": "anything", "product_id": self.product.id})
        self.assertTrue(lot)

    def test_direct_create_needs_key(self):
        """Path "direct creation": empty name plus a request key."""
        Lot = self.Lot.with_user(self.user_a)
        with self.assertRaises(UserError):
            Lot.create({"product_id": self.product.id, "name": "700645-001"})
        with self.assertRaises(UserError):
            Lot.create({"product_id": self.product.id, "name": "0000123"})
        with self.assertRaises(UserError):
            Lot.create({"product_id": self.product.id})
        keyed = Lot.with_context(om_managed_serial_request_key="form-1")
        # A key does not make a typed name acceptable.
        with self.assertRaises(UserError):
            keyed.create({"product_id": self.product.id, "name": "700645-050"})
        self.assertEqual(self.counter(self.product).last_number, 0)
        lot = keyed.create({"product_id": self.product.id})
        self.assertEqual(lot.name, "700645-001")
        self.assertEqual(keyed.create({"product_id": self.product.id}), lot)
        self.assertEqual(self.counter(self.product).last_number, 1)
