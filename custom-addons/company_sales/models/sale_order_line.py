from odoo import models
from odoo.exceptions import UserError


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    # Méthode qui permet de vértifier si le user modifie les lignes du devis
    # alors que l'état du devis est en pending ou approved 

    def write(self,vals):
        for line in self:
            #Chaque ligne possède un champ order_id qui référence le devis auquel elle appartient.
            order = line.order_id

            if order.approval_state in ("pending","approved"):
                raise UserError(
                    "Impossible de modifier les lignes d'un devis "
                    "en attente de validation ou déjà approuvé."
                )

        # Si aucune règle ne bloque la modification,
        # laisser Odoo effectuer son traitement normal.

        return super().write(vals)