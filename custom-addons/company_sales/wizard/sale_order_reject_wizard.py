from odoo import fields, models
from odoo.exceptions import UserError

class SaleOrderRejectWizard (models.TransientModel):
    _name="sale.order.reject.wizard"
    _description = "Fenêtre de saisie du motif de refus d'un devis"
    order_id = fields.Many2one('sale.order',ondelete='cascade',required=True)
    reason = fields.Text(string="Motif du refus")


    #une méthode qui permet au directeur de rejeter un devis
    def action_confirm_rejection (self):
        self.ensure_one()

        if not (self.reason or "").strip():
            raise UserError(
                "Le motif est obligatoire."
            )
            
         
        if not self.env.user.has_group("company_sales.group_sales_director"):
            raise UserError(
                "Seul un directeur peut refuser un devis."
                )

        if self.order_id.approval_state != "pending":
            raise UserError(
                "Seuls les devis en attente de validation peuvent être refusés."
                )


        # Modification de  l'état du devis en rejected
        self.order_id.approval_state = 'rejected'

        #on écrit un message dans le chatter pour notifier au commercial le refus 
        #le chatter va conserver le motif du refus
        #nous plublions le motif dans le chatter grace à la fonction message_post
        self.order_id.message_post(
            body=f"Devis refusé. Motif : {self.reason.strip()} "
        )

        # on ferme le wizard après avoir écrit le motif  dans le chatter
        return {"type" :  "ir.actions.act_window_close"}


    