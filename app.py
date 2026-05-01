from flask import Flask, render_template, request, redirect, url_for, flash
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret_key_for_flash_messages"

# Configuration de MongoDB
app.config["MONGO_URI"] = "mongodb://localhost:27017/legumes_catalog"
mongo = PyMongo(app)

# Routes principales
@app.route('/')
def index():
    # Récupération des paramètres de tri et filtrage
    categorie = request.args.get('categorie', 'toutes')
    tri = request.args.get('tri', 'asc')
    
    # Récupération de toutes les catégories pour le menu déroulant
    categories = mongo.db.categories.find().sort('nom', 1)
    
    # Construction de la requête pour filtrer les légumes par catégorie
    query = {}
    if categorie != 'toutes':
        query['categorie.id'] = ObjectId(categorie)
    
    # Détermination de l'ordre de tri
    ordre_tri = 1 if tri == 'asc' else -1
    
    # Récupération des légumes en fonction du filtre et du tri
    legumes = mongo.db.legumes.find(query).sort('nom', ordre_tri)
    
    return render_template('index.html', 
                          legumes=legumes, 
                          categories=categories, 
                          categorie_selected=categorie,
                          tri=tri)

@app.route('/ajouter', methods=['GET', 'POST'])
def ajouter_legume():
    if request.method == 'POST':
        # Récupération des données du formulaire
        nom = request.form.get('nom')
        description = request.form.get('description')
        categorie_id = request.form.get('categorie')
        prix = float(request.form.get('prix'))
        saison = request.form.get('saison')
        stock = int(request.form.get('stock'))
        
        # Validation basique des données
        if not nom or not description or not categorie_id:
            flash('Veuillez remplir tous les champs obligatoires', 'danger')
            categories = mongo.db.categories.find().sort('nom', 1)
            return render_template('ajouter.html', categories=categories)
        
        # Récupération des informations de la catégorie
        categorie = mongo.db.categories.find_one({"_id": ObjectId(categorie_id)})
        
        # Préparation du document à insérer
        legume = {
            "nom": nom,
            "description": description,
            "categorie": {
                "id": ObjectId(categorie_id),
                "nom": categorie['nom']
            },
            "prix": prix,
            "saison": saison,
            "stock": stock,
            "disponible": stock > 0,
            "date_ajout": datetime.now(),
            "image": "/static/images/default.jpg"  # Image par défaut
        }
        
        # Insertion du nouveau légume
        mongo.db.legumes.insert_one(legume)
        flash('Légume ajouté avec succès !', 'success')
        return redirect(url_for('index'))
    
    # Récupération des catégories pour le formulaire
    categories = mongo.db.categories.find().sort('nom', 1)
    return render_template('ajouter.html', categories=categories)

# Fonction d'initialisation de la base de données avec des données de test
@app.route('/init_db')
def init_db():
    # Suppression des collections existantes
    mongo.db.categories.drop()
    mongo.db.producteurs.drop()
    mongo.db.legumes.drop()
    
    # Création des catégories
    categories = [
        {"nom": "Légumes racines", "description": "Légumes dont on consomme la racine"},
        {"nom": "Légumes feuilles", "description": "Légumes dont on consomme les feuilles"},
        {"nom": "Légumes fruits", "description": "Légumes dont on consomme le fruit"},
        {"nom": "Légumes bulbes", "description": "Légumes dont on consomme le bulbe"}
    ]
    
    for categorie in categories:
        mongo.db.categories.insert_one(categorie)
    
    # Création des producteurs
    producteurs = [
        {
            "nom": "Dupont",
            "prenom": "Jean",
            "ferme": "Ferme Bio du Soleil",
            "region": "Normandie",
            "bio": True
        },
        {
            "nom": "Martin",
            "prenom": "Sophie",
            "ferme": "Les Légumes de Sophie",
            "region": "Bretagne",
            "bio": True
        },
        {
            "nom": "Petit",
            "prenom": "Pierre",
            "ferme": "Jardin de Pierre",
            "region": "Provence",
            "bio": False
        }
    ]
    
    for producteur in producteurs:
        mongo.db.producteurs.insert_one(producteur)
    
    # Récupération des IDs des catégories pour les références
    categories_db = list(mongo.db.categories.find())
    producteurs_db = list(mongo.db.producteurs.find())
    
    # Création des légumes
    legumes = [
        {
            "nom": "Carotte",
            "description": "Légume racine de couleur orange, riche en vitamines",
            "categorie": {
                "id": categories_db[0]["_id"],
                "nom": categories_db[0]["nom"]
            },
            "producteur": {
                "id": producteurs_db[0]["_id"],
                "nom": f"{producteurs_db[0]['prenom']} {producteurs_db[0]['nom']}"
            },
            "prix": 2.50,
            "saison": "Toute l'année",
            "stock": 50,
            "disponible": True,
            "date_ajout": datetime.now(),
            "image": "/static/images/default.jpg"
        },
        {
            "nom": "Laitue",
            "description": "Légume feuille vert, idéal pour les salades",
            "categorie": {
                "id": categories_db[1]["_id"],
                "nom": categories_db[1]["nom"]
            },
            "producteur": {
                "id": producteurs_db[1]["_id"],
                "nom": f"{producteurs_db[1]['prenom']} {producteurs_db[1]['nom']}"
            },
            "prix": 1.80,
            "saison": "Printemps-Été",
            "stock": 30,
            "disponible": True,
            "date_ajout": datetime.now(),
            "image": "/static/images/default.jpg"
        },
        {
            "nom": "Tomate",
            "description": "Légume fruit rouge, polyvalent en cuisine",
            "categorie": {
                "id": categories_db[2]["_id"],
                "nom": categories_db[2]["nom"]
            },
            "producteur": {
                "id": producteurs_db[2]["_id"],
                "nom": f"{producteurs_db[2]['prenom']} {producteurs_db[2]['nom']}"
            },
            "prix": 3.20,
            "saison": "Été",
            "stock": 40,
            "disponible": True,
            "date_ajout": datetime.now(),
            "image": "/static/images/default.jpg"
        },
        {
            "nom": "Oignon",
            "description": "Légume bulbe à saveur forte, base de nombreuses recettes",
            "categorie": {
                "id": categories_db[3]["_id"],
                "nom": categories_db[3]["nom"]
            },
            "producteur": {
                "id": producteurs_db[0]["_id"],
                "nom": f"{producteurs_db[0]['prenom']} {producteurs_db[0]['nom']}"
            },
            "prix": 1.50,
            "saison": "Toute l'année",
            "stock": 60,
            "disponible": True,
            "date_ajout": datetime.now(),
            "image": "/static/images/default.jpg"
        },
        {
            "nom": "Épinard",
            "description": "Légume feuille vert foncé, riche en fer",
            "categorie": {
                "id": categories_db[1]["_id"],
                "nom": categories_db[1]["nom"]
            },
            "producteur": {
                "id": producteurs_db[1]["_id"],
                "nom": f"{producteurs_db[1]['prenom']} {producteurs_db[1]['nom']}"
            },
            "prix": 2.80,
            "saison": "Automne-Hiver",
            "stock": 0,
            "disponible": False,
            "date_ajout": datetime.now(),
            "image": "/static/images/default.jpg"
        }
    ]
    
    for legume in legumes:
        mongo.db.legumes.insert_one(legume)
    
    return "Base de données initialisée avec succès !"

if __name__ == '__main__':
    app.run(debug=True, port=5001)