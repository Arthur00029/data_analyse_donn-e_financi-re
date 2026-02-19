import yfinance as yf
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def update_stock_prices():
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
    cursor = conn.cursor()

    # 1. On récupère les entreprises enregistrées
    cursor.execute("SELECT id, ticker FROM companies")
    companies = cursor.fetchall()

    for c_id, ticker in companies:
        print(f"📈 Récupération des prix pour {ticker}...")
        stock = yf.Ticker(ticker)
        
        # On récupère l'historique récent (7 jours pour avoir du recul)
        hist = stock.history(period="15y", interval="1d")
        
        for date, row in hist.iterrows():
            cursor.execute("""
                INSERT IGNORE INTO stock_prices (company_id, price_date, close_price, volume)
                VALUES (%s, %s, %s, %s)
            """, (c_id, date, row['Close'], row['Volume']))

    conn.commit()
    print("✅ Table stock_prices mise à jour !")
    cursor.close()
    conn.close()

if __name__ == "__main__":
    update_stock_prices()