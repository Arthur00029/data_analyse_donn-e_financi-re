import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
    port=os.getenv("DB_PORT")
)
# ... (début du script identique) ...

cursor = conn.cursor()

try:
    # 1. On désactive la vérification des clés étrangères
    cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
    
    # 2. On nettoie tout pour repartir de zéro
    print("🧹 Nettoyage des tables...")
    cursor.execute("TRUNCATE TABLE news_articles")
    cursor.execute("TRUNCATE TABLE stock_prices")
    cursor.execute("TRUNCATE TABLE companies")
    
    # 3. On réactive la vérification
    cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

    # 4. On insère notre Top 10
    sql = "INSERT INTO companies (ticker, name, sector) VALUES (%s, %s, %s)"
    val = [
        ('AAPL', 'Apple Inc.', 'Technology'),
        ('MSFT', 'Microsoft Corp.', 'Technology'),
        ('GOOGL', 'Alphabet Inc.', 'Technology'),
        ('AMZN', 'Amazon.com Inc.', 'Consumer Discretionary'),
        ('NVDA', 'NVIDIA Corp.', 'Technology'),
        ('META', 'Meta Platforms', 'Technology'),
        ('TSLA', 'Tesla Inc.', 'Consumer Discretionary'),
        ('AVGO', 'Broadcom Inc.', 'Technology'),
        ('ASML', 'ASML Holding', 'Technology'),
        ('ORCL', 'Oracle Corp.', 'Technology')
    ]

    cursor.executemany(sql, val)
    conn.commit()
    print(f"✅ {cursor.rowcount} entreprises prestigieuses ajoutées !")

except mysql.connector.Error as err:
    print(f"❌ Erreur : {err}")
    conn.rollback()
finally:
    conn.close()