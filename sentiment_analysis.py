import mysql.connector
import os
from dotenv import load_dotenv
from transformers import BertTokenizer, BertForSequenceClassification, pipeline
from tqdm import tqdm

load_dotenv()

# 1. Chargement du modèle HuggingFace (FinBERT)
print("Chargement du modèle NLP (FinBERT)...")
model_name = "ProsusAI/finbert"
tokenizer = BertTokenizer.from_pretrained(model_name)
model = BertForSequenceClassification.from_pretrained(model_name)
nlp = pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)

def process_sentiment():
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
    cursor = conn.cursor(dictionary=True)

    # 2. Récupérer les articles qui n'ont pas encore de score
    cursor.execute("SELECT id, title FROM news_articles WHERE sentiment_score IS NULL")
    articles = cursor.fetchall()

    if not articles:
        print("Toutes les news ont déjà été analysées.")
        return

    print(f"🧠 Analyse de {len(articles)} articles en cours...")

    for art in tqdm(articles):
        # Analyse de sentiment
        # FinBERT renvoie : [{'label': 'positive', 'score': 0.99}]
        result = nlp(art['title'])[0]
        
        # On convertit le label en score numérique pour faciliter les graphiques plus tard
        # Positive = 1, Neutral = 0, Negative = -1
        score = result['score']
        if result['label'] == 'negative':
            score = -score
        elif result['label'] == 'neutral':
            score = 0
            
        # 3. Mise à jour de la base de données
        cursor.execute(
            "UPDATE news_articles SET sentiment_score = %s WHERE id = %s",
            (score, art['id'])
        )

    conn.commit()
    print("Analyse terminée et enregistrée en base !")
    cursor.close()
    conn.close()

if __name__ == "__main__":
    process_sentiment()