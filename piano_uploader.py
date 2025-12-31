import pandas as pd
import requests
import json
import config

def upload_to_piano(df: pd.DataFrame):
    print("\n🎹 Démarrage de l'export vers Piano Analytics...")

    if df.empty:
        print("⚠️ DataFrame vide, pas d'export.")
        return

    # 1. Préparation des types
    df = df.copy()
    df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
    df['review_date'] = pd.to_datetime(df['review_date'])
    df['version'] = df['version'].fillna('Unknown')
    
    # Remplissage des champs texte manquants
    text_cols = ['theme', 'sentiment', 'intention', 'feature']
    for col in text_cols:
        df[col] = df[col].fillna("Non Spécifié")

    # 2. Regroupement (Granularité Max)
    # Date, Store, Version, Rating, Theme, Sentiment, Intention, Feature
    group_cols = ['review_date', 'store', 'version', 'rating', 'theme', 'sentiment', 'intention', 'feature']
    
    # On groupe et on calcule Somme et Nombre
    agg_df = df.groupby(group_cols)['rating'].agg(['sum', 'count']).reset_index()

    print(f"📊 Agrégation terminée : {len(agg_df)} lignes consolidées à envoyer.")

    # Mapping simpliste pour os_group
    store_prop_map = {
        'Google Play Store': 'Android',
        'Apple App Store': 'iOS'
    }

    # 3. Construction du Payload
    payload_list = []
    
    for _, row in agg_df.iterrows():
        date_str = row['review_date'].strftime('%Y-%m-%d')
        
        # Properties 
        props = {
            "os_group": store_prop_map.get(row['store'], 'Unknown'),
            "app_version": str(row['version']),
            "app_rating_reviews": int(row['rating']),
            "app_theme_reviews": row['theme'],
            "app_sentiment_reviews": row['sentiment'],
            "app_intention_reviews": row['intention'],
            "app_feature_reviews": row['feature']
        }

        # Mesure 1 : Somme des notes (sommes_des_notes_sur_5_v3)
        payload_list.append({
            "site_id": config.PIANO_SITE_ID,
            "key": "sommes_des_notes_sur_5_v3",
            "period": date_str,
            "properties": props,
            "values": {
                "sommes_des_notes_sur_5_v3": int(row['sum'])
            }
        })
        
        # Mesure 2 : Nombre d'avis (nombre_avis_v3)
        payload_list.append({
            "site_id": config.PIANO_SITE_ID,
            "key": "nombre_avis_v3",
            "period": date_str,
            "properties": props,
            "values": {
                "nombre_avis_v3": int(row['count'])
            }
        })

    # 4. Envoi via Requests (NDJSON)
    full_key = f"{config.PIANO_ACCESS_KEY}_{config.PIANO_SECRET_KEY}"
    
    headers = {
        "Content-Type": "application/x-ndjson",
        "x-api-key": full_key
    }
    
    # Génération du string NDJSON
    ndjson_payload = "\n".join([json.dumps(item) for item in payload_list])
    print(ndjson_payload)
    try:
        response = requests.post(
            config.PIANO_API_URL,
            data=ndjson_payload,
            headers=headers,
            timeout=30
        )
        if response.status_code in [200, 201]:
            print(f"✅ SUCCÈS PIANO : {len(payload_list)} mesures envoyées.")
        else:
            print(f"❌ ÉCHEC PIANO (Code {response.status_code})")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Erreur critique export Piano : {e}")
