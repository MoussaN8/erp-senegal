from odoo import fields, models

class SaleOrder (models.Model):
    _inherit = "sale.order"

    approval_state=fields.Selection(
        [
            ("not_required","Pas de validation requise"),
            ("pending", "En attente de validation"),
            ("approved", "Approuvé"),
            ("rejected", "Refusé"),
        ],string="État de validation"
    )

    #méthode qui permet de savoir si on a dépassé ou non le seuil d'approbatio
    #ici threshold = seuil
    def action_submit_approval(self):
        #je récupére le paramètre (le seuil) dans ce modèle ir.config.parameter
        threshold = self.env["ir.config_parameter"].get_param(
            "company_sales.approval_threshold"
        )

        if threshold:
            #get_param renvoie une chaine je convertis le seuil (threshold) en int
            threshold = int(threshold)

        # vue que self est un recorset je fais une boucle dessus puis je vérifie un seuil a été défini (threshold)
        for order in self:
            if not threshold:
                order.approval_state = "not_required" # pas besoin d'approbation dans ce cas
                continue
            
            if order.amount_total > threshold:
                order.approval_state = "pending"
            else:
                order.approval_state = "not_required"
