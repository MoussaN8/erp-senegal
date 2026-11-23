from odoo.tests.common import TransactionCase, new_test_user
from odoo.exceptions import UserError


class TestSaleOrderApproval(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        # Création d'un commercial autorisé à soumettre les devis.
        cls.commercial = new_test_user(
            cls.env,
            login="test_commercial",
            groups="base.group_user,company_sales.group_sales_confirm",
        )

        # Création d'un directeur.
        cls.director = new_test_user(
            cls.env,
            login="test_director",
            groups="base.group_user,company_sales.group_sales_director",
        )

        # Création d'un client et d'un produit de test.
        cls.partner = cls.env["res.partner"].create({
            "name": "Client de test",
        })

        cls.product = cls.env["product.product"].create({
            "name": "Produit de test",
            "list_price": 500000,
        })

        # Définition du seuil de validation.
        cls.env["ir.config_parameter"].sudo().set_param(
            "company_sales.approval_threshold",
            "1000000",
        )

        # Configuration du directeur.
        cls.env["ir.config_parameter"].sudo().set_param(
            "company_sales.directeur_validation",
            str(cls.director.id),
        )

    def create_order(self, amount):
        """Créer un devis avec le montant demandé."""

        return self.env["sale.order"].create({
            "partner_id": self.partner.id,
            "order_line": [
                (0, 0, {
                    "product_id": self.product.id,
                    "product_uom_qty": 1,
                    "price_unit": amount,
                })
            ],
        })

    def test_order_below_threshold_does_not_require_approval(self):
        """Un devis inférieur au seuil ne nécessite pas d'approbation."""

        order = self.create_order(500000)

        order.with_user(self.commercial).action_submit_approval()

        self.assertEqual(order.approval_state, "not_required")

    def test_order_above_threshold_requires_approval(self):
        """Un devis supérieur au seuil doit être approuvé."""

        order = self.create_order(2000000)

        order.with_user(self.commercial).action_submit_approval()

        self.assertEqual(order.approval_state, "pending")

    def test_commercial_cannot_approve_order(self):
        """Un commercial ne peut pas approuver un devis."""

        order = self.create_order(2000000)
        order.approval_state = "pending"

        with self.assertRaises(UserError):
            order.with_user(self.commercial).action_approve()

    def test_director_can_approve_order(self):
        """Un directeur peut approuver un devis en attente."""

        order = self.create_order(2000000)
        order.approval_state = "pending"

        order.with_user(self.director).action_approve()

        self.assertEqual(order.approval_state, "approved")
