# Douala-Recensement

Application web Flask pour le recensement des habitants de Douala.

## Fonctionnalités

- Formulaire public de recensement
- Statistiques globales
- Répartition par quartier
- Liste, recherche et suppression administrées
- Connexion administrateur
- Base de données SQLite

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Ouvre ensuite <http://127.0.0.1:5000>.

## Administration

Compte créé automatiquement au premier démarrage :

- Utilisateur : `admin`
- Mot de passe : `admin123`

Pour changer le mot de passe initial :

```bash
ADMIN_PASSWORD="mot-de-passe-fort" python app.py
```

## Sécurité

Avant un déploiement public, définissez aussi une clé secrète forte :

```bash
export SECRET_KEY="une-cle-secrete-unique"
```
