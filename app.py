"""
Patrimoine de Bonneval - Main Streamlit Application
Wealth management and tax optimization dashboard
"""

import streamlit as st
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Import modules
from modules.current_state import CurrentStateDashboard
from modules.cashflow import CashFlowAnalysis
from modules.scenario_builder import ScenarioBuilder
from modules.data_manager import DataManager
from utils.optimization_engine import OptimizationEngine

# Page configuration
st.set_page_config(
    page_title="Patrimoine de Bonneval",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .sidebar-header {
        font-size: 1.2rem;
        font-weight: bold;
        color: #2c3e50;
        margin-bottom: 1rem;
    }
    
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    
    .disclaimer {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 0.5rem;
        padding: 1rem;
        margin-top: 2rem;
        font-size: 0.9rem;
        color: #856404;
    }
</style>
""", unsafe_allow_html=True)

def check_database_exists():
    """Check if database exists and initialize if needed"""
    db_path = "database/patrimoine.db"
    if not os.path.exists(db_path):
        st.warning("⚠️ Base de données non trouvée. Initialisation en cours...")
        
        # Initialize database
        from database.init_db import init_database
        init_database()
        
        # Import initial data
        from data.import_data import import_initial_data
        import_initial_data()
        
        st.success("✅ Base de données initialisée avec succès!")
        st.rerun()

def display_header():
    """Display application header"""
    st.markdown('<h1 class="main-header">🏛️ Patrimoine de Bonneval</h1>', unsafe_allow_html=True)
    st.markdown("### Outil de Visualisation et d'Optimisation Patrimoniale")

def display_sidebar():
    """Display sidebar navigation"""
    st.sidebar.markdown('<div class="sidebar-header">📋 Navigation</div>', unsafe_allow_html=True)
    
    # Navigation options
    pages = {
        "📊 Vue d'Ensemble": "current_state",
        "💰 Cash Flow": "cashflow", 
        "🎯 Scénarios d'Optimisation": "scenarios",
        "💡 Recommandations": "recommendations",
        "📈 Projections": "projections",
        "⚙️ Gestion Données": "data_management",
        "🔧 Paramètres": "settings"
    }
    
    selected_page = st.sidebar.selectbox(
        "Sélectionner une page:",
        list(pages.keys()),
        index=0
    )
    
    return pages[selected_page]

def display_current_state():
    """Display current state dashboard"""
    dashboard = CurrentStateDashboard()
    dashboard.display_dashboard()

def display_cashflow():
    """Display cash flow analysis"""
    analysis = CashFlowAnalysis()
    analysis.display_dashboard()

def display_scenarios():
    """Display scenario builder"""
    builder = ScenarioBuilder()
    builder.display_dashboard()

def display_recommendations():
    """Display optimization recommendations"""
    engine = OptimizationEngine()
    engine.display_recommendations()

def display_projections():
    """Display projections (placeholder)"""
    st.header("📈 Projections Multi-Années")
    st.info("Module de projections en cours de développement...")
    
    # Placeholder content
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Timeline des Événements")
        timeline_data = {
            'Année': [2025, 2026, 2027, 2028, 2029],
            'Événement': [
                'Expiration Pinel',
                'Masha autonome',
                'Casimir expat potentiel',
                'Casimir expat confirmé',
                'Optimisation complète'
            ],
            'Impact': ['Modéré', 'Faible', 'Élevé', 'Élevé', 'Très élevé']
        }
        
        import pandas as pd
        df_timeline = pd.DataFrame(timeline_data)
        st.dataframe(df_timeline, use_container_width=True)
    
    with col2:
        st.subheader("Projections Patrimoine")
        st.write("Graphiques de projection en cours de développement...")

def display_data_management():
    """Display data management interface"""
    manager = DataManager()
    manager.display_dashboard()

def display_settings():
    """Display settings and data management"""
    st.header("⚙️ Paramètres & Données")
    
    # Database management
    st.subheader("🗄️ Gestion de la Base de Données")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Réinitialiser Base"):
            if st.button("Confirmer Réinitialisation", key="confirm_reset"):
                # Reset database
                from database.init_db import init_database
                from data.import_data import import_initial_data
                
                init_database()
                import_initial_data()
                st.success("Base de données réinitialisée!")
                st.rerun()
    
    with col2:
        if st.button("📊 Statistiques Base"):
            from database.db_manager import DatabaseManager
            db = DatabaseManager()
            
            # Get statistics
            assets = db.get_assets()
            liabilities = db.get_liabilities()
            income_streams = db.get_income_streams()
            scenarios = db.get_scenarios()
            
            st.write(f"**Actifs:** {len(assets)}")
            st.write(f"**Passifs:** {len(liabilities)}")
            st.write(f"**Revenus:** {len(income_streams)}")
            st.write(f"**Scénarios:** {len(scenarios)}")
    
    with col3:
        if st.button("💾 Sauvegarder Données"):
            st.info("Fonctionnalité de sauvegarde en cours de développement...")
    
    # Application settings
    st.subheader("🔧 Paramètres de l'Application")
    
    # Display preferences
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Préférences d'Affichage:**")
        show_currency_symbol = st.checkbox("Afficher symboles de devise", value=True)
        decimal_places = st.slider("Décimales affichées", 0, 2, 0)
        chart_theme = st.selectbox("Thème des graphiques", ["plotly", "plotly_white", "plotly_dark"])
    
    with col2:
        st.write("**Paramètres de Calcul:**")
        tax_year = st.selectbox("Année fiscale", [2024, 2025, 2026], index=0)
        inflation_rate = st.slider("Taux d'inflation (%)", 0.0, 5.0, 2.0, 0.1)
        growth_rate = st.slider("Taux de croissance patrimoine (%)", 0.0, 10.0, 3.0, 0.1)
    
    # Export options
    st.subheader("📤 Export des Données")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Export Excel"):
            st.info("Fonctionnalité d'export Excel en cours de développement...")
    
    with col2:
        if st.button("📄 Export PDF"):
            st.info("Fonctionnalité d'export PDF en cours de développement...")
    
    with col3:
        if st.button("📋 Export CSV"):
            st.info("Fonctionnalité d'export CSV en cours de développement...")

def display_disclaimer():
    """Display legal disclaimer"""
    st.markdown("""
    <div class="disclaimer">
        <strong>⚠️ Avertissement Légal:</strong><br>
        Cet outil est destiné à un usage personnel d'exploration patrimoniale uniquement. 
        Il ne constitue pas un conseil fiscal, juridique ou financier professionnel. 
        Toute décision d'optimisation fiscale doit être validée par un professionnel qualifié.
    </div>
    """, unsafe_allow_html=True)

def main():
    """Main application function"""
    
    # Check database
    check_database_exists()
    
    # Display header
    display_header()
    
    # Display sidebar and get selected page
    selected_page = display_sidebar()
    
    # Display selected page content
    if selected_page == "current_state":
        display_current_state()
    elif selected_page == "cashflow":
        display_cashflow()
    elif selected_page == "scenarios":
        display_scenarios()
    elif selected_page == "recommendations":
        display_recommendations()
    elif selected_page == "projections":
        display_projections()
    elif selected_page == "data_management":
        display_data_management()
    elif selected_page == "settings":
        display_settings()
    
    # Display disclaimer
    display_disclaimer()
    
    # Sidebar footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Version:** 1.0.0")
    st.sidebar.markdown("**Dernière mise à jour:** 2024")
    st.sidebar.markdown("**Développé pour:** Famille de Bonneval")

if __name__ == "__main__":
    main()
