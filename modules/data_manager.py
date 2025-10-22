"""
Data Management Module
Add, edit, delete assets, liabilities, income streams, and family members
"""

import streamlit as st
import pandas as pd
import json
from datetime import datetime, date
from database.db_manager import DatabaseManager

class DataManager:
    """Data management interface for patrimoine database"""
    
    def __init__(self):
        self.db = DatabaseManager()
    
    def display_data_management_dashboard(self):
        """Display main data management interface"""
        
        st.header("⚙️ Gestion des Données")
        
        # Create tabs for different data types
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "🏠 Actifs", 
            "💳 Passifs", 
            "💰 Revenus", 
            "👥 Famille", 
            "📊 Scénarios"
        ])
        
        with tab1:
            self.display_assets_management()
        
        with tab2:
            self.display_liabilities_management()
        
        with tab3:
            self.display_income_management()
        
        with tab4:
            self.display_family_management()
        
        with tab5:
            self.display_scenarios_management()
    
    def display_assets_management(self):
        """Display assets management interface"""
        
        st.subheader("🏠 Gestion des Actifs")
        
        # Display current assets
        assets = self.db.get_assets()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("**Actifs Actuels**")
            if assets:
                df_assets = pd.DataFrame(assets)
                # Format for display
                display_df = df_assets[['name', 'asset_type', 'current_value', 'annual_yield', 'notes']].copy()
                display_df['current_value'] = display_df['current_value'].apply(lambda x: f"€{x:,.0f}")
                display_df['annual_yield'] = display_df['annual_yield'].apply(lambda x: f"{x:.1%}")
                st.dataframe(display_df, use_container_width=True)
            else:
                st.info("Aucun actif enregistré")
        
        with col2:
            st.write("**Actions Rapides**")
            if st.button("➕ Nouvel Actif", key="add_asset_btn"):
                st.session_state['show_add_asset'] = True
            
            if st.button("📊 Statistiques", key="assets_stats_btn"):
                total_value = sum(asset['current_value'] for asset in assets)
                st.metric("Valeur Totale", f"€{total_value:,.0f}")
                st.metric("Nombre d'Actifs", len(assets))
        
        # Add/Edit asset form
        if st.session_state.get('show_add_asset', False) or st.session_state.get('edit_asset_id'):
            self.display_asset_form()
        
        # Asset operations
        if assets:
            st.subheader("🔧 Opérations sur les Actifs")
            
            # Select asset to modify
            asset_names = [f"{asset['name']} (€{asset['current_value']:,.0f})" for asset in assets]
            selected_asset_name = st.selectbox("Sélectionner un actif:", asset_names)
            
            if selected_asset_name:
                selected_asset = next(asset for asset in assets 
                                    if f"{asset['name']} (€{asset['current_value']:,.0f})" == selected_asset_name)
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    if st.button("✏️ Modifier", key=f"edit_asset_{selected_asset['id']}"):
                        st.session_state['edit_asset_id'] = selected_asset['id']
                        st.rerun()
                
                with col2:
                    if st.button("📈 Mettre à Jour Valeur", key=f"update_value_asset_{selected_asset['id']}"):
                        st.session_state['update_value_asset_id'] = selected_asset['id']
                        st.rerun()
                
                with col3:
                    if st.button("🔄 Restructurer", key=f"restructure_asset_{selected_asset['id']}"):
                        st.session_state['restructure_asset_id'] = selected_asset['id']
                        st.rerun()
                
                with col4:
                    if st.button("🗑️ Supprimer", key=f"delete_asset_{selected_asset['id']}"):
                        st.session_state['delete_asset_id'] = selected_asset['id']
                        st.rerun()
        
        # Handle asset operations
        self.handle_asset_operations()
    
    def display_asset_form(self, asset_data=None):
        """Display asset add/edit form"""
        
        st.subheader("📝 Formulaire Actif")
        
        with st.form("asset_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Nom de l'actif:", value=asset_data['name'] if asset_data else "")
                asset_type = st.selectbox(
                    "Type d'actif:",
                    ["Entreprise", "Immobilier", "Épargne Retraite", "Épargne Salariale", 
                     "Assurance Vie", "Liquidités", "Bourse", "Véhicule", "Crypto", "Autre"],
                    index=0 if not asset_data else ["Entreprise", "Immobilier", "Épargne Retraite", "Épargne Salariale", 
                     "Assurance Vie", "Liquidités", "Bourse", "Véhicule", "Crypto", "Autre"].index(asset_data['asset_type'])
                )
                current_value = st.number_input(
                    "Valeur actuelle (€):",
                    min_value=0.0,
                    value=asset_data['current_value'] if asset_data else 0.0,
                    step=1000.0
                )
                acquisition_value = st.number_input(
                    "Valeur d'acquisition (€):",
                    min_value=0.0,
                    value=asset_data['acquisition_value'] if asset_data else 0.0,
                    step=1000.0
                )
            
            with col2:
                acquisition_date = st.date_input(
                    "Date d'acquisition:",
                    value=datetime.strptime(asset_data['acquisition_date'], '%Y-%m-%d').date() if asset_data and asset_data['acquisition_date'] else None
                )
                annual_yield = st.number_input(
                    "Rendement annuel (%):",
                    min_value=0.0,
                    max_value=100.0,
                    value=asset_data['annual_yield'] * 100 if asset_data else 0.0,
                    step=0.1
                ) / 100
                
                # Ownership structure
                st.write("**Structure de propriété:**")
                ownership_type = st.selectbox(
                    "Type de propriété:",
                    ["Nom propre", "SCI IR", "SCI IS", "SARL", "Autre"],
                    index=0 if not asset_data else ["Nom propre", "SCI IR", "SCI IS", "SARL", "Autre"].index(asset_data['ownership_structure']) if asset_data['ownership_structure'] else 0
                )
                
                # Owner percentages
                st.write("**Pourcentages de propriété:**")
                jean_percent = st.slider("Jean de Bonneval (%)", 0, 100, 50)
                anne_percent = st.slider("Anne de Bonneval (%)", 0, 100, 50)
                
                # Ensure percentages add up to 100
                remaining_percent = 100 - jean_percent - anne_percent
                if remaining_percent != 0:
                    st.warning(f"Pourcentages restants: {remaining_percent}%")
                
                owner_percentages = json.dumps({
                    "Jean de Bonneval": jean_percent,
                    "Anne de Bonneval": anne_percent
                })
            
            notes = st.text_area(
                "Notes:",
                value=asset_data['notes'] if asset_data else "",
                height=100
            )
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                submitted = st.form_submit_button("💾 Sauvegarder")
            
            with col2:
                if st.form_submit_button("❌ Annuler"):
                    st.session_state['show_add_asset'] = False
                    st.session_state['edit_asset_id'] = None
                    st.rerun()
            
            if submitted:
                if asset_data:
                    # Update existing asset
                    self.db.update_asset(
                        asset_data['id'],
                        name=name,
                        asset_type=asset_type,
                        current_value=current_value,
                        acquisition_value=acquisition_value,
                        acquisition_date=acquisition_date.strftime('%Y-%m-%d') if acquisition_date else None,
                        ownership_structure=ownership_type,
                        owner_percentages=owner_percentages,
                        annual_yield=annual_yield,
                        notes=notes
                    )
                    st.success("Mise à jour de l'actif réussie!")
                else:
                    # Add new asset
                    asset_id = self.db.add_asset(
                        name=name,
                        asset_type=asset_type,
                        current_value=current_value,
                        acquisition_value=acquisition_value,
                        acquisition_date=acquisition_date.strftime('%Y-%m-%d') if acquisition_date else None,
                        ownership_structure=ownership_type,
                        owner_percentages=owner_percentages,
                        annual_yield=annual_yield,
                        notes=notes
                    )
                    st.success(f"Actif '{name}' ajouté avec l'ID {asset_id}!")
                
                st.session_state['show_add_asset'] = False
                st.session_state['edit_asset_id'] = None
                st.rerun()
    
    def display_liabilities_management(self):
        """Display liabilities management interface"""
        
        st.subheader("💳 Gestion des Passifs")
        
        # Display current liabilities
        liabilities = self.db.get_liabilities()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("**Passifs Actuels**")
            if liabilities:
                df_liabilities = pd.DataFrame(liabilities)
                # Format for display
                display_df = df_liabilities[['name', 'liability_type', 'outstanding_amount', 'monthly_payment', 'remaining_months', 'interest_rate']].copy()
                display_df['outstanding_amount'] = display_df['outstanding_amount'].apply(lambda x: f"€{x:,.0f}")
                display_df['monthly_payment'] = display_df['monthly_payment'].apply(lambda x: f"€{x:,.0f}" if x else "N/A")
                display_df['interest_rate'] = display_df['interest_rate'].apply(lambda x: f"{x:.1%}" if x else "N/A")
                st.dataframe(display_df, use_container_width=True)
            else:
                st.info("Aucun passif enregistré")
        
        with col2:
            st.write("**Actions Rapides**")
            if st.button("➕ Nouveau Passif", key="add_liability_btn"):
                st.session_state['show_add_liability'] = True
            
            if st.button("📊 Statistiques", key="liabilities_stats_btn"):
                total_debt = sum(liability['outstanding_amount'] for liability in liabilities)
                monthly_payments = sum((liability['monthly_payment'] or 0) for liability in liabilities)
                st.metric("Dette Totale", f"€{total_debt:,.0f}")
                st.metric("Mensualités", f"€{monthly_payments:,.0f}")
        
        # Add/Edit liability form
        if st.session_state.get('show_add_liability', False) or st.session_state.get('edit_liability_id'):
            self.display_liability_form()
        
        # Liability operations
        if liabilities:
            st.subheader("🔧 Opérations sur les Passifs")
            
            # Select liability to modify
            liability_names = [f"{liability['name']} (€{liability['outstanding_amount']:,.0f})" for liability in liabilities]
            selected_liability_name = st.selectbox("Sélectionner un passif:", liability_names, key="liability_selector")
            
            if selected_liability_name:
                selected_liability = next(liability for liability in liabilities 
                                        if f"{liability['name']} (€{liability['outstanding_amount']:,.0f})" == selected_liability_name)
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    if st.button("✏️ Modifier", key=f"edit_liability_{selected_liability['id']}"):
                        st.session_state['edit_liability_id'] = selected_liability['id']
                        st.rerun()
                
                with col2:
                    if st.button("💰 Remboursement", key=f"repay_liability_{selected_liability['id']}"):
                        st.session_state['repay_liability_id'] = selected_liability['id']
                        st.rerun()
                
                with col3:
                    if st.button("🔄 Refinancement", key=f"refinance_liability_{selected_liability['id']}"):
                        st.session_state['refinance_liability_id'] = selected_liability['id']
                        st.rerun()
                
                with col4:
                    if st.button("🗑️ Supprimer", key=f"delete_liability_{selected_liability['id']}"):
                        st.session_state['delete_liability_id'] = selected_liability['id']
                        st.rerun()
        
        # Handle liability operations
        self.handle_liability_operations()
    
    def display_liability_form(self, liability_data=None):
        """Display liability add/edit form"""
        
        st.subheader("📝 Formulaire Passif")
        
        with st.form("liability_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Nom du passif:", value=liability_data['name'] if liability_data else "")
                liability_type = st.selectbox(
                    "Type de passif:",
                    ["Prêt Immobilier", "Prêt Consommation", "Crédit Auto", "Découvert", "Autre"],
                    index=0 if not liability_data else ["Prêt Immobilier", "Prêt Consommation", "Crédit Auto", "Découvert", "Autre"].index(liability_data['liability_type'])
                )
                outstanding_amount = st.number_input(
                    "Montant restant dû (€):",
                    min_value=0.0,
                    value=liability_data['outstanding_amount'] if liability_data else 0.0,
                    step=1000.0
                )
                original_amount = st.number_input(
                    "Montant initial (€):",
                    min_value=0.0,
                    value=liability_data['original_amount'] if liability_data else 0.0,
                    step=1000.0
                )
            
            with col2:
                interest_rate = st.number_input(
                    "Taux d'intérêt (%):",
                    min_value=0.0,
                    max_value=20.0,
                    value=liability_data['interest_rate'] * 100 if liability_data and liability_data['interest_rate'] else 0.0,
                    step=0.1
                ) / 100
                
                monthly_payment = st.number_input(
                    "Mensualité (€):",
                    min_value=0.0,
                    value=liability_data['monthly_payment'] if liability_data and liability_data['monthly_payment'] else 0.0,
                    step=50.0
                )
                
                remaining_months = st.number_input(
                    "Mois restants:",
                    min_value=0,
                    value=liability_data['remaining_months'] if liability_data and liability_data['remaining_months'] else 0,
                    step=1
                )
                
                start_date = st.date_input(
                    "Date de début:",
                    value=datetime.strptime(liability_data['start_date'], '%Y-%m-%d').date() if liability_data and liability_data['start_date'] else None
                )
            
            # Ownership structure
            st.write("**Structure de propriété:**")
            ownership_type = st.selectbox(
                "Type de propriété:",
                ["Nom propre", "SCI IR", "SCI IS", "SARL", "Autre"],
                index=0 if not liability_data else ["Nom propre", "SCI IR", "SCI IS", "SARL", "Autre"].index(liability_data['ownership_structure']) if liability_data['ownership_structure'] else 0
            )
            
            # Owner percentages
            st.write("**Pourcentages de propriété:**")
            jean_percent = st.slider("Jean de Bonneval (%)", 0, 100, 50, key="liability_jean")
            anne_percent = st.slider("Anne de Bonneval (%)", 0, 100, 50, key="liability_anne")
            
            owner_percentages = json.dumps({
                "Jean de Bonneval": jean_percent,
                "Anne de Bonneval": anne_percent
            })
            
            notes = st.text_area(
                "Notes:",
                value=liability_data['notes'] if liability_data else "",
                height=100,
                key="liability_notes"
            )
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                submitted = st.form_submit_button("💾 Sauvegarder")
            
            with col2:
                if st.form_submit_button("❌ Annuler"):
                    st.session_state['show_add_liability'] = False
                    st.session_state['edit_liability_id'] = None
                    st.rerun()
            
            if submitted:
                if liability_data:
                    # Update existing liability
                    self.db.update_liability(
                        liability_data['id'],
                        name=name,
                        liability_type=liability_type,
                        outstanding_amount=outstanding_amount,
                        original_amount=original_amount,
                        interest_rate=interest_rate,
                        monthly_payment=monthly_payment,
                        remaining_months=remaining_months,
                        start_date=start_date.strftime('%Y-%m-%d') if start_date else None,
                        ownership_structure=ownership_type,
                        owner_percentages=owner_percentages,
                        notes=notes
                    )
                    st.success("Mise à jour du passif réussie!")
                else:
                    # Add new liability
                    liability_id = self.db.add_liability(
                        name=name,
                        liability_type=liability_type,
                        outstanding_amount=outstanding_amount,
                        original_amount=original_amount,
                        interest_rate=interest_rate,
                        monthly_payment=monthly_payment,
                        remaining_months=remaining_months,
                        start_date=start_date.strftime('%Y-%m-%d') if start_date else None,
                        ownership_structure=ownership_type,
                        owner_percentages=owner_percentages,
                        notes=notes
                    )
                    st.success(f"Passif '{name}' ajouté avec l'ID {liability_id}!")
                
                st.session_state['show_add_liability'] = False
                st.session_state['edit_liability_id'] = None
                st.rerun()
    
    def display_income_management(self):
        """Display income streams management interface"""
        
        st.subheader("💰 Gestion des Revenus")
        
        # Display current income streams
        income_streams = self.db.get_income_streams()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("**Revenus Actuels**")
            if income_streams:
                df_income = pd.DataFrame(income_streams)
                # Format for display
                display_df = df_income[['name', 'owner', 'income_type', 'annual_amount', 'source']].copy()
                display_df['annual_amount'] = display_df['annual_amount'].apply(lambda x: f"€{x:,.0f}")
                st.dataframe(display_df, use_container_width=True)
            else:
                st.info("Aucun revenu enregistré")
        
        with col2:
            st.write("**Actions Rapides**")
            if st.button("➕ Nouveau Revenu", key="add_income_btn"):
                st.session_state['show_add_income'] = True
            
            if st.button("📊 Statistiques", key="income_stats_btn"):
                total_income = sum(stream['annual_amount'] for stream in income_streams)
                st.metric("Revenus Totaux", f"€{total_income:,.0f}")
                st.metric("Nombre de Sources", len(income_streams))
        
        # Add/Edit income form
        if st.session_state.get('show_add_income', False) or st.session_state.get('edit_income_id'):
            self.display_income_form()
    
    def display_income_form(self, income_data=None):
        """Display income add/edit form"""
        
        st.subheader("📝 Formulaire Revenu")
        
        with st.form("income_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Nom du revenu:", value=income_data['name'] if income_data else "")
                income_type = st.selectbox(
                    "Type de revenu:",
                    ["Salaire", "Profession Libérale", "Dividendes", "Revenus Fonciers", "Auto-Entrepreneur", "Autre"],
                    index=0 if not income_data else ["Salaire", "Profession Libérale", "Dividendes", "Revenus Fonciers", "Auto-Entrepreneur", "Autre"].index(income_data['income_type'])
                )
                annual_amount = st.number_input(
                    "Montant annuel (€):",
                    min_value=0.0,
                    value=income_data['annual_amount'] if income_data else 0.0,
                    step=1000.0
                )
                source = st.text_input("Source:", value=income_data['source'] if income_data else "")
            
            with col2:
                owner = st.selectbox(
                    "Propriétaire:",
                    ["Jean de Bonneval", "Anne de Bonneval", "Casimir de Bonneval", "Masha de Bonneval", "Poppy de Bonneval", "Pénélope de Bonneval"],
                    index=0 if not income_data else ["Jean de Bonneval", "Anne de Bonneval", "Casimir de Bonneval", "Masha de Bonneval", "Poppy de Bonneval", "Pénélope de Bonneval"].index(income_data['owner'])
                )
                
                taxable = st.checkbox("Imposable", value=income_data['taxable'] if income_data else True)
                social_charges = st.checkbox("Charges Sociales", value=income_data['social_charges'] if income_data else True)
                
                notes = st.text_area(
                    "Notes:",
                    value=income_data['notes'] if income_data else "",
                    height=100
                )
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                submitted = st.form_submit_button("💾 Sauvegarder")
            
            with col2:
                if st.form_submit_button("❌ Annuler"):
                    st.session_state['show_add_income'] = False
                    st.session_state['edit_income_id'] = None
                    st.rerun()
            
            if submitted:
                if income_data:
                    # Update existing income
                    self.db.update_income_stream(
                        income_data['id'],
                        name=name,
                        income_type=income_type,
                        annual_amount=annual_amount,
                        source=source,
                        owner=owner,
                        taxable=taxable,
                        social_charges=social_charges,
                        notes=notes
                    )
                    st.success("Mise à jour du revenu réussie!")
                else:
                    # Add new income
                    income_id = self.db.add_income_stream(
                        name=name,
                        income_type=income_type,
                        annual_amount=annual_amount,
                        source=source,
                        owner=owner,
                        taxable=taxable,
                        social_charges=social_charges,
                        notes=notes
                    )
                    st.success(f"Revenu '{name}' ajouté avec l'ID {income_id}!")
                
                st.session_state['show_add_income'] = False
                st.session_state['edit_income_id'] = None
                st.rerun()
    
    def display_family_management(self):
        """Display family members management interface"""
        
        st.subheader("👥 Gestion de la Famille")
        
        # Display current family members
        family_members = self.db.get_family_members()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("**Membres de la Famille**")
            if family_members:
                df_family = pd.DataFrame(family_members)
                # Format for display
                display_df = df_family[['name', 'role', 'age', 'status', 'fiscal_status']].copy()
                st.dataframe(display_df, use_container_width=True)
            else:
                st.info("Aucun membre de famille enregistré")
        
        with col2:
            st.write("**Actions Rapides**")
            if st.button("➕ Nouveau Membre", key="add_family_btn"):
                st.session_state['show_add_family'] = True
            
            if st.button("📊 Statistiques", key="family_stats_btn"):
                st.metric("Nombre de Membres", len(family_members))
                adults = len([m for m in family_members if m['age'] >= 18])
                st.metric("Adultes", adults)
    
    def display_scenarios_management(self):
        """Display scenarios management interface"""
        
        st.subheader("📊 Gestion des Scénarios")
        
        # Display current scenarios
        scenarios = self.db.get_scenarios()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("**Scénarios Actuels**")
            if scenarios:
                df_scenarios = pd.DataFrame(scenarios)
                # Format for display
                display_df = df_scenarios[['name', 'description', 'is_active', 'created_at']].copy()
                display_df['is_active'] = display_df['is_active'].apply(lambda x: "✅" if x else "❌")
                st.dataframe(display_df, use_container_width=True)
            else:
                st.info("Aucun scénario enregistré")
        
        with col2:
            st.write("**Actions Rapides**")
            if st.button("➕ Nouveau Scénario", key="add_scenario_btn"):
                st.session_state['show_add_scenario'] = True
            
            if st.button("📊 Statistiques", key="scenarios_stats_btn"):
                st.metric("Nombre de Scénarios", len(scenarios))
                active_scenarios = len([s for s in scenarios if s['is_active']])
                st.metric("Scénarios Actifs", active_scenarios)
    
    def handle_asset_operations(self):
        """Handle asset operations (update value, restructure, delete)"""
        
        # Update asset value
        if st.session_state.get('update_value_asset_id'):
            asset_id = st.session_state['update_value_asset_id']
            assets = self.db.get_assets()
            asset = next(a for a in assets if a['id'] == asset_id)
            
            st.subheader(f"📈 Mise à Jour Valeur - {asset['name']}")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Valeur actuelle:** €{asset['current_value']:,.0f}")
                new_value = st.number_input(
                    "Nouvelle valeur (€):",
                    min_value=0.0,
                    value=asset['current_value'],
                    step=1000.0
                )
            
            with col2:
                reason = st.selectbox(
                    "Raison de la modification:",
                    ["Réévaluation", "Vente partielle", "Achat", "Dépréciation", "Autre"]
                )
                notes = st.text_area("Notes:", height=100)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("💾 Confirmer", key=f"confirm_update_value_{asset_id}"):
                    self.db.update_asset_value(asset_id, new_value)
                    st.success(f"Valeur mise à jour: €{new_value:,.0f}")
                    st.session_state['update_value_asset_id'] = None
                    st.rerun()
            
            with col2:
                if st.button("❌ Annuler", key=f"cancel_update_value_{asset_id}"):
                    st.session_state['update_value_asset_id'] = None
                    st.rerun()
        
        # Restructure asset
        if st.session_state.get('restructure_asset_id'):
            asset_id = st.session_state['restructure_asset_id']
            assets = self.db.get_assets()
            asset = next(a for a in assets if a['id'] == asset_id)
            
            st.subheader(f"🔄 Restructuration - {asset['name']}")
            
            st.write("**Options de restructuration:**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("🏢 Vers Holding", key=f"holding_transfer_{asset_id}"):
                    st.info("Transfert vers holding familiale - Fonctionnalité en développement")
                
                if st.button("🏠 Vers SCI", key=f"sci_transfer_{asset_id}"):
                    st.info("Transfert vers SCI - Fonctionnalité en développement")
            
            with col2:
                if st.button("💰 Vente Partielle", key=f"partial_sale_{asset_id}"):
                    st.info("Vente partielle - Fonctionnalité en développement")
                
                if st.button("❌ Annuler", key=f"cancel_restructure_{asset_id}"):
                    st.session_state['restructure_asset_id'] = None
                    st.rerun()
        
        # Delete asset
        if st.session_state.get('delete_asset_id'):
            asset_id = st.session_state['delete_asset_id']
            assets = self.db.get_assets()
            asset = next(a for a in assets if a['id'] == asset_id)
            
            st.subheader(f"🗑️ Suppression - {asset['name']}")
            
            st.warning(f"⚠️ Êtes-vous sûr de vouloir supprimer l'actif '{asset['name']}' (€{asset['current_value']:,.0f})?")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("✅ Confirmer Suppression", key=f"confirm_delete_asset_{asset_id}"):
                    self.db.delete_asset(asset_id)
                    st.success("Actif supprimé!")
                    st.session_state['delete_asset_id'] = None
                    st.rerun()
            
            with col2:
                if st.button("❌ Annuler", key=f"cancel_delete_asset_{asset_id}"):
                    st.session_state['delete_asset_id'] = None
                    st.rerun()
    
    def handle_liability_operations(self):
        """Handle liability operations (repayment, refinancing, delete)"""
        
        # Repayment
        if st.session_state.get('repay_liability_id'):
            liability_id = st.session_state['repay_liability_id']
            liabilities = self.db.get_liabilities()
            liability = next(l for l in liabilities if l['id'] == liability_id)
            
            st.subheader(f"💰 Remboursement - {liability['name']}")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Montant restant:** €{liability['outstanding_amount']:,.0f}")
                st.write(f"**Mensualité:** €{liability['monthly_payment']:,.0f}")
                
                repayment_amount = st.number_input(
                    "Montant du remboursement (€):",
                    min_value=0.0,
                    max_value=liability['outstanding_amount'],
                    step=1000.0
                )
            
            with col2:
                repayment_type = st.selectbox(
                    "Type de remboursement:",
                    ["Remboursement partiel", "Remboursement total", "Remboursement anticipé"]
                )
                
                if repayment_type == "Remboursement anticipé":
                    st.info("⚠️ Vérifiez les pénalités de remboursement anticipé")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("💾 Confirmer Remboursement", key=f"confirm_repay_{liability_id}"):
                    new_outstanding = liability['outstanding_amount'] - repayment_amount
                    st.success(f"Remboursement effectué! Nouveau solde: €{new_outstanding:,.0f}")
                    st.session_state['repay_liability_id'] = None
                    st.rerun()
            
            with col2:
                if st.button("❌ Annuler", key=f"cancel_repay_{liability_id}"):
                    st.session_state['repay_liability_id'] = None
                    st.rerun()
        
        # Refinancing
        if st.session_state.get('refinance_liability_id'):
            liability_id = st.session_state['refinance_liability_id']
            liabilities = self.db.get_liabilities()
            liability = next(l for l in liabilities if l['id'] == liability_id)
            
            st.subheader(f"🔄 Refinancement - {liability['name']}")
            
            st.write("**Options de refinancement:**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📉 Réduction Taux", key=f"reduce_rate_{liability_id}"):
                    st.info("Négociation taux d'intérêt - Fonctionnalité en développement")
                
                if st.button("📅 Prolongation Durée", key=f"extend_duration_{liability_id}"):
                    st.info("Prolongation de la durée - Fonctionnalité en développement")
            
            with col2:
                if st.button("💰 Regroupement Crédits", key=f"consolidate_{liability_id}"):
                    st.info("Regroupement de crédits - Fonctionnalité en développement")
                
                if st.button("❌ Annuler", key=f"cancel_refinance_{liability_id}"):
                    st.session_state['refinance_liability_id'] = None
                    st.rerun()
    
    def display_dashboard(self):
        """Display complete data management dashboard"""
        self.display_data_management_dashboard()
