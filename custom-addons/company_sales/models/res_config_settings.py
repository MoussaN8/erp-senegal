from odoo import fields, models

#res.config.settings : ce n’est pas une table métier classique, mais une interface de configuration temporaire 
#qui permet à l’utilisateur de modifier des paramètres de l’entreprise.
class ResConfigSettings (models.TransientModel):
    _inherit = "res.config.settings"

    #config_parameter va nous permettre de récupérer et de modifier la variable de configuration approval_threshold
    # il va faire automatiquement le lien entre l'interface et la base de donnée 
    seuil_validation =  fields.Integer(
        string = "Seuil de validation des devis ",
        config_parameter = "company_sales.approval_threshold"
    )



