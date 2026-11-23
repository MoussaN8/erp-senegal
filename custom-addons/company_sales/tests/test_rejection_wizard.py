
from odoo.tests.common import TransactionCase, new_test_user
from odoo.exceptions import UserError


class TestSaleOrderRejectionWizard(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.director = new_test_user(
            cls.env,
            login="test_rejection_director",
            groups="base.group_user,company_sales.group_sales_director",
        )

        cls.commercial = new_test_user(
            cls.env,
            login="test_rejection_commercial",
            groups="base.group_user,company_sales.group_sales_confirm",
        )

        cls.partner = cls.env["res.partner"].create({
            "name": "Client test refus",
        })

        cls.order = cls.env["sale.order"].create({
            "partner_id": cls.partner.id,
        })

        cls.order.approval_state = "pending"

    def create_wizard(self, reason):
        return self.env["sale.order.reject.wizard"].create({
            "order_id": self.order.id,
            "reason": reason,
        })

    def test_rejection_requires_reason(self):
        """Le motif du refus est obligatoire."""

        wizard = self.create_wizard("   ")

        with self.assertRaises(UserError):
            wizard.with_user(self.director).action_confirm_rejection()

    def test_commercial_cannot_reject_order(self):
        """Un commercial ne peut pas refuser un devis."""

        wizard = self.create_wizard("Budget insuffisant")

        with self.assertRaises(UserError):
            wizard.with_user(self.commercial).action_confirm_rejection()

    def test_director_can_reject_order(self):
        """Un directeur peut refuser un devis en attente."""

        wizard = self.create_wizard("Budget insuffisant")

        result = wizard.with_user(
            self.director
        ).action_confirm_rejection()

        self.assertEqual(self.order.approval_state, "rejected")
        self.assertEqual(
            result["type"],
            "ir.actions.act_window_close",
        )

    def test_rejection_posts_reason_in_chatter(self):
        """Le motif du refus doit être publié dans le chatter."""

        reason = "Budget insuffisant"
        wizard = self.create_wizard(reason)

        wizard.with_user(self.director).action_confirm_rejection()

        messages = self.order.message_ids.filtered(
            lambda message: reason in (message.body or "")
        )

        self.assertTrue(messages)
