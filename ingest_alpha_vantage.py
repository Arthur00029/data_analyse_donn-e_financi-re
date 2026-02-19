import requests
import mysql.connector
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def fetch_alpha_vantage_news(ticker, time_from="20250101T0000"):
    api_key = os.getenv("ALPHA_VANTAGE_KEY")
    url = f"https://www.alphavantage.co/query?function=NEWS_SENTIMENT&tickers={ticker}&time_from={time_from}&limit=1000&apikey={api_key}"
    
    print(f"Appel à Alpha Vantage pour {ticker}...")
    response = requests.get(url)
    data = response.json()

    if "feed" not in data:
        print("Erreur ou pas de news trouvées :", data.get("Note", "Vérifie ta clé API"))
        return

    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
    cursor = conn.cursor()

    # Récupérer l'ID de l'entreprise
    cursor.execute("SELECT id FROM companies WHERE ticker = %s", (ticker,))
    company_id = cursor.fetchone()[0]
    

    print(f"📥 Insertion de {len(data['feed'])} articles...")

    for article in data['feed']:
        # Format date Alpha Vantage : 20240219T160000 -> conversion SQL
        raw_date = article['time_published']
        clean_date = datetime.strptime(raw_date, '%Y%m%dt%H%M%S').strftime('%Y-%m-%d %H:%M:%S')
        
        # Alpha Vantage donne déjà un score ! On peut le stocker pour comparer
        av_sentiment_score = article.get('overall_sentiment_score', 0)

        query = """
            INSERT IGNORE INTO news_articles 
            (company_id, title, source, published_at, sentiment_score) 
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (company_id, article['title'], article['source'], clean_date, av_sentiment_score))

    conn.commit()
    print("✅ Données Alpha Vantage synchronisées !")
    cursor.close()
    conn.close()

if __name__ == "__main__":
    # Exemple pour remonter au 1er Janvier 2025
    fetch_alpha_vantage_news("AIR.PA", time_from="20250101T0000")