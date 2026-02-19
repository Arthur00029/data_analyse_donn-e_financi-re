import mysql.connector
import yfinance as yf

class FinanceDB:
    def __init__(self):
        self.db = mysql.connector.connect(
            host="localhost",
            user="root",        # À adapter selon ta config
            password="rootpass", 
            database="fin_intelligence",
            port=3307  # <--- Ajoute ça si tu as changé le port
        )
        self.cursor = self.db.cursor()

    def add_company(self, ticker, name, sector):
        query = "INSERT IGNORE INTO companies (ticker, name, sector) VALUES (%s, %s, %s)"
        self.cursor.execute(query, (ticker, name, sector))
        self.db.commit()

    def get_companies(self):
        self.cursor.execute("SELECT id, ticker FROM companies")
        return self.cursor.fetchall()

    def save_news(self, company_id, news_list):
        query = "INSERT IGNORE INTO news_articles (company_id, published_at, title, source) VALUES (%s, %s, %s, %s)"
        for article in news_list:
            # yfinance donne le timestamp en secondes, on convertit si besoin
            date = yf.utils.get_json(article['link']) # Simplification pour l'exemple
            self.cursor.execute(query, (company_id, None, article['title'], article['publisher']))
        self.db.commit()

# --- Test de peuplement ---
if __name__ == "__main__":
    manager = FinanceDB()
    
    # On ajoute quelques entreprises pour tester
    companies_to_track = [
        ("MC.PA", "LVMH", "Luxe"),
        ("AIR.PA", "Airbus", "Aéronautique"),
        ("NVDA", "Nvidia", "Tech")
    ]
    
    for t, n, s in companies_to_track:
        manager.add_company(t, n, s)
    
    print("Base de données initialisée avec succès !")