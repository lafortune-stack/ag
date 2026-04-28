import streamlit as st
import pandas as pd
import datetime as dt
import random
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, ForeignKey, or_
from sqlalchemy.orm import sessionmaker, relationship, declarative_base
from contextlib import contextmanager

# --- 1. CONFIGURATION DB SQLITE (Idéal pour le Cloud) ---
# Le fichier 'agri_data.db' sera créé automatiquement dans ton dossier
DATABASE_URL = "sqlite:///./agri_data.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- 2. MODÈLES ---
class Farmer(Base):
    __tablename__ = "farmers"
    id = Column(Integer, primary_key=True)
    nom = Column(String(100))
    telephone = Column(String(20), unique=True)
    nui = Column(String(50), unique=True)
    region = Column(String(50))
    productions = relationship("Production", back_populates="owner")

class Production(Base):
    __tablename__ = "productions"
    id = Column(Integer, primary_key=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id"))
    culture = Column(String(50))
    saison = Column(String(10))
    type_saison = Column(String(50))
    superficie = Column(Float)
    quantite = Column(Float)
    region = Column(String(50))
    date_saisie = Column(Date, default=dt.date.today) # Date automatique
    owner = relationship("Farmer", back_populates="productions")

# Création des tables
Base.metadata.create_all(bind=engine)

# --- 3. RÉFÉRENTIELS ---
TYPES_SAISONS = ["Grande Saison des Pluies (GSP)", "Petite Saison des Pluies (PSP)", "Grande Saison Sèche (GSS)", "Petite Saison Sèche (PSS)"]
ANNEES_AGRICOLES = [str(year) for year in range(1990, 2201)]
REGIONS = ["Adamaoua", "Centre", "Est", "Extrême-Nord", "Littoral", "Nord", "Nord-Ouest", "Ouest", "Sud", "Sud-Ouest"]

@contextmanager
def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

# --- 4. STYLE CSS PROFESSIONNEL ---
st.set_page_config(page_title="AgriAnalytics Business Intelligence", layout="wide", page_icon="🌾")

st.markdown("""
    <style>
    .stApp { background-color: #f4f7f6; }
    .card { background: white; padding: 25px; border-radius: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); margin-bottom: 20px; border-top: 8px solid #2E7D32; }
    
    /* Boutons de navigation */
    .stButton>button { width: 100%; border-radius: 12px; font-weight: bold; height: 3em; transition: 0.3s; }
    
    /* Couleurs Boutons Visualisation */
    div[data-testid="stHorizontalBlock"] > div:nth-child(1) button { background-color: #FF5722 !important; color: white !important; }
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) button { background-color: #2196F3 !important; color: white !important; }
    div[data-testid="stHorizontalBlock"] > div:nth-child(3) button { background-color: #9C27B0 !important; color: white !important; }
    div[data-testid="stHorizontalBlock"] > div:nth-child(4) button { background-color: #4CAF50 !important; color: white !important; }
    
    h1 { color: #1B5E20; font-weight: 800; text-align: center; }
    h3 { color: #2E7D32; }
    </style>
""", unsafe_allow_html=True)

if 'page' not in st.session_state: st.session_state.page = 'Accueil'
if 'viz_mode' not in st.session_state: st.session_state.viz_mode = 'Histo'

def navigate_to(page): st.session_state.page = page

# --- 5. PAGE D'ACCUEIL WAOUH ---
if st.session_state.page == 'Accueil':
    st.markdown("<h1>🌾 AgriAnalytics Cameroon BI</h1>")
    st.image("https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1200&q=80", use_container_width=True)
    
    st.divider()
    
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""
        <div class="card">
            <h3>🎯 Mission d'AgriAnalytics</h3>
            <p>AgriAnalytics transforme les données brutes du terrain en <b>intelligence agricole</b>. Notre moteur statistique permet de :</p>
            <ul>
                <li>Calculer les <b>rendements réels</b> par culture.</li>
                <li>Analyser la <b>dispersion</b> des performances (Variance, Écart-type).</li>
                <li>Comparer l'efficacité des <b>saisons agricoles</b>.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="card" style="border-top-color: #1565C0;">
            <h3>👥 Qui utilise cette plateforme ?</h3>
            <p><b>Ingénieurs :</b> Pour le suivi des rendements.<br>
            <b>Coopératives :</b> Pour centraliser les données de production.<br>
            <b>Investisseurs :</b> Pour identifier les zones les plus productives.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<h2 style='text-align: center;'>🚀 Actions Rapides</h2>", unsafe_allow_html=True)
    b1, b2 = st.columns(2)
    with b1:
        if st.button("📝 ENREGISTRER UNE RÉCOLTE"): navigate_to('Collecte')
    with b2:
        if st.button("📊 ANALYSER LES STATISTIQUES"): navigate_to('Dashboard')

# --- 6. PAGE COLLECTE ---
elif st.session_state.page == 'Collecte':
    st.markdown("<h1>📝 Saisie des Données de Campagne</h1>", unsafe_allow_html=True)
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        search = st.text_input("🔍 Rechercher par NUI ou Téléphone")
        with get_db() as db:
            f_data = db.query(Farmer).filter(or_(Farmer.nui == search, Farmer.telephone == search)).first()

        with st.form("form_agri"):
            c1, c2, c3 = st.columns(3)
            nom = c1.text_input("Nom de l'Agriculteur", value=f_data.nom if f_data else "")
            tel = c2.text_input("Contact Téléphone", value=f_data.telephone if f_data else "")
            reg = c3.selectbox("Région", REGIONS)
            
            st.divider()
            c4, c5, c6 = st.columns(3)
            cul = c4.text_input("Culture (Maïs, Cacao...)")
            ann = c5.selectbox("Année Agricole", ANNEES_AGRICOLES, index=34) # 2024
            sai = c6.selectbox("Saison", TYPES_SAISONS)
            
            c7, c8, c9 = st.columns(3)
            sup = c7.number_input("Superficie (Ha)", min_value=0.1)
            qte = c8.number_input("Récolte (Tonnes)", min_value=0.0)
            date_s = c9.date_input("Date de saisie", dt.date.today())

            if st.form_submit_button("💾 VALIDER ET SAUVEGARDER"):
                if nom and tel and cul:
                    with get_db() as db:
                        if not f_data:
                            f_data = Farmer(nom=nom, telephone=tel, region=reg, nui=f"NUI-{random.randint(1000,9999)}")
                            db.add(f_data); db.flush()
                        p = Production(farmer_id=f_data.id, culture=cul, saison=ann, type_saison=sai, superficie=sup, quantite=qte, region=reg, date_saisie=date_s)
                        db.add(p); db.commit()
                    st.success("✅ Données enregistrées dans SQLite !")
        st.markdown('</div>', unsafe_allow_html=True)
        if st.button("⬅️ Retour"): navigate_to('Accueil')

# --- 7. PAGE DASHBOARD ANALYTIQUE ---
elif st.session_state.page == 'Dashboard':
    st.markdown("<h1>📊 Analyse Statistique Avancée</h1>", unsafe_allow_html=True)
    with get_db() as db:
        df = pd.read_sql(db.query(Production).statement, db.bind)
    
    if df.empty:
        st.warning("Aucune donnée disponible pour l'analyse.")
    else:
        df['rendement'] = df['quantite'] / df['superficie']
        
        st.markdown('<div class="card">', unsafe_allow_html=True)
        sel_cult = st.selectbox("🎯 Filtrer par culture", list(df['culture'].unique()))
        sub = df[df['culture'] == sel_cult]
        st.markdown('</div>', unsafe_allow_html=True)

        # INDICATEURS STATISTIQUES
        st.subheader(f"🔢 Analyse Mathématique : {sel_cult}")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Moyenne", f"{sub['rendement'].mean():.2f} T/Ha")
        k2.metric("Médiane", f"{sub['rendement'].median():.2f} T/Ha")
        k3.metric("Écart-Type", f"{sub['rendement'].std():.2f}")
        k4.metric("Variance", f"{sub['rendement'].var():.2f}")

        with st.expander("➕ Voir Min, Max, Quartiles et Mode"):
            stats = sub['rendement'].describe()
            c_a, c_b = st.columns(2)
            c_a.write(f"**Minimum :** {stats['min']:.2f} | **Maximum :** {stats['max']:.2f}")
            c_a.write(f"**Q1 (25%) :** {stats['25%']:.2f} | **Q3 (75%) :** {stats['75%']:.2f}")
            mode_val = sub['rendement'].mode()
            c_b.write(f"**Mode :** {mode_val[0] if not mode_val.empty else 'N/A'}")
            st.write("**Répartition des Fréquences :**")
            st.write(sub['rendement'].value_counts())

        st.divider()

        # BOUTONS DE VISUALISATION
        st.write("### 🖼️ Choisir une Visualisation")
        v_col1, v_col2, v_col3, v_col4 = st.columns(4)
        if v_col1.button("📊 Histogramme"): st.session_state.viz_mode = 'Histo'
        if v_col2.button("📈 Courbe"): st.session_state.viz_mode = 'Courbe'
        if v_col3.button("🥧 Répartition"): st.session_state.viz_mode = 'Cercle'
        if v_col4.button("🗺️ Top Zones"): st.session_state.viz_mode = 'Zones'

        st.markdown('<div class="card">', unsafe_allow_html=True)
        if st.session_state.viz_mode == 'Histo':
            st.write("#### Distribution des Rendements (Histogramme)")
            st.bar_chart(sub['rendement'].value_counts().sort_index())
            
        elif st.session_state.viz_mode == 'Courbe':
            st.write("#### Évolution par Saison (Comparaison)")
            evol_s = sub.groupby('type_saison')['rendement'].mean().reindex(TYPES_SAISONS)
            st.line_chart(evol_s)
            st.write("#### Évolution Temporelle")
            st.area_chart(sub.groupby('saison')['rendement'].mean())
            
        elif st.session_state.viz_mode == 'Cercle':
            st.write("#### Répartition de la Production par Région")
            st.bar_chart(sub.groupby('region')['quantite'].sum())
            
        elif st.session_state.viz_mode == 'Zones':
            st.write("#### Zones les plus productives (Rendement Moyen)")
            top_zones = sub.groupby('region')['rendement'].mean().sort_values(ascending=False)
            st.table(top_zones)
        st.markdown('</div>', unsafe_allow_html=True)

    if st.button("⬅️ Retour Accueil"): navigate_to('Accueil')

# --- SIDEBAR ---
with st.sidebar:
    st.write(f"📅 Session : {dt.date.today()}")
    st.info("Déployé avec succès sur SQLite")