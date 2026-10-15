from odoo import fields, models
from odoo.exceptions import UserError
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

    #nous allons protéger les modifications des champs commerciaux sensibles lorsque le devis est en attente ou approuvé.
    def write(self,vals):
        # Champs commerciaux qui ne doivent pas être modifiés
        # pendant la validation ou après l'approbation
        protected_fields = {
            "partner_id",
            "order_line",
            "payment_term_id",
            "validity_date",
            "pricelist_id"
        }

        # Vérifier si la modification concerne un champ protégé.
        if protected_fields.intersection(vals):
            for order in self:
                if order.approval_state in ("pending","approved"):
                    raise UserError(
                        "Impossible de modifier les informations commerciales "
                        "d'un devis en attente de validation ou déjà approuvé."
                    )
        # Si la modification est autorisée, poursuivre le traitement standard.
        return super().write(vals)





    #méthode qui permet de savoir si on a dépassé ou non le seuil d'approbation ici threshold = seuil
    def action_submit_approval(self):
        # Vérification si le user a le droit de soumettre aux devis
        if not self.env.user.has_group("company_sales.group_sales_confirm"):
            raise UserError("Seuls les commerciaux autorisés peuvent soumettre un devis.")

        # Accède aux modéles des paramètres systémes avec les droits de l'administrateur systéme
        # Pour pouvoir lire les configurations globales
        config = self.env["ir.config_parameter"].sudo()

        #je récupére le paramètre (le seuil) dans ce modèle ir.config.parameter
        threshold_value = config.get_param(
            "company_sales.approval_threshold"
        )

        
        #get_param renvoie une chaine on alors convertis le seuil (threshold) en int
        threshold = int(threshold_value) if threshold_value else 0

        # Récupérer le directeur configuré l'id en premier
        director_value = config.get_param(
            "company_sales.directeur_validation"
        )

        #Récupérer l'utilisateur correspondant à cet identifiant
        director = self.env["res.users"].browse(
            int(director_value)
        ).exists() if director_value else self.env["res.users"]



        # Récupérer les informations nécessaires aux activités.
        #Récupérer d'abord le type d'activité ici un todo
        activity_type = self.env.ref("mail.mail_activity_data_todo")
        
        #Récupérer l'id du model pour indentifier le modéle auquel le devis appartient 
        model_id = self.env["ir.model"]._get_id("sale.order")

        for order in self:
            # Vérifier que le devis peut être soumis
            if order.state not in ("draft","sent"):
                raise UserError(
                    "Seuls les devis à l'état brouillon ou envoyé "
                    "peuvent être soumis à validation."
                )

            # Si le montant ne dépasse pas le seuil, aucune validation.
            if order.amount_total <= threshold:
                order.write({"approval_state": "not_required"})
                continue


            #Vérifier que le directeur a été configuré
            if not  director:
                raise UserError(
                    "Aucun directeur de validation n'est configuré. "
                    "Veuillez le sélectionner dans les paramètres des ventes."
                )

            #Vérifier que le directeur appartient au bon groupe.
            if not director.has_group("company_sales.group_sales_director"):
                raise UserError(
                    "L'utilisateur configuré pour la validation "
                    "n'appartient pas au groupe Directeur."
                )

            # Passer le devis en attente de validation.
            order.write({"approval_state": "pending"})

            #rechercher si y a déja une activité  en cours lié à ce devis
            existing_activity = self.env["mail.activity"].search([
                ("res_model_id", "=", model_id),
                ("res_id","=",order.id),
                ("user_id","=",director.id),
                ("activity_type_id","=",activity_type.id),
                ("summary","=","Validation d'un devis"),
            ], limit=1)

            #Créer une activité uniquement si elle n'existe pas déjà.
            if not existing_activity:
                self.env["mail.activity"].create({
                    "res_model_id" : model_id,
                    "res_id" : order.id,
                    "user_id": director.id,
                    "activity_type_id" : activity_type.id,
                    "summary" :  "Validation d'un devis",
                    "note":(
                        "Un devis nécessite votre validation. "
                        "Veuillez examiner son montant et son contenu."
                    ),
                    "date_deadline": fields.Date.context_today(order),
                })


       


    # ajout d'un bouton qui permet au directeur d'approuver ou non un devis
    def action_approve(self):
        # on vérifie d'abord si le user actuel est bien le directeur
        if not self.env.user.has_group("company_sales.group_sales_director"):
            raise UserError(
                "Seul un directeur peut approuver un devis. "
            )
            
       



        for order in self:
            if order.approval_state != "pending":
                raise UserError(
                    "Seuls les devis en attente de validation "
                    "peuvent être approuvés. "
                )

            order.approval_state = "approved"


    # le directeur ne doit pas voir le bouton confirmer et le commercial ne doit
    # voir le bouton que si le devis est approuvé par le directeur ou si ça ne dépasse pa le seuil
    # on surcharge donc la méthode confirm de odoo
    def action_confirm(self):
        if (
            not self.env.user.has_group("company_sales.group_sales_user")
            or self.env.user.has_group("company_sales.group_sales_director")
        ):
            raise UserError(
                "Seul un commercial peut confirmer un devis."
            )

        #je récupère le seuil définis
        threshold = self.env['ir.config_parameter'].sudo().get_param(
            "company_sales.approval_threshold"
        )

        threshold = int(threshold) if threshold else 0
        for order in self:
            if order.amount_total > threshold:
                if order.approval_state != "approved":
                    raise UserError(
                        "Ce devis dépasse le seuil de validation. "
                        "Il doit être approuvé par un directeur avant "
                        "d'être confirmé."
                    )
        return super().action_confirm()


        #méthode qui permet au directeur  d'ouvrir un wizard depuis le formulaire du devis
    def action_open_rejection_wizard (self):
        # la méthode ne doit travailler que sur un seul enregsitrement
        self.ensure_one()

        # on vérifie si le user connecté appartient au groupe DG
        if not self.env.user.has_group("company_sales.group_sales_director"):
            raise UserError("Seul un directeur peut refuser un devis.")

            
        if self.approval_state != 'pending':
            raise UserError(
                "Seuls les devis en attente de validation peuvent être refusés."
            )
    
        # on doit mainenant ouvrir le wizard (un popup)
        return {
                'type' : 'ir.actions.act_window',
                'name' :  'refuser le devis',
                'res_model' : 'sale.order.reject.wizard',
                'view_mode' : 'form',
                "view_id":self.env.ref(
                    "company_sales.view_sale_order_reject_wizard_form"
                ).id,
                'target' : 'new',
                "context":{
                    "default_order_id" : self.id,
                }
            }
    