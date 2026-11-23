# Company Sales – SEN-TECH SERVICES

## 1. Présentation

Le module **Company Sales** est un module complémentaire d'Odoo 18 destiné à personnaliser la gestion des devis et des commandes commerciales.

Il introduit un système de validation hiérarchique des devis en fonction d'un seuil financier configurable.

Lorsqu'un devis dépasse le seuil défini, il doit être soumis à l'approbation d'un directeur avant de pouvoir être confirmé.

## 2. Fonctionnalités principales

Le module propose les fonctionnalités suivantes :

- Configuration du seuil de validation des devis.
- Désignation du directeur chargé de la validation.
- Soumission des devis à validation.
- Création automatique d'une activité pour informer le directeur.
- Approbation ou refus des devis par le directeur.
- Saisie obligatoire d'un motif en cas de refus.
- Conservation du motif de refus dans le chatter.
- Protection de certaines informations commerciales pendant la validation.
- Suivi des devis en attente.
- Tableau de bord avec indicateurs de validation.

## 3. Groupes et permissions

Le module définit trois groupes :

| Groupe | Permissions principales |
|---|---|
| Commercial | Groupe commercial de base |
| Commercial - Gestion des devis | Soumettre les devis à validation et confirmer les devis autorisés |
| Directeur | Consulter les validations, approuver ou refuser les devis |

Le directeur hérite du groupe commercial de base. Cependant, le code du module lui interdit explicitement de confirmer les devis.

## 4. Processus de validation

Le fonctionnement repose sur le montant total du devis et le seuil configuré.

### Cas 1 : devis inférieur ou égal au seuil

1. Le commercial soumet le devis.
2. Odoo compare son montant au seuil.
3. L'état de validation devient `not_required`.
4. Le devis peut être confirmé par un commercial autorisé.

### Cas 2 : devis supérieur au seuil

1. Le commercial soumet le devis.
2. Odoo vérifie qu'un directeur est configuré et appartient au groupe Directeur.
3. L'état du devis devient `pending`.
4. Une activité est créée pour informer le directeur.
5. Le directeur examine le devis.
6. Il peut approuver ou refuser le devis.

En cas d'approbation, l'état devient `approved`.

En cas de refus, le directeur doit saisir un motif. L'état devient `rejected` et le motif est enregistré dans le chatter.

## 5. États de validation

Le champ `approval_state` permet de suivre le statut de validation d'un devis.

| Valeur technique | Libellé |
|---|---|
| `not_required` | Pas de validation requise |
| `pending` | En attente de validation |
| `approved` | Approuvé |
| `rejected` | Refusé |

## 6. Configuration

La configuration est accessible depuis les paramètres des ventes.

Deux paramètres sont disponibles :

- **Seuil de validation des devis** : montant à partir duquel une approbation devient obligatoire.
- **Directeur chargé de la validation** : utilisateur responsable de l'approbation des devis concernés.

Le seuil et le directeur sont enregistrés à l'aide des paramètres système d'Odoo (`ir.config_parameter`).

Le directeur configuré doit appartenir au groupe Directeur.

## 7. Suivi des validations et tableau de bord

Le module ajoute un menu **Suivi des validations** destiné au directeur.

Cette interface permet notamment de :

- Consulter les devis en attente de validation.
- Rechercher un devis par référence ou par client.
- Filtrer les devis par date.
- Filtrer les devis selon leur montant.

Un tableau de bord affiche deux indicateurs :

- Le nombre de devis en attente.
- Le montant total des devis en attente.

Les statistiques sont récupérées depuis le modèle `sale.order`.

## 8. Protection des informations commerciales

Pendant qu'un devis est en attente de validation ou déjà approuvé, certaines informations commerciales sont protégées contre la modification :

- Client (`partner_id`)
- Lignes de commande (`order_line`)
- Conditions de paiement (`payment_term_id`)
- Date de validité (`validity_date`)
- Liste de prix (`pricelist_id`)

Cette protection est implémentée dans la surcharge de la méthode `write()` du modèle `sale.order`.

## 9. Dépendances

Le module dépend des modules suivants :

| Module | Rôle |
|---|---|
| `sale` | Gestion des devis et des commandes |
| `mail` | Activités et chatter |
| `company_base` | Module complémentaire interne |

Le module est développé pour Odoo 18.

## 10. Installation

### Prérequis

- Odoo 18
- PostgreSQL
- Module `company_base` installé
- Répertoire `custom-addons` déclaré dans le chemin des addons Odoo

### Installation depuis l'interface Odoo

1. Copier le dossier `company_sales` dans le répertoire des addons personnalisés.
2. Redémarrer Odoo si nécessaire.
3. Activer le mode développeur.
4. Mettre à jour la liste des applications.
5. Rechercher `Company Sales`.
6. Installer le module.

### Mise à jour avec Docker Compose

Depuis la racine du projet :

```bash
docker compose exec odoo odoo \
  -d erp_senegal \
  -u company_sales \
  --stop-after-init \
  --http-port=8070
```

Cette commande met à jour le module dans la base `erp_senegal`.

## 11. Tests automatisés

Le module contient des tests automatisés basés sur `TransactionCase` d'Odoo.

Les fichiers de tests sont organisés comme suit :

```text
company_sales/
└── tests/
    ├── __init__.py
    ├── test_sale_order.py
    ├── test_rejection_wizard.py
    └── test_approval_dashboard.py
```

### Fonctionnalités testées

**test_sale_order.py**
- Un devis inférieur au seuil ne nécessite pas d'approbation.
- Un devis supérieur au seuil nécessite une approbation.
- Un commercial ne peut pas approuver un devis.
- Un directeur peut approuver un devis.

**test_rejection_wizard.py**
- Le motif de refus est obligatoire.
- Un commercial ne peut pas refuser un devis.
- Un directeur peut refuser un devis.
- Le motif est enregistré dans le chatter.

**test_approval_dashboard.py**
- Le directeur peut consulter le tableau de bord.
- Le nombre de devis en attente est correct.
- Le montant total des devis en attente est correct.
- Un commercial ne peut pas consulter les statistiques.

### Exécution des tests

Depuis la racine du projet :

```bash
docker compose exec odoo odoo \
  -d erp_senegal \
  -u company_sales \
  --test-enable \
  --test-tags /company_sales \
  --stop-after-init \
  --http-port=8070
```

### Dernier résultat obtenu

Les 12 tests automatisés ont été exécutés avec succès sur la base `erp_senegal` :

```text
0 failed, 0 error(s) of 12 tests
```

## 12. Informations techniques

- **Nom technique :** `company_sales`
- **Nom du module :** Company Sales
- **Version :** 1.0.0
- **Plateforme :** Odoo 18
- **Licence :** LGPL-3
- **Catégorie :** Sales
- **Auteur :** Moussa Ndiaye
- **Entreprise :** SEN-TECH SERVICES
