from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.tests import Form, tagged

from .common import ManagedSerialCase
from .i18n_check import translation_problems

# Language -> (a heading of the help page, the name of the Odoo button it
# points to, the menu entry), as the user of that language sees them.
PAGE = {
    "pl_PL": ("Co to robi", "Generuj numery serii/partii", "Numeracja zarządzana: jak to działa"),
    "uk_UA": ("Що це робить", "Створити серійні/партійні номери", "Керована нумерація: як це працює"),
    "ru_RU": ("Что это делает", "Сгенерировать серийные номера/партии", "Управляемая нумерация: как это работает"),
}
HEADINGS = ("What it does", "Make a product managed (administrator)", "Get a number in a receipt",
            "Get a number in manufacturing", "Things in stock without a number", "When Odoo refuses",
            "For the administrator")


@tagged("post_install", "-at_install")
class TestHelpPage(ManagedSerialCase):
    """The "How It Works" page opens from the menu, for the people who need it,
    in their language."""

    def load_language(self, lang):
        self.env["res.lang"]._activate_lang(lang)
        self.env["ir.module.module"]._load_module_terms(["om_managed_serial"], [lang], overwrite=True)

    def page(self, user, lang=None):
        Help = self.env["om.managed.serial.help"].with_user(user)
        if lang:
            Help = Help.with_context(lang=lang)
        return Help.get_views([(False, "form")])["views"]["form"]["arch"]

    def test_menu_opens_the_page(self):
        menu = self.env.ref("om_managed_serial.menu_om_managed_serial_help")
        action = self.env.ref("om_managed_serial.action_om_managed_serial_help")
        self.assertEqual(menu.parent_id, self.env.ref("stock.menu_stock_config_settings"))
        self.assertEqual(menu.action, action)
        self.assertEqual((action.res_model, action.view_mode, action.target),
                         ("om.managed.serial.help", "form", "new"))
        self.assertEqual(action.view_id, self.env.ref("om_managed_serial.view_om_managed_serial_help_form"))
        # Inventory -> Configuration is the menu of stock managers.
        visible = self.env["ir.ui.menu"].with_user(self.manager_a)._visible_menu_ids()
        self.assertIn(menu.id, visible)

    def test_page_loads(self):
        for user in (self.user_a, self.manager_a, self.serial_admin):
            arch = self.page(user)
            for heading in HEADINGS:
                self.assertIn(heading, arch)
            # What the web client does when the menu is clicked: a new record
            # of the page model in its form view.
            Form(self.env["om.managed.serial.help"].with_user(user))

    def test_page_is_translated(self):
        for lang, (heading, button, menu_name) in PAGE.items():
            self.load_language(lang)
            arch = self.page(self.manager_a, lang)
            self.assertIn(heading, arch, lang)
            self.assertIn(button, arch, lang)
            self.assertNotIn("What it does", arch, lang)
            menu = self.env.ref("om_managed_serial.menu_om_managed_serial_help").with_context(lang=lang)
            self.assertEqual(menu.name, menu_name)
            # Field help and button tooltips are translated too.
            field = self.env["product.product"].with_context(lang=lang).fields_get(["managed_serial"])
            self.assertNotIn("accepts no other new number", field["managed_serial"]["help"], lang)
            form = self.env["product.product"].with_context(lang=lang).get_views(
                [(False, "form")])["views"]["form"]["arch"]
            self.assertNotIn("Existing numbers of this form are adopted", form, lang)

    def test_refusal_in_each_language(self):
        """The refusal a user sees most often, with the button to press."""
        product = self.make_product("700645")
        for lang, (heading, button, menu_name) in PAGE.items():
            self.env["res.lang"]._activate_lang(lang)
            with self.assertRaises(UserError) as error:
                self.Lot.with_user(self.user_a).with_context(lang=lang).create(
                    {"name": "700645-001", "product_id": product.id})
            text = str(error.exception)
            self.assertIn(button, text, lang)
            self.assertIn("700645", text, lang)

    def test_translations_are_complete(self):
        self.assertEqual(translation_problems(self.env, "om_managed_serial"), [])


@tagged("post_install", "-at_install")
class TestHelpSteps(ManagedSerialCase):
    """The steps the help page gives for things in stock without a number work."""

    def test_things_without_a_number(self):
        product = self.make_product("700647")
        stock = self.warehouse(self.company_a).lot_stock_id
        Quant = self.env["stock.quant"]
        # Units that were in stock before the product became managed.
        Quant._update_available_quantity(product, stock, 2)
        quant = Quant.search([("product_id", "=", product.id), ("location_id", "=", stock.id)])
        self.assertEqual((quant.quantity, quant.lot_id.id), (2, False))

        def count_down(user):
            record = quant.with_user(user).with_context(inventory_mode=True)
            record.inventory_quantity = 0
            record.action_apply_inventory()

        # Without "Serial Recount" the count is refused.
        with self.assertRaises(UserError):
            count_down(self.manager_a)
        # 1. The administrator gives one person the group.
        self.manager_a.groups_id = [Command.link(self.recount_group.id)]
        # 2. That person counts the units down.
        count_down(self.manager_a)
        self.assertEqual(quant.quantity, 0)
        # 3. A receipt of the same quantity with generated numbers.
        lots = self.receive(self.manager_a, self.company_a, product, 2)
        self.assertEqual(sorted(lots.mapped("name")), ["700647-001", "700647-002"])
        for lot in lots:
            self.assertEqual(self.stock_of(lot), 1)
        # 4. The group is taken away again.
        self.manager_a.groups_id = [Command.unlink(self.recount_group.id)]
        self.assertFalse(self.recount_group.users)
        no_serial = Quant.search([("product_id", "=", product.id), ("lot_id", "=", False),
                                  ("location_id", "=", stock.id)])
        self.assertFalse(sum(no_serial.mapped("quantity")))
