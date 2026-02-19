import yfinance as yf
import mysql.connector
import os
from dotenv import load_dotenv
from datetime import datetime
from dateutil import parser # pip install python-dateutil

load_dotenv()

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        port=os.getenv("DB_PORT")
    )

def ingest_stock_data(tickers):
    conn = get_db_connection()
    cursor = conn.cursor()

    for ticker in tickers:
        print(f"🚀 Récupération des données pour {ticker}...")
        stock = yf.Ticker(ticker)
        
        # 1. Ajouter l'entreprise si elle n'existe pas
        cursor.execute("INSERT IGNORE INTO companies (ticker, name) VALUES (%s, %s)", 
                       (ticker, stock.info.get('longName', ticker)))
        
        # Récupérer l'ID de l'entreprise
        cursor.execute("SELECT id FROM companies WHERE ticker = %s", (ticker,))
        company_id = cursor.fetchone()[0]

       # 2. Récupérer les News
        news = stock.news
        for article in news:
            # On essaye de récupérer le titre de manière sécurisée
            title = article.get('title') or article.get('content', {}).get('title')
            publisher = article.get('publisher') or article.get('content', {}).get('publisher', 'Unknown')
            raw_date = article.get('providerPublishTime') or article.get('content', {}).get('pubDate')

            if isinstance(raw_date, int):
                # C'est un timestamp (ex: 1739739000)
                clean_date = datetime.fromtimestamp(raw_date)
            elif isinstance(raw_date, str):
                # C'est une string (ex: "2026-02-16T20:00:00Z")
                clean_date = parser.parse(raw_date)
            else:
                # Au pire du pire, date actuelle
                clean_date = datetime.now()

             
            if title:

                query = """
                    INSERT IGNORE INTO news_articles 
                    (company_id, title, source, published_at) 
                    VALUES (%s, %s, %s, %s)
                """
                # L'ORDRE DOIT ÊTRE IDENTIQUE ICI :
                values = (company_id, title, publisher, clean_date)

                cursor.execute(query, values)
    conn.commit()
    cursor.close()
    conn.close()

if __name__ == "__main__":
    # Test avec tes entreprises préférées
    targets = ["NVDA", "MC.PA", "AIR.PA"]
    ingest_stock_data(targets)