# streamlit_app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

st.set_page_config(page_title="Yassir - Mini Dashboard", layout="wide")

# Use SQLAlchemy to connect to MySQL
# ⚠️ Replace values with your own credentials
DB_USER = "root"
DB_PASS = "19141918"
DB_HOST = "localhost"
DB_NAME = "yassir"

engine = create_engine(f"mysql+mysqlconnector://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}")

@st.cache_data
def load_data():
    df_ventes = pd.read_sql_query("SELECT * FROM ventes", engine)
    df_clients = pd.read_sql_query("SELECT * FROM clients", engine)
    df_produits = pd.read_sql_query("SELECT * FROM produits", engine)
    df_ventes['date'] = pd.to_datetime(df_ventes['date'])
    return df_ventes, df_clients, df_produits


df_ventes, df_clients, df_produits = load_data()




st.title("Mini-Dashboard BI — Yassir (TP1)")

# KPIs
# --- KPIs ROW ---
st.markdown("### 📊 Indicateurs Clés de Performance")
kpi1, kpi2, kpi3 = st.columns(3)

with kpi1:
    total_ca = df_ventes['price'].sum()
    st.metric("💰 Chiffre d'affaires total", f"{total_ca:,.2f} DA")

with kpi2:
    total_qty = df_ventes['quantity'].sum() if not df_ventes.empty else 0
    st.metric("🧾 Nombre total de transactions", int(total_qty))

with kpi3:
    total_clients = df_clients['id'].nunique() if not df_clients.empty else 0
    st.metric("👥 Nombre de clients", total_clients)


# --- CHARTS ROW ---
st.markdown("---")
st.markdown("### 📍 Visualisations")

col1, col2 = st.columns(2)

# CA par région (Pie Chart)
with col1:
    st.subheader("Répartition du CA par région")
    if not df_ventes.empty:
        by_region = (
            df_ventes.groupby('region', as_index=False)['price']
            .sum()
            .sort_values('price', ascending=False)
        )

        fig1, ax1 = plt.subplots(figsize=(5, 5))
        ax1.pie(
            by_region['price'],
            labels=by_region['region'],
            autopct='%1.1f%%',
            startangle=90,
            wedgeprops={'edgecolor': 'white'},
            colors=plt.cm.Paired.colors
        )
        ax1.axis('equal')
        st.pyplot(fig1)
    else:
        st.warning("Aucune donnée de ventes disponible.")


# Top produits (Bar Chart)
with col2:
    st.subheader("Top produits (par CA)")
    if not df_ventes.empty and not df_produits.empty:
        try:
            merged = df_ventes.merge(
                df_produits,
                left_on="produit_id",
                right_on="id",
                suffixes=("_v", "_p")
            )

            top_prod = (
                merged.groupby("name", as_index=False)["price_v"].sum()
                .sort_values("price_v", ascending=False)
            )

            fig2, ax2 = plt.subplots()
            ax2.barh(top_prod["name"], top_prod["price_v"], color="skyblue")
            ax2.set_xlabel("CA (DA)")
            ax2.set_ylabel("Produit")
            ax2.set_title("Top produits")
            ax2.invert_yaxis()  # biggest on top
            st.pyplot(fig2)

        except Exception as e:
            st.error(f"Erreur lors de l’analyse des produits : {e}")
    else:
        st.warning("Données de ventes ou de produits manquantes.")


st.markdown("---")
chart3, chart4 = st.columns(2)

# 1️⃣ Évolution mensuelle du CA (Trend over time)
with chart3:
    st.subheader("Évolution mensuelle du Chiffre d'Affaires")
    if not df_ventes.empty:
        df_ventes['month'] = df_ventes['date'].dt.to_period('M').astype(str)
        monthly = (
            df_ventes.groupby('month', as_index=False)['price']
            .sum()
            .sort_values('month')
        )

        fig3, ax3 = plt.subplots()
        ax3.plot(monthly['month'], monthly['price'], marker='o', color='teal', linewidth=2)
        ax3.set_xlabel("Mois")
        ax3.set_ylabel("CA (DA)")
        ax3.set_title("Tendance du CA mensuel")
        plt.xticks(rotation=25)
        st.pyplot(fig3)
    else:
        st.warning("Aucune donnée de ventes disponible pour la tendance mensuelle.")

with chart4:
    st.subheader("Transactions par catégorie de produit")
    if not df_ventes.empty and not df_produits.empty:
        try:
            # Merge ventes and produits to link sales with product categories
            merged = df_ventes.merge(df_produits, left_on='produit_id', right_on='id', suffixes=('_v', '_p'))

            # Group by category
            by_category = (
                merged.groupby('category', as_index=False)['quantity']
                .sum()
                .sort_values('quantity', ascending=False)
            )

            fig4, ax4 = plt.subplots()
            bars = ax4.bar(by_category['category'], by_category['quantity'], color=plt.cm.Set2.colors)
            ax4.set_xlabel("Catégorie de produit")
            ax4.set_ylabel("Nombre de transactions")
            ax4.set_title("Transactions par catégorie de produit")
            plt.xticks(rotation=25)
            st.pyplot(fig4)

        except Exception as e:
            st.error(f"Erreur lors de l’analyse des catégories : {e}")
    else:
        st.warning("Données de ventes ou de produits manquantes.")