# 🎹 Automatisation des Avis Stores vers Piano Analytics

Ce projet permet d'automatiser la récupération, l'analyse et l'injection des avis utilisateurs (Google Play & App Store) directement dans Piano Analytics.

## 🚀 Fonctionnement du Pipeline

1. **Scraping** : Le script récupère les derniers avis depuis les stores.
2. **Enrichissement IA** : Google Gemini analyse chaque avis pour en extraire :
    * Le Thème (ex: Bug, UI/UX...)
    * Le Sentiment (Positif/Neutre/Négatif)
    * L'Intention (ex: Signalement Bug, Compliment...)
    * La Fonctionnalité citée
3. **Agrégation** : Les données sont regroupées par *Date, Store, Version, Note, Thème, Sentiment, Intention, Feature*.
4. **Injection** : Les métriques sont envoyées à l'API "measurements/batch" de Piano Analytics.

---

## 🛠️ Installation et Configuration

### 1. Variables d'Environnement

Créez ou modifiez le fichier `.env` à la racine du projet pour y stocker vos clés secrètes :

```ini
GOOGLE_API_KEY=votre_cle_gemini_ici
PIANO_ACCESS_KEY=votre_access_key_piano
PIANO_SECRET_KEY=votre_secret_key_piano
```

### 2. Configuration du Projet (`Projet_final/config.py`)

Ouvrez `config.py` pour ajuster les identifiants non-sensibles :

* `GOOGLE_PLAY_APP_ID` : L'ID de votre app Android.
* `APPLE_APP_ID` : L'ID de votre app iOS.
* `PIANO_SITE_ID` : L'ID de votre site dans Piano Analytics.
* `PIANO_API_URL` : L'endpoint de l'API d'import (normalement `.../measurements/batch`).

---

## ⚙️ Pré-requis dans l'interface Piano Analytics

Avant de lancer le script, vous devez configurer votre "Data Model" dans Piano Analytics.

### A. Clés API

Générez une clé API (Access Key + Secret Key) depuis votre profil utilisateur dans Piano Analytics, et ajoutez-les dans le `.env` (voir ci-dessus).

### B. Déclaration des Métriques (Measurements)

Vous devez créer **2 métriques personnalisées** dans Piano pour recevoir les valeurs :

1. **Somme des notes** (pour calculer la moyenne pondérée).
2. **Nombre d'avis** (pour le volume).

⚠️ **Important** : Si vos clés de métriques sont différentes des miennes (sommes_des_notes_sur_5_v3 et nombre_avis_v3), mettez à jour le fichier `Projet_final/piano_uploader.py` aux lignes correspondantes.

### C. Déclaration des Propriétés (Properties)

Pour bénéficier de la granularité maximale, déclarez les propriétés suivantes (type *String*) :

* `app_rating_reviews`
* `app_theme_reviews`
* `app_sentiment_reviews`
* `app_intention_reviews`
* `app_feature_reviews`

⚠️ **Important** : Si vous nommez vos propriétés différemment, mettez à jour le dictionnaire `props` dans `Projet_final/piano_uploader.py`.

### D. Personnalisation de l'IA (Listes de valeurs)

Les catégories utilisées par l'IA pour classifier vos avis sont définies dans le fichier **`Projet_final/generate_enriched_data.py`**.
Vous pouvez (et devriez) les adapter à votre application :

* **`THEMES`** : modifiez la liste pour refléter vos piliers produits (ex: "Livraison", "Catalogue"...).
* **`INTENTIONS`** : ajustez selon vos besoins (ex: "Demande de remboursement"...).
* **`FEATURES`** : listez les fonctionnalités clées de VOTRE app (ex: "Panier", "Recherche", "Profil"...).

Cela permettra à Gemini d'être beaucoup plus pertinent dans son analyse.

---

## ▶️ Lancement

Une fois configuré, lancez simplement le script principal :

```bash
python Projet_final/generate_enriched_data.py
```

Le script affichera les étapes : Scraping, Analyse IA, Création du CSV, et enfin le statut de l'envoi vers Piano ("SUCCÈS PIANO").
