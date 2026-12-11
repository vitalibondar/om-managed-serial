from odoo.tests import TransactionCase, tagged

from odoo.addons.om_managed_serial.tests.i18n_check import translation_problems


@tagged("post_install", "-at_install")
class TestTranslations(TransactionCase):

    def test_translations_are_complete(self):
        self.assertEqual(translation_problems(self.env, "om_managed_serial_mrp"), [])
