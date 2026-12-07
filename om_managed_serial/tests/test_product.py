from odoo.exceptions import AccessError, UserError
from odoo.tests import tagged

from .common import ManagedSerialCase


@tagged("post_install", "-at_install")
class TestProduct(ManagedSerialCase):

    def enable(self, product, user=None):
        return product.with_user(user or self.serial_admin).action_enable_managed_serial()

    def issue(self, product, key, qty=1):
        return self.Counter.with_user(self.user_a).issue_serials(product.id, qty, key)

    # -- section 3: enabling ---------------------------------------------
    def test_enable_conditions(self):
        """3.2: every condition of enabling refuses on its own."""
        no_tracking = self.make_product("C-1", managed=False, tracking="none")
        by_lot = self.make_product("C-2", managed=False, tracking="lot")
        no_code = self.make_product(False, managed=False, name="No code")
        spaces = self.make_product(" C-3 ", managed=False)
        twin = self.make_product("C-4", managed=False)
        archived = self.make_product("C-4", managed=False, name="Archived twin")
        archived.active = False
        for product in (no_tracking, by_lot, no_code, spaces, twin):
            with self.assertRaises(UserError):
                self.enable(product)
            self.assertFalse(product.managed_serial)
            self.assertFalse(self.counter(product))

    def test_enable_needs_admin_group(self):
        product = self.make_product("C-5", managed=False)
        for user in (self.user_a, self.manager_a):
            with self.assertRaises(AccessError):
                self.enable(product, user)
        self.enable(product)
        self.assertTrue(product.managed_serial)
        self.assertEqual(product.managed_serial_prefix, "C-5")

    def test_enable_with_existing_numbers(self):
        """11.10: numbers -001..-017 and two old ones: counter 17, old ones stay."""
        product = self.make_product("700700", managed=False)
        Lot = self.Lot.with_user(self.user_a)
        for number in range(1, 18):
            Lot.create({"name": "700700-%03d" % number, "product_id": product.id})
        old = Lot.create({"name": "OLD 00017", "product_id": product.id})
        old |= Lot.create({"name": "OLD 00018", "product_id": product.id})
        self.enable(product)
        self.assertEqual(self.counter(product).last_number, 17)
        self.assertEqual(old.mapped("om_number"), [0, 0])
        self.assertEqual(old.mapped("name"), ["OLD 00017", "OLD 00018"])
        adopted = self.Lot.sudo().search([("product_id", "=", product.id), ("om_number", ">", 0)])
        self.assertEqual(sorted(adopted.mapped("om_number")), list(range(1, 18)))
        self.assertEqual(self.issue(product, "next")[0]["name"], "700700-018")

    def test_enable_lists_bad_numbers(self):
        """3.2: duplicates and non-canonical names are shown, nothing is enabled."""
        product = self.make_product("700701", managed=False)
        self.bypass_lot(product, "700701-005", company=self.company_a)
        self.bypass_lot(product, "700701-005", company=self.company_b)
        for name in ("700701-0999", "700701-000", "700701- 007", " 700701-008"):
            self.bypass_lot(product, name)
        self.bypass_lot(product, "SN-FACTORY-1")
        with self.assertRaises(UserError) as error:
            self.enable(product)
        text = str(error.exception)
        for name in ("700701-005", "700701-0999", "700701-000", "700701- 007", " 700701-008"):
            self.assertIn(name, text)
        self.assertNotIn("SN-FACTORY-1", text)
        self.assertFalse(product.managed_serial)

    def test_two_products_same_prefix(self):
        """The prefix is unique among all products, removed ones included."""
        first = self.make_product("P-77")
        first.with_user(self.serial_admin)._disable_managed_serial("sold out")
        first.sudo().write({"default_code": "P-77-OLD"})
        second = self.make_product("P-77", managed=False)
        with self.assertRaises(UserError):
            self.enable(second)
        # ...and the first one comes back only with its own prefix.
        with self.assertRaises(UserError):
            self.enable(first)
        first.sudo().write({"default_code": "P-77"})
        second.sudo().write({"default_code": "P-78"})
        self.enable(first)
        self.assertEqual(first.managed_serial_prefix, "P-77")

    # -- 3.4, 11.9: locked while managed ---------------------------------
    def test_locked_fields(self):
        """11.9: reference (variant and template), flag, tracking, via API too."""
        product = self.make_product("L-1")
        template = product.product_tmpl_id
        for user in (self.manager_a, self.serial_admin):
            variant = product.with_user(user)
            with self.assertRaises(UserError):
                variant.write({"default_code": "L-2"})
            with self.assertRaises(UserError):
                template.with_user(user).write({"default_code": "L-2"})
            with self.assertRaises(UserError):
                variant.write({"managed_serial": False})
            with self.assertRaises(UserError):
                variant.write({"managed_serial_prefix": "L-9"})
            with self.assertRaises(UserError):
                template.with_user(user).write({"tracking": "lot"})
            with self.assertRaises(UserError):
                variant.write({"tracking": "none"})
        with self.assertRaises(UserError):
            self.env["product.product"].with_user(self.manager_a).create(
                {"name": "x", "default_code": "L-3", "managed_serial": True})
        product.invalidate_recordset()
        self.assertEqual(product.default_code, "L-1")
        self.assertTrue(product.managed_serial)
        self.assertEqual(product.tracking, "serial")
        # Unrelated edits still work; saving the same reference is not a change.
        product.with_user(self.manager_a).write({"name": "Renamed", "default_code": "L-1"})
        template.with_user(self.manager_a).write({"tracking": "serial"})

    def test_import_cannot_change_reference(self):
        """11.9 by import: the file tries to change the reference of a managed product."""
        product = self.make_product("L-10")
        self.env["ir.model.data"].create({
            "module": "__test__", "name": "managed_l10", "model": "product.product", "res_id": product.id})
        result = self.env["product.product"].with_user(self.manager_a).load(
            ["id", "default_code"], [["__test__.managed_l10", "L-IMPORT"]])
        self.assertTrue(any(message["type"] == "error" for message in result["messages"]))
        product.invalidate_recordset()
        self.assertEqual(product.default_code, "L-10")

    def test_company_locked_after_issue(self):
        """3.4: the company of the product is frozen once numbers exist."""
        product = self.make_product("L-20")
        product.sudo().write({"company_id": self.company_a.id})
        product.sudo().write({"company_id": False})
        self.issue(product, "one")
        with self.assertRaises(UserError):
            product.sudo().product_tmpl_id.write({"company_id": self.company_a.id})
        with self.assertRaises(UserError):
            product.sudo().write({"company_id": self.company_a.id})

    def test_cannot_delete_product_with_prefix(self):
        product = self.make_product("L-30")
        with self.assertRaises(UserError):
            product.sudo().unlink()

    # -- 3.5: removing ----------------------------------------------------
    def test_remove_and_enable_again(self):
        """3.5: reason required, prefix and counter stay, counter never goes back."""
        product = self.make_product("R-1")
        self.issue(product, "a", 3)
        admin_product = product.with_user(self.serial_admin)
        with self.assertRaises(UserError):
            admin_product._disable_managed_serial("  ")
        with self.assertRaises(AccessError):
            product.with_user(self.manager_a)._disable_managed_serial("because")
        admin_product._disable_managed_serial("wrong product chosen")
        self.assertFalse(product.managed_serial)
        self.assertEqual(product.managed_serial_prefix, "R-1")
        self.assertEqual(self.counter(product).last_number, 3)
        self.assertTrue(any("wrong product chosen" in (body or "") for body in product.message_ids.mapped("body")))
        # 3.6: an unmanaged product works as plain Odoo again.
        manual = self.Lot.with_user(self.user_a).create({"name": "R-1-009", "product_id": product.id})
        self.Lot.with_user(self.user_a).create({"name": "FREE", "product_id": product.id}).unlink()
        self.enable(product)
        self.assertEqual(self.counter(product).last_number, 9, "larger of stored (3) and found (9)")
        self.assertEqual(manual.om_number, 9)

    def test_enable_again_keeps_stored_counter(self):
        product = self.make_product("R-2")
        self.set_counter(product, 40)
        product.with_user(self.serial_admin)._disable_managed_serial("pause")
        self.enable(product)
        self.assertEqual(self.counter(product).last_number, 40)

    def test_wizard(self):
        """The dialog used by the buttons does the same as the methods."""
        product = self.make_product("W-1")
        Wizard = self.env["om.managed.serial.reason"].with_user(self.serial_admin)
        Wizard.create({"action": "reconcile", "product_id": product.id, "new_value": 12}).action_apply()
        self.assertEqual(self.counter(product).last_number, 12)
        with self.assertRaises(UserError):
            Wizard.create({"action": "reconcile", "product_id": product.id, "new_value": 5}).action_apply()
        Wizard.create({"action": "disable", "product_id": product.id, "reason": "test"}).action_apply()
        self.assertFalse(product.managed_serial)
        with self.assertRaises(AccessError):
            self.env["om.managed.serial.reason"].with_user(self.manager_a).create(
                {"action": "reconcile", "product_id": product.id})

    # -- counter ----------------------------------------------------------
    def test_counter_only_grows(self):
        """3.3, 7.3: the start value can be raised by hand, never lowered."""
        product = self.make_product("G-1")
        counter = self.counter(product)
        self.set_counter(product, 25)
        self.assertEqual(counter.last_number, 25)
        with self.assertRaises(UserError):
            counter.with_user(self.serial_admin).action_reconcile(10)
        with self.assertRaises(UserError):
            counter.with_user(self.serial_admin).action_reconcile(100000)
        with self.assertRaises(AccessError):
            counter.with_user(self.manager_a).action_reconcile(30)
        for user in (self.manager_a, self.serial_admin):
            for call in (lambda: counter.with_user(user).write({"last_number": 1}),
                         lambda: counter.with_user(user).unlink()):
                try:
                    with self.cr.savepoint():
                        call()
                except (UserError, AccessError):
                    continue
                self.fail("the counter must not be editable")
        with self.assertRaises(UserError):
            counter.sudo().write({"last_number": 1})
        with self.assertRaises(UserError):
            counter.sudo().unlink()
        self.assertEqual(counter.last_number, 25)
        self.assertEqual(self.issue(product, "n")[0]["name"], "G-1-026")

    # -- section 7: issued numbers ----------------------------------------
    def test_issued_number_is_frozen(self):
        """11.9, 7.1-7.2: no edit, copy, delete; service fields closed to the API."""
        product = self.make_product("F-1")
        other = self.make_product("F-2")
        plain = self.make_product("F-3", managed=False)
        lot = self.Lot.sudo().browse(self.issue(product, "a")[0]["id"])
        old = self.bypass_lot(product, "OLD 00018")
        for user in (self.user_a, self.manager_a, self.serial_admin):
            for record in (lot.with_user(user), old.with_user(user)):
                for vals in ({"name": "F-1-777"}, {"product_id": other.id}, {"product_id": plain.id},
                             {"company_id": self.company_a.id}, {"om_number": 5}, {"om_request_id": False}):
                    with self.subTest(user=user.login, lot=record.name, vals=vals), self.assertRaises(UserError):
                        record.write(vals)
                with self.assertRaises(UserError):
                    record.copy()
                with self.assertRaises(UserError):
                    record.unlink()
        self.assertEqual((lot.name, lot.om_number, lot.product_id), ("F-1-001", 1, product))
        # Other fields stay editable; saving unchanged values is not an edit.
        lot.with_user(self.user_a).write({"ref": "shelf 3", "name": "F-1-001", "product_id": product.id})
        # A serial of a plain product cannot be moved onto a managed product,
        # and cannot be given a managed number.
        free = self.Lot.with_user(self.user_a).create({"name": "F-1-002", "product_id": plain.id})
        with self.assertRaises(UserError):
            free.write({"product_id": product.id})
        with self.assertRaises(UserError):
            free.write({"om_number": 2})
        with self.assertRaises(UserError):
            self.Lot.with_user(self.user_a).create({"name": "x", "product_id": plain.id, "om_number": 2})

    def test_correction(self):
        """7.4, 8.3: administrator action with a reason, logged, counter never lowered."""
        product = self.make_product("K-1")
        rows = self.issue(product, "a", 3)
        lot = self.Lot.sudo().browse(rows[2]["id"])
        old = self.bypass_lot(product, "001-OLD")
        as_admin = lot.with_user(self.serial_admin)
        with self.assertRaises(AccessError):
            lot.with_user(self.manager_a)._om_correct_name("K-1-010", "typo")
        with self.assertRaises(UserError):
            as_admin._om_correct_name("K-1-010", "")
        with self.assertRaises(UserError):
            as_admin._om_correct_name("K-1-002", "taken")
        with self.assertRaises(UserError):
            as_admin._om_correct_name("K-1-0010", "not canonical")
        with self.assertRaises(UserError):
            as_admin._om_correct_name("K-1-000", "not canonical")
        # An issued number moves to a higher one: the counter follows up, the old name is retired.
        as_admin._om_correct_name("K-1-010", "label printed as 010")
        self.assertEqual((lot.name, lot.om_number), ("K-1-010", 10))
        self.assertEqual(self.counter(product).last_number, 10)
        self.assertTrue(any("K-1-003" in (body or "") and "K-1-010" in (body or "")
                            for body in lot.message_ids.mapped("body")))
        # The withdrawn name can never be given again, by correction or by issue.
        with self.assertRaises(UserError):
            old.with_user(self.serial_admin)._om_correct_name("K-1-003", "reuse")
        self.assertEqual(self.issue(product, "b")[0]["name"], "K-1-011")
        # An old number is matched by a person to a free canonical one below the counter.
        old.with_user(self.serial_admin)._om_correct_name("K-1-005", "label says 005")
        self.assertEqual((old.name, old.om_number), ("K-1-005", 5))
        self.assertEqual(self.counter(product).last_number, 11, "never lowered")
        self.assertTrue(self.env["om.managed.serial.state"].sudo().search([("lot_id", "=", old.id)]))
        # Wizard path.
        self.env["om.managed.serial.reason"].with_user(self.serial_admin).create({
            "action": "correct", "lot_id": old.id, "new_name": "K-1-006", "reason": "second look",
        }).action_apply()
        self.assertEqual(old.name, "K-1-006")

    def test_make_shared(self):
        """9.5: a company-bound old record becomes shared only by the administrator."""
        product = self.make_product("S-1", managed=False)
        lot = self.bypass_lot(product, "S-1-001", company=self.company_a)
        self.enable(product)
        with self.assertRaises(AccessError):
            lot.with_user(self.manager_a)._om_make_shared("why")
        with self.assertRaises(UserError):
            lot.with_user(self.serial_admin)._om_make_shared("")
        picking = self.move_with_lot(self.user_a, self.company_a, product, lot, "incoming")
        with self.assertRaises(UserError):
            lot.with_user(self.serial_admin)._om_make_shared("open operation")
        picking.button_validate()
        lot.with_user(self.serial_admin)._om_make_shared("moves to another company")
        self.assertFalse(lot.company_id)
        with self.assertRaises(UserError):
            lot.with_user(self.serial_admin)._om_make_shared("again")
