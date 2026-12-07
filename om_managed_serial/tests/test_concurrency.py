"""Real concurrency: separate database cursors in separate threads.

These tests cannot run inside the usual rolled-back test transaction: the
sessions must see each other's committed data. They therefore commit their
own test records (a product "OMTEST-..." with its operations, two users and,
only if the database has a single company, a second company) and delete
them again at the end.

The retry of a transaction after a serialization failure is done by Odoo's
own ``odoo.service.model.retrying`` - the function the server uses for
every RPC call - not by a loop written for the test.
"""
import logging
import threading
import time
import uuid
from functools import partial

from odoo import SUPERUSER_ID, api
from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.modules.registry import Registry
from odoo.service.model import retrying
from odoo.tests import tagged
from odoo.tests.common import BaseCase, get_db_name
from odoo.tools import mute_logger

_logger = logging.getLogger(__name__)


@tagged("post_install", "-at_install")
class TestConcurrency(BaseCase):

    def setUp(self):
        super().setUp()
        self.registry = Registry(get_db_name())
        # While "odoo-bin --stop-after-init" runs tests, its main thread holds
        # the global registry lock, and any other thread that looks the
        # registry up (Odoo's retry does) would wait for it forever. Odoo's
        # own browser tests swap the lock for the same reason
        # (Registry.enter_test_mode); so do we, for the duration of a test.
        saved_lock = Registry._lock
        Registry._lock = threading.RLock()
        self.addCleanup(setattr, Registry, "_lock", saved_lock)
        self.code = "OMTEST-%s" % uuid.uuid4().hex[:8].upper()
        self.user_ids = []
        self.picking_ids = []
        self.addCleanup(self._cleanup)
        with self.registry.cursor() as cr:
            env = api.Environment(cr, SUPERUSER_ID, {})
            companies = env["res.company"].search([], order="id", limit=2)
            if len(companies) < 2:
                companies |= env["res.company"].create({"name": "OM Serial Test Company"})
            self.company_ids = companies.ids
            groups = [env.ref(xmlid).id for xmlid in (
                "base.group_user", "stock.group_stock_user", "stock.group_production_lot")]
            for index, company in enumerate(companies):
                user = env["res.users"].with_context(no_reset_password=True).create({
                    "name": "%s user %s" % (self.code, index),
                    "login": "%s-%s" % (self.code.lower(), index),
                    "company_id": company.id,
                    "company_ids": [Command.set(company.ids)],
                    "groups_id": [Command.set(groups)],
                })
                self.user_ids.append(user.id)
            product = env["product.product"].create({
                "name": "Concurrency test %s" % self.code, "default_code": self.code,
                "is_storable": True, "tracking": "serial"})
            product.action_enable_managed_serial()
            self.product_id = product.id

    # -- plumbing ----------------------------------------------------------
    def session(self, index):
        """(cursor, environment) of the ordinary user of company ``index``."""
        cr = self.registry.cursor()
        env = api.Environment(cr, self.user_ids[index], {"allowed_company_ids": [self.company_ids[index]]})
        return cr, env

    def in_thread(self, index, func, results, attempts=None, start=None):
        """Run ``func(env)`` like the server runs an RPC call: own cursor,
        Odoo's standard retry, commit at the end."""
        cr, env = self.session(index)

        def target():
            try:
                with cr:
                    def call():
                        if attempts is not None:
                            attempts.append(index)
                        return func(env)
                    if start is not None:
                        start.wait(10)
                    results[index] = ("ok", retrying(call, env))
            except Exception as error:  # noqa: BLE001 - reported to the test
                results[index] = ("error", error)
        thread = threading.Thread(target=target, name="om-serial-session-%s" % index)
        thread.start()
        return thread

    def read(self, func):
        with self.registry.cursor() as cr:
            return func(api.Environment(cr, SUPERUSER_ID, {}))

    def issue(self, key, env):
        return env["om.managed.serial.counter"].issue_serials(self.product_id, 3, key)

    def _cleanup(self):
        with self.registry.cursor() as cr:
            product = [self.product_id] if getattr(self, "product_id", None) else []
            try:
                with cr.savepoint():
                    if product:
                        cr.execute("SELECT id FROM stock_lot WHERE product_id IN %s", [tuple(product)])
                        lots = tuple(row[0] for row in cr.fetchall()) or (0,)
                        cr.execute("SELECT product_tmpl_id FROM product_product WHERE id IN %s", [tuple(product)])
                        templates = tuple(row[0] for row in cr.fetchall()) or (0,)
                        pickings = tuple(self.picking_ids) or (0,)
                        # With stock_account installed every stock move of the
                        # test product has a valuation layer that points at it.
                        cr.execute("SELECT to_regclass('stock_valuation_layer')")
                        if cr.fetchone()[0]:
                            cr.execute(
                                "DELETE FROM stock_valuation_layer WHERE product_id IN %s", [tuple(product)])
                        for query, params in (
                            ("DELETE FROM stock_move_line WHERE product_id IN %s", [tuple(product)]),
                            ("DELETE FROM stock_move WHERE product_id IN %s", [tuple(product)]),
                            ("DELETE FROM stock_picking WHERE id IN %s", [pickings]),
                            ("DELETE FROM stock_quant WHERE product_id IN %s", [tuple(product)]),
                            ("DELETE FROM om_managed_serial_state WHERE lot_id IN %s", [lots]),
                            ("DELETE FROM stock_lot WHERE id IN %s", [lots]),
                            ("DELETE FROM om_managed_serial_request WHERE product_id IN %s", [tuple(product)]),
                            ("DELETE FROM om_managed_serial_counter WHERE product_id IN %s", [tuple(product)]),
                            ("DELETE FROM mail_message WHERE (model = 'product.product' AND res_id IN %s) "
                             "OR (model = 'stock.lot' AND res_id IN %s) "
                             "OR (model = 'stock.picking' AND res_id IN %s) "
                             "OR (model = 'product.template' AND res_id IN %s)",
                             [tuple(product), lots, pickings, templates]),
                            ("DELETE FROM mail_followers WHERE (res_model = 'product.product' AND res_id IN %s) "
                             "OR (res_model = 'stock.lot' AND res_id IN %s) "
                             "OR (res_model = 'stock.picking' AND res_id IN %s) "
                             "OR (res_model = 'product.template' AND res_id IN %s)",
                             [tuple(product), lots, pickings, templates]),
                            ("DELETE FROM product_product WHERE id IN %s", [tuple(product)]),
                            ("DELETE FROM product_template WHERE id IN %s", [templates]),
                        ):
                            cr.execute(query, params)
                    if self.user_ids:
                        cr.execute("SELECT partner_id FROM res_users WHERE id IN %s", [tuple(self.user_ids)])
                        partners = tuple(row[0] for row in cr.fetchall())
                        cr.execute("DELETE FROM res_users WHERE id IN %s", [tuple(self.user_ids)])
                        cr.execute("DELETE FROM res_partner WHERE id IN %s", [partners])
            except Exception:  # noqa: BLE001 - leftovers are named and harmless
                _logger.warning(
                    "Concurrency test records %s could not be deleted; archiving them instead.",
                    self.code, exc_info=True)
                if product:
                    cr.execute("UPDATE product_product SET active = false WHERE id IN %s", [tuple(product)])
                if self.user_ids:
                    cr.execute("UPDATE res_users SET active = false WHERE id IN %s", [tuple(self.user_ids)])
        self.registry.clear_all_caches()

    def names(self):
        return self.read(lambda env: sorted(env["stock.lot"].search(
            [("product_id", "=", self.product_id)]).mapped("name")))

    # -- 11.2 --------------------------------------------------------------
    @mute_logger("odoo.sql_db", "odoo.service.model")
    def test_second_session_waits_then_retries(self):
        """11.2, step by step: the second session waits on the counter lock,
        gets a serialization failure when the first commits, is retried by
        Odoo and ends without an error."""
        cr, env = self.session(0)
        try:
            first = self.issue("conc-first-%s" % self.code, env)     # lock held, not committed
            results, attempts = {}, []
            thread = self.in_thread(
                1, partial(self.issue, "conc-second-%s" % self.code), results, attempts)
            time.sleep(1.5)
            self.assertTrue(thread.is_alive(), "the second session must wait on the counter lock")
            self.assertEqual(attempts, [1])
            cr.commit()
        finally:
            cr.close()
        thread.join(60)
        self.assertFalse(thread.is_alive())
        status, second = results[1]
        self.assertEqual(status, "ok", second)
        self.assertGreaterEqual(len(attempts), 2, "the transaction was repeated by Odoo's retry")
        expected = ["%s-%03d" % (self.code, number) for number in range(1, 7)]
        self.assertEqual([row["name"] for row in first] + [row["name"] for row in second], expected)
        self.assertEqual(self.names(), expected)

    @mute_logger("odoo.sql_db", "odoo.service.model")
    def test_free_running_sessions(self):
        """11.2: sessions of two companies issue 3 numbers each at the same
        moment: all numbers different, in a row, no error for anyone."""
        results, start = {}, threading.Event()
        threads = []
        outcomes = []
        for round_number in range(2):
            results = {}
            threads = [
                self.in_thread(index, partial(self.issue, "free-%s-%s-%s" % (self.code, round_number, index)),
                               results, start=start)
                for index in (0, 1)
            ]
            start.set()
            for thread in threads:
                thread.join(120)
                self.assertFalse(thread.is_alive())
            outcomes.append(results)
        issued = []
        for results in outcomes:
            for index in (0, 1):
                status, rows = results[index]
                self.assertEqual(status, "ok", rows)
                self.assertEqual(len(rows), 3)
                numbers = [int(row["name"].rsplit("-", 1)[1]) for row in rows]
                self.assertEqual(numbers, list(range(numbers[0], numbers[0] + 3)), "each batch is a row")
                issued += numbers
        self.assertEqual(sorted(issued), list(range(1, 13)))
        counter = self.read(lambda env: env["om.managed.serial.counter"].search(
            [("product_id", "=", self.product_id)]).last_number)
        self.assertEqual(counter, 12)

    @mute_logger("odoo.sql_db", "odoo.service.model")
    def test_same_key_from_two_sessions(self):
        """11.3 under concurrency, step by step: the same request arrives a
        second time while the first is saved but not yet committed. The
        second session cannot see the first request, goes on to the counter
        and waits there; after the commit it is repeated by Odoo and gets the
        same three numbers. Only three exist."""
        key = "same-%s" % self.code
        # Both sessions belong to the same user and company: it is one request.
        self.user_ids.append(self.user_ids[0])
        self.company_ids.append(self.company_ids[0])
        try:
            cr, env = self.session(0)
            try:
                first = self.issue(key, env)                  # saved, not committed
                results, attempts = {}, []
                thread = self.in_thread(2, partial(self.issue, key), results, attempts)
                time.sleep(1.5)
                self.assertTrue(thread.is_alive(), "the sessions overlap: the repeated request waits")
                self.assertEqual(attempts, [2])
                cr.commit()
            finally:
                cr.close()
            thread.join(60)
            self.assertFalse(thread.is_alive())
        finally:
            self.user_ids.pop()
            self.company_ids.pop()
        status, second = results[2]
        self.assertEqual(status, "ok", second)
        self.assertGreaterEqual(len(attempts), 2, "the repeated request was run again after the commit")
        self.assertEqual(first, second)
        self.assertEqual(len(self.names()), 3)
        counter = self.read(lambda env: env["om.managed.serial.counter"].search(
            [("product_id", "=", self.product_id)]).last_number)
        self.assertEqual(counter, 3)

    # -- 11.13 -------------------------------------------------------------
    def _prepare_receipts(self):
        """One issued number and a ready receipt of it in each company."""
        def prepare(env):
            lot = env["om.managed.serial.counter"].with_user(self.user_ids[0])._issue(
                env["product.product"].browse(self.product_id), 1,
                env["res.company"].browse(self.company_ids[0]), "thing-%s" % self.code)
            supplier = env.ref("stock.stock_location_suppliers")
            pickings = []
            for index in (0, 1):
                company = env["res.company"].browse(self.company_ids[index])
                warehouse = env["stock.warehouse"].search([("company_id", "=", company.id)], limit=1)
                picking = env["stock.picking"].with_user(self.user_ids[index]).with_context(
                    allowed_company_ids=company.ids).create({
                        "picking_type_id": warehouse.in_type_id.id,
                        "location_id": supplier.id,
                        "location_dest_id": warehouse.lot_stock_id.id,
                        "move_ids": [Command.create({
                            "name": self.code, "product_id": self.product_id, "product_uom_qty": 1,
                            "product_uom": lot.product_id.uom_id.id,
                            "location_id": supplier.id, "location_dest_id": warehouse.lot_stock_id.id,
                        })],
                    })
                picking.action_confirm()
                picking.move_ids.move_line_ids.unlink()
                picking.move_ids.write({"move_line_ids": [Command.create({
                    "product_id": self.product_id, "product_uom_id": lot.product_id.uom_id.id,
                    "picking_id": picking.id, "lot_id": lot.id, "quantity": 1,
                    "location_id": supplier.id, "location_dest_id": warehouse.lot_stock_id.id})]})
                picking.move_ids.picked = True
                pickings.append(picking.id)
            return lot.id, pickings
        lot_id, pickings = self.read(prepare)
        self.picking_ids += pickings
        return lot_id, pickings

    def _stock(self, lot_id):
        def total(env):
            env.cr.execute(
                "SELECT COALESCE(SUM(q.quantity), 0) FROM stock_quant q "
                "JOIN stock_location l ON l.id = q.location_id "
                "WHERE q.lot_id = %s AND l.usage IN ('internal', 'transit')", [lot_id])
            return env.cr.fetchone()[0]
        return self.read(total)

    def _states(self, pickings):
        return self.read(lambda env: env["stock.picking"].browse(pickings).mapped("state"))

    @staticmethod
    def _validate(picking_id, env):
        env["stock.picking"].browse(picking_id).button_validate()
        return True

    @mute_logger("odoo.sql_db", "odoo.service.model")
    def test_two_companies_receive_step_by_step(self):
        """11.13, step by step: the second receipt waits on the state row of
        the number and is retried after the first commits. In the repeated
        transaction the first receipt is visible, so the refusal comes from
        rule 9.4 (no move out to continue). That it is the state row which
        makes the second session wait and start again is what this test
        shows; the mutation check proves the row is needed (without its
        update both receipts go through)."""
        lot_id, pickings = self._prepare_receipts()
        cr, env = self.session(0)
        try:
            self._validate(pickings[0], env)                      # state row locked, not committed
            results, attempts = {}, []
            thread = self.in_thread(1, partial(self._validate, pickings[1]), results, attempts)
            time.sleep(1.5)
            self.assertTrue(thread.is_alive(), "the second receipt must wait on the state row")
            cr.commit()
        finally:
            cr.close()
        thread.join(60)
        self.assertFalse(thread.is_alive())
        status, error = results[1]
        self.assertEqual(status, "error")
        self.assertIsInstance(error, UserError)
        self.assertIn("administrator", str(error))
        self.assertIn("does not continue a confirmed move out", str(error))
        self.assertGreaterEqual(len(attempts), 2, "the transaction was repeated by Odoo's retry")
        self.assertEqual(self._states(pickings)[0], "done")
        self.assertNotEqual(self._states(pickings)[1], "done")
        self.assertEqual(self._stock(lot_id), 1)

    @mute_logger("odoo.sql_db", "odoo.service.model")
    def test_two_companies_receive_at_once(self):
        """11.13: two users receive the same thing into two companies at the
        same moment: exactly one receipt goes through."""
        lot_id, pickings = self._prepare_receipts()
        results, start = {}, threading.Event()
        threads = [
            self.in_thread(index, partial(self._validate, pickings[index]), results, start=start)
            for index in (0, 1)
        ]
        start.set()
        for thread in threads:
            thread.join(120)
            self.assertFalse(thread.is_alive())
        statuses = sorted(results[index][0] for index in (0, 1))
        self.assertEqual(statuses, ["error", "ok"], results)
        refused = next(value for status, value in results.values() if status == "error")
        self.assertIsInstance(refused, UserError)
        self.assertEqual(sorted(state == "done" for state in self._states(pickings)), [False, True])
        self.assertEqual(self._stock(lot_id), 1)
