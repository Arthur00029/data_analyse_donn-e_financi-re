import time
import os
import mysql.connector
from dotenv import load_dotenv
import yfinance as yf
from ingest_alpha_vantage import fetch_alpha_vantage_news

load_dotenv()

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        port=os.getenv("DB_PORT")
    )

def update_all_data():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, ticker FROM companies")
    companies = cursor.fetchall()
    conn.close()

    for c_id, ticker in companies:
        print(f"\n🚀 === TRAITEMENT DE {ticker} ===")
        
        # 1. RECUPERATION DES PRIX (via yfinance, pas de limite stricte)
        print(f"📈 Téléchargement des prix (1 an)...")
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1y")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        for date, row in hist.iterrows():
            cursor.execute("""
                INSERT IGNORE INTO stock_prices (company_id, price_date, close_price, volume)
                VALUES (%s, %s, %s, %s)
            """, (c_id, date, row['Close'], row['Volume']))
        conn.commit()
        conn.close()

        # 2. RECUPERATION DES NEWS (via Alpha Vantage, limité à 25/jour)
        try:
            fetch_alpha_vantage_news(ticker)
            print(f"⏳ Pause de 30s pour le quota API...")
            time.sleep(30) # On est prudent
        except Exception as e:
            print(f"⚠️ Erreur News pour {ticker}: {e}")

    print("\n✅ Opération terminée pour le Top 10 !")

if __name__ == "__main__":
    update_all_data()