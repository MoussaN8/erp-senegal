{
    "name": "Company Sales",
    "version": "1.0.0",
    "summary": "Personnalisation des devis et des commandes",
    "description": """
        Module de base de personnalisation des devis et des commandes
        pour SEN-TECH SERVICES.
    """,
    "category": "Sales",
    "author": "Moussa Ndiaye",
    "license": "LGPL-3",
    "depends": [
        'sale',
        'mail',
        'company_base',
    ],
    "data": [
        'security/company_sales_security.xml',
        'security/ir.model.access.csv',
        'views/res_config_settings_views.xml',
        'views/sale_order_reject_wizard_views.xml',
        'views/sale_order_views.xml'
    ],
    "installable": True,
    "application": False,
}