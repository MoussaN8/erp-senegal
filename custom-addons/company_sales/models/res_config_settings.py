from odoo import fields, models

#res.config.settings : ce n’est pas une table métier classique, mais une interface de configuration temporaire 
#qui permet à l’utilisateur de modifier des paramètres d'odoo.
class ResConfigSettings (models.TransientModel):
    _inherit = "res.config.settings"

    #config_parameter va nous permettre de récupérer et de modifier la variable de configuration approval_threshold
    # il va faire automatiquement le lien entre l'interface et la base de donnée
    # Seuil à partir duquel un devis nécessite une approbation. 
    seuil_validation =  fields.Integer(
        string = "Seuil de validation des devis ",
        config_parameter = "company_sales.approval_threshold"
    )

    # Utilisateur chargé de valider les devis concernés.
    directeur_validation = fields.Many2one(
        "res.users",
        string="Directeur chargé de la validation",
        config_parameter ="company_sales.directeur_validation",
    )



