import pandas as pd
import google.generativeai as genai
from pydantic import BaseModel, Field
from typing import List, Literal
import config
import scraper
import json
import time
import piano_uploader 

# ======================================================================
# DATA MODEL - DEFINITION STRICTE DES VALEURS (ENUMS)
# ======================================================================

# 1. Themes Possibles (à personnaliser)
THEMES = Literal[
    "Prix / Abonnement", 
    "Bug Technique", 
    "UI / UX", 
    "Performance / Latence", 
    "Fonctionnalités", 
    "Service Client", 
    "Qualité des Réponses", 
    "Autre"
]

# 2. Intentions Possibles (à personnaliser)
INTENTIONS = Literal[
    "Signalement Bug", 
    "Demande Fonctionnalité", 
    "Question", 
    "Compliment / Satisfaction", 
    "Plainte / Insatisfaction",
    "Autre"
]

# 3. Fonctionnalités Ciblées (à personnaliser)
FEATURES = Literal[
    "Mode Vocal", 
    "Génération de Code", 
    "Génération de Texte", 
    "Mémorisation / Contexte", 
    "Application Mobile", 
    "Connexion / Login", 
    "Paiement", 
    "Non Spécifié"
]

class SingleReviewAnalysis(BaseModel):
    id: int = Field(description="L'identifiant unique de l'avis (le même que celui fourni en entrée)")
    theme: THEMES = Field(description="Le thème principal abordé")
    sentiment: Literal["Positif", "Neutre", "Négatif"] = Field(description="Sentiment général")
    intention: INTENTIONS = Field(description="L'intention principale de l'utilisateur")
    feature: FEATURES = Field(description="La fonctionnalité spécifique mentionnée, ou 'Non Spécifié'")

class BatchAnalysis(BaseModel):
    reviews: List[SingleReviewAnalysis] = Field(description="Liste des analyses pour chaque avis")

# ======================================================================
# MAIN SCRIPT
# ======================================================================

def main():
    print("🚀 Démarrage du Pipeline Complet (Scrape -> IA -> Piano)...")
    
    # 1. Récupération des données
    df, start, end = scraper.load_data()
    
    if df.empty:
        print("❌ Aucune donnée récupérée.")
        return

    print(f"✅ {len(df)} avis récupérés.")
    print("🧠 Préparation de l'envoi unique à Gemini...")

    # On ajoute une colonne ID temporaire
    df['review_id'] = range(len(df))

    # Préparation du payload
    reviews_payload = []
    for _, row in df.iterrows():
        reviews_payload.append({
            "id": row['review_id'],
            "text": row['review_text']
        })

    reviews_json_str = json.dumps(reviews_payload, ensure_ascii=False)

    # Prompt enrichi avec les nouvelles colonnes
    prompt = f"""
    Tu es Lead Product Analyst.
    Analyse cette liste d'avis utilisateurs JSON.
    
    POUR CHAQUE AVIS, identifie :
    1. Le Thème (parmi la liste imposée).
    2. Le Sentiment.
    3. L'Intention (Bug, Feature Request, Compliment...).
    4. La Feature ciblée (ce dont parle l'utilisateur précisément).
    
    Respecte STRICTEMENT les valeurs autorisées dans le schéma.
    
    LISTE DES AVIS :
    {reviews_json_str}
    """

    try:
        model_name = "gemini-2.5-pro" 
        print(f"📡 Appel API vers {model_name}...")
        
        model = genai.GenerativeModel(model_name)
        
        response = model.generate_content(
            prompt,
            generation_config={
                "response_mime_type": "application/json",
                "response_schema": BatchAnalysis
            }
        )
        
        result_json = json.loads(response.text)
        analyzed_reviews = result_json.get('reviews', [])
        
        print(f"✅ Réponse reçue ! {len(analyzed_reviews)} avis analysés proprement.")

        # Conversion et Merge
        df_analysis = pd.DataFrame(analyzed_reviews)
        df_analysis = df_analysis.rename(columns={'id': 'review_id'})
        
        # On fusionne TOUTES les nouvelles colonnes
        cols_to_merge = ['review_id', 'theme', 'sentiment', 'intention', 'feature']
        df_final = df.merge(df_analysis[cols_to_merge], on='review_id', how='left')
        
        df_final = df_final.drop(columns=['review_id'])
        
        # Export CSV pour vérification ou historisation
        filename = "avis_enrichis_batch.csv"
        df_final.to_csv(filename, index=False, encoding='utf-8-sig')
        
        print(f"🎉 Fichier CSV généré : {filename}")
        
        # INJECTION PIANO ANALYTICS
        piano_uploader.upload_to_piano(df_final)
        
    except Exception as e:
        print(f"❌ Erreur API : {e}")

if __name__ == "__main__":
    main()
