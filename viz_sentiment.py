import pandas as pd
import plotly.graph_objects as go
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def plot_sentiment_on_price(ticker_symbol):
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
    
    # 1. Charger les prix
    query_prices = f"""
    SELECT p.price_date, p.close_price 
    FROM stock_prices p
    JOIN companies c ON p.company_id = c.id
    WHERE c.ticker = '{ticker_symbol}'
    ORDER BY p.price_date
    """
    df_prices = pd.read_sql(query_prices, conn)
    df_prices['price_date'] = pd.to_datetime(df_prices['price_date'])

    # 2. Charger les news
    query_news = f"""
    SELECT n.published_at, n.title, n.sentiment_score 
    FROM news_articles n
    JOIN companies c ON n.company_id = c.id
    WHERE c.ticker = '{ticker_symbol}' AND n.sentiment_score IS NOT NULL
    ORDER BY n.published_at
    """
    df_news = pd.read_sql(query_news, conn)
    df_news['published_at'] = pd.to_datetime(df_news['published_at'])

    conn.close()

    # 3. SYNCHRONISATION : Associer chaque news au prix le plus proche
    # merge_asof permet de trouver la ligne de prix la plus proche de la date de la news
    df_news = pd.merge_asof(
        df_news, 
        df_prices, 
        left_on='published_at', 
        right_on='price_date', 
        direction='nearest'
    )

    # 4. Création du graphique
    fig = go.Figure()

    # Courbe du prix (Ligne grise en arrière-plan)
    fig.add_trace(go.Scatter(
        x=df_prices['price_date'], 
        y=df_prices['close_price'],
        mode='lines', 
        name='Prix de clôture', 
        line=dict(color='rgba(200, 200, 200, 0.5)', width=2)
    ))

    # Points de sentiment (Placés SUR la courbe du prix)
    fig.add_trace(go.Scatter(
        x=df_news['published_at'], 
        y=df_news['close_price'], # C'est ici qu'on utilise le prix synchronisé !
        mode='markers',
        marker=dict(
            size=10,
            color=df_news['sentiment_score'],
            colorscale='RdYlGn', 
            showscale=True,
            line=dict(width=1, color='black') # Contour pour faire ressortir les points
        ),
        text=df_news['title'],
        name='Sentiment'
    ))

    fig.update_layout(
        title=f"Analyse Sentiment vs Prix : {ticker_symbol} (Dernière année)",
        xaxis_title="Temps",
        yaxis_title="Prix de l'action ($)",
        template="plotly_dark",
        hovermode="closest"
    )

    fig.write_html("sentiment_analysis_pro.html")
    fig.show()

if __name__ == "__main__":
    plot_sentiment_on_price("AAPL")