from odoo import api, models
from odoo.exceptions import UserError


class SaleOrderApprovalDashboard(models.Model):
    _inherit = "sale.order"

    @api.model
    def get_approval_dashboard_stats(self):
        # Seul le directeur peut consulter ces statistiques
        if not self.env.user.has_group(
            "company_sales.group_sales_director"
        ):
            raise UserError(
                "Seul le directeur peut consulter ces statistiques."
            )

        # Domaine : devis en attente de validation
        domain = [
            ("approval_state", "=", "pending"),
        ]

        # Nombre de devis en attente
        pending_count = self.search_count(domain)

        # Somme des montants des devis en attente
        result = self.read_group(
            domain,
            ["amount_total:sum"],
            [],
        )

        pending_amount = result[0].get("amount_total", 0) if result else 0

        return {
            "pending_count": pending_count,
            "pending_amount": pending_amount,
        }