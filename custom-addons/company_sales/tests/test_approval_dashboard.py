
from odoo.tests.common import TransactionCase, new_test_user
from odoo.exceptions import UserError


class TestSaleOrderApprovalDashboard(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        # Création du directeur.
        cls.director = new_test_user(
            cls.env,
            login="test_dashboard_director",
            groups="base.group_user,company_sales.group_sales_director",
        )

        # Création du commercial.
        cls.commercial = new_test_user(
            cls.env,
            login="test_dashboard_commercial",
            groups="base.group_user,company_sales.group_sales_confirm",
        )

        # Création du client.
        cls.partner = cls.env["res.partner"].create({
            "name": "Client dashboard test",
        })

        # Création du produit.
        cls.product = cls.env["product.product"].create({
            "name": "Produit dashboard test",
            "list_price": 500000,
        })

    def create_pending_orders(self):
        """Créer deux devis en attente de validation."""

        order_1 = self.env["sale.order"].create({
            "partner_id": self.partner.id,
            "user_id": self.director.id,
            "approval_state": "pending",
            "order_line": [
                (0, 0, {
                    "product_id": self.product.id,
                    "product_uom_qty": 1,
                    "price_unit": 500000,
                })
            ],
        })

        order_2 = self.env["sale.order"].create({
            "partner_id": self.partner.id,
            "user_id": self.director.id,
            "approval_state": "pending",
            "order_line": [
                (0, 0, {
                    "product_id": self.product.id,
                    "product_uom_qty": 1,
                    "price_unit": 1500000,
                })
            ],
        })

        return order_1, order_2

    def test_director_can_access_dashboard(self):
        """Le directeur peut consulter les statistiques."""

        stats = self.env["sale.order"].with_user(
            self.director
        ).get_approval_dashboard_stats()

        self.assertIn("pending_count", stats)
        self.assertIn("pending_amount", stats)

    def test_dashboard_pending_count_is_correct(self):
        """Le nombre de devis en attente doit être correct."""

        director_orders = self.env["sale.order"].with_user(
            self.director
        )

        initial_stats = director_orders.get_approval_dashboard_stats()

        self.create_pending_orders()

        final_stats = director_orders.get_approval_dashboard_stats()

        self.assertEqual(
            final_stats["pending_count"],
            initial_stats["pending_count"] + 2,
        )

    def test_dashboard_pending_amount_is_correct(self):
        """Le montant total des devis en attente doit être correct."""

        director_orders = self.env["sale.order"].with_user(
            self.director
        )

        initial_stats = director_orders.get_approval_dashboard_stats()

        order_1, order_2 = self.create_pending_orders()

        final_stats = director_orders.get_approval_dashboard_stats()

        expected_amount = (
            initial_stats["pending_amount"]
            + order_1.amount_total
            + order_2.amount_total
        )

        self.assertAlmostEqual(
            final_stats["pending_amount"],
            expected_amount,
            places=2,
        )

    def test_commercial_cannot_access_dashboard(self):
        """Un commercial ne peut pas consulter les statistiques."""

        with self.assertRaises(UserError):
            self.env["sale.order"].with_user(
                self.commercial
            ).get_approval_dashboard_stats()
