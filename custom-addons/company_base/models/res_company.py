from odoo import models, fields


class ResCompany (models.Model):
    _inherit = 'res.company'
    ninea = fields.Char(string="NINEA") #Numéro d'Identification National des Entreprises et des Associations
