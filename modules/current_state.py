"""
Current State Dashboard Module
Displays net worth breakdown, asset allocation, and key metrics
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import json
from database.db_manager import DatabaseManager

class CurrentStateDashboard:
    """Current portfolio state visualization"""
    
    def __init__(self):
        self.db = DatabaseManager()
    
    def display_net_worth_overview(self):
        """Display net worth overview with key metrics"""
        
        st.header("📊 Vue d'Ensemble du Patrimoine")
        
        # Get net worth data
        net_worth = self.db.get_net_worth()
        cash_flow = self.db.get_annual_cash_flow()
        
        # Create metrics columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Patrimoine Net",
                value=f"€{net_worth['net_worth']:,.0f}",
                delta=None
            )
        
        with col2:
            st.metric(
                label="Total Actifs",
                value=f"€{net_worth['total_assets']:,.0f}",
                delta=None
            )
        
        with col3:
            st.metric(
                label="Total Passifs",
                value=f"€{net_worth['total_liabilities']:,.0f}",
                delta=None
            )
        
        with col4:
            st.metric(
                label="Cash Flow Annuel",
                value=f"€{cash_flow['net_cash_flow']:,.0f}",
                delta=None
            )
        
        # Additional metrics
        col5, col6, col7, col8 = st.columns(4)
        
        with col5:
            debt_ratio = net_worth['total_liabilities'] / net_worth['total_assets'] if net_worth['total_assets'] > 0 else 0
            st.metric(
                label="Ratio d'Endettement",
                value=f"{debt_ratio:.1%}",
                delta=None
            )
        
        with col6:
            liquidity_ratio = self._calculate_liquidity_ratio()
            st.metric(
                label="Ratio de Liquidité",
                value=f"{liquidity_ratio:.1%}",
                delta=None
            )
        
        with col7:
            annual_yield = self._calculate_portfolio_yield()
            st.metric(
                label="Rendement Annuel",
                value=f"{annual_yield:.1%}",
                delta=None
            )
        
        with col8:
            diversification_score = self._calculate_diversification_score()
            st.metric(
                label="Score Diversification",
                value=f"{diversification_score:.1f}/10",
                delta=None
            )
    
    def display_asset_allocation(self):
        """Display asset allocation pie charts"""
        
        st.subheader("📈 Répartition des Actifs")
        
        # Get assets data
        assets = self.db.get_assets()
        
        # Create asset allocation data
        asset_data = []
        for asset in assets:
            asset_data.append({
                'name': asset['name'],
                'value': asset['current_value'],
                'type': asset['asset_type'],
                'yield': asset['annual_yield']
            })
        
        df_assets = pd.DataFrame(asset_data)
        
        # Group by asset type
        asset_by_type = df_assets.groupby('type')['value'].sum().reset_index()
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Asset allocation by type
            fig_type = px.pie(
                asset_by_type, 
                values='value', 
                names='type',
                title="Répartition par Type d'Actif",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig_type.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_type, use_container_width=True)
        
        with col2:
            # Top 10 assets
            top_assets = df_assets.nlargest(10, 'value')
            fig_top = px.bar(
                top_assets,
                x='value',
                y='name',
                orientation='h',
                title="Top 10 Actifs par Valeur",
                color='type',
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig_top.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig_top, use_container_width=True)
    
    def display_ownership_breakdown(self):
        """Display ownership breakdown by family member"""
        
        st.subheader("👥 Répartition par Propriétaire")
        
        # Get assets with ownership data
        assets = self.db.get_assets()
        
        ownership_data = []
        for asset in assets:
            if asset['owner_percentages']:
                try:
                    ownership = json.loads(asset['owner_percentages'])
                    for owner, percentage in ownership.items():
                        ownership_data.append({
                            'owner': owner,
                            'asset_name': asset['name'],
                            'asset_type': asset['asset_type'],
                            'value': asset['current_value'] * (percentage / 100),
                            'percentage': percentage
                        })
                except:
                    pass
        
        if ownership_data:
            df_ownership = pd.DataFrame(ownership_data)
            
            # Aggregate by owner
            owner_totals = df_ownership.groupby('owner')['value'].sum().reset_index()
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Ownership pie chart
                fig_owner = px.pie(
                    owner_totals,
                    values='value',
                    names='owner',
                    title="Patrimoine par Propriétaire",
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig_owner.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_owner, use_container_width=True)
            
            with col2:
                # Detailed ownership table
                st.write("**Détail par Propriétaire**")
                owner_detail = df_ownership.groupby(['owner', 'asset_type'])['value'].sum().reset_index()
                owner_pivot = owner_detail.pivot(index='owner', columns='asset_type', values='value').fillna(0)
                st.dataframe(owner_pivot.style.format('€{:,.0f}'))
    
    def display_liabilities_analysis(self):
        """Display liabilities analysis"""
        
        st.subheader("💳 Analyse des Passifs")
        
        # Get liabilities data
        liabilities = self.db.get_liabilities()
        
        if not liabilities:
            st.info("Aucun passif enregistré")
            return
        
        # Create liabilities data
        liability_data = []
        for liability in liabilities:
            liability_data.append({
                'name': liability['name'],
                'outstanding_amount': liability['outstanding_amount'],
                'monthly_payment': liability['monthly_payment'] or 0,
                'annual_payment': (liability['monthly_payment'] or 0) * 12,
                'remaining_months': liability['remaining_months'] or 0,
                'interest_rate': liability['interest_rate'] or 0,
                'type': liability['liability_type']
            })
        
        df_liabilities = pd.DataFrame(liability_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Liabilities by type
            liability_by_type = df_liabilities.groupby('type')['outstanding_amount'].sum().reset_index()
            
            fig_type = px.pie(
                liability_by_type,
                values='outstanding_amount',
                names='type',
                title="Répartition des Dettes par Type",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig_type.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_type, use_container_width=True)
        
        with col2:
            # Monthly payments breakdown
            fig_payments = px.bar(
                df_liabilities,
                x='name',
                y='monthly_payment',
                title="Mensualités par Dette",
                color='type',
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig_payments.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig_payments, use_container_width=True)
        
        # Liabilities summary table
        st.write("**Résumé des Passifs**")
        summary_data = []
        for _, liability in df_liabilities.iterrows():
            summary_data.append({
                'Dette': liability['name'],
                'Montant Restant': f"€{liability['outstanding_amount']:,.0f}",
                'Mensualité': f"€{liability['monthly_payment']:,.0f}",
                'Taux': f"{liability['interest_rate']:.1%}",
                'Mois Restants': liability['remaining_months'],
                'Type': liability['type']
            })
        
        st.dataframe(pd.DataFrame(summary_data), use_container_width=True)
    
    def display_income_breakdown(self):
        """Display income breakdown by source and owner"""
        
        st.subheader("💰 Répartition des Revenus")
        
        # Get income streams
        income_streams = self.db.get_income_streams()
        
        if not income_streams:
            st.info("Aucun revenu enregistré")
            return
        
        # Create income data
        income_data = []
        for stream in income_streams:
            income_data.append({
                'name': stream['name'],
                'owner': stream['owner'],
                'source': stream['source'],
                'annual_amount': stream['annual_amount'],
                'income_type': stream['income_type'],
                'taxable': stream['taxable'],
                'social_charges': stream['social_charges']
            })
        
        df_income = pd.DataFrame(income_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Income by owner
            income_by_owner = df_income.groupby('owner')['annual_amount'].sum().reset_index()
            
            fig_owner = px.pie(
                income_by_owner,
                values='annual_amount',
                names='owner',
                title="Revenus par Propriétaire",
                color_discrete_sequence=px.colors.qualitative.Pastel1
            )
            fig_owner.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_owner, use_container_width=True)
        
        with col2:
            # Income by type
            income_by_type = df_income.groupby('income_type')['annual_amount'].sum().reset_index()
            
            fig_type = px.bar(
                income_by_type,
                x='income_type',
                y='annual_amount',
                title="Revenus par Type",
                color='income_type',
                color_discrete_sequence=px.colors.qualitative.Set1
            )
            fig_type.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig_type, use_container_width=True)
        
        # Income details table
        st.write("**Détail des Revenus**")
        income_detail = df_income[['name', 'owner', 'source', 'annual_amount', 'income_type', 'taxable', 'social_charges']].copy()
        income_detail['annual_amount'] = income_detail['annual_amount'].apply(lambda x: f"€{x:,.0f}")
        income_detail['taxable'] = income_detail['taxable'].apply(lambda x: "Oui" if x else "Non")
        income_detail['social_charges'] = income_detail['social_charges'].apply(lambda x: "Oui" if x else "Non")
        
        st.dataframe(income_detail, use_container_width=True)
    
    def _calculate_liquidity_ratio(self) -> float:
        """Calculate liquidity ratio (liquid assets / total assets)"""
        assets = self.db.get_assets()
        liquid_assets = sum(asset['current_value'] for asset in assets 
                          if asset['asset_type'] in ['Liquidités', 'Bourse'])
        total_assets = sum(asset['current_value'] for asset in assets)
        
        return liquid_assets / total_assets if total_assets > 0 else 0
    
    def _calculate_portfolio_yield(self) -> float:
        """Calculate weighted average portfolio yield"""
        assets = self.db.get_assets()
        total_value = sum(asset['current_value'] for asset in assets)
        
        if total_value == 0:
            return 0
        
        weighted_yield = sum(asset['current_value'] * asset['annual_yield'] for asset in assets)
        return weighted_yield / total_value
    
    def _calculate_diversification_score(self) -> float:
        """Calculate diversification score (0-10)"""
        assets = self.db.get_assets()
        
        if not assets:
            return 0
        
        # Count asset types
        asset_types = {}
        for asset in assets:
            asset_type = asset['asset_type']
            asset_types[asset_type] = asset_types.get(asset_type, 0) + 1
        
        # Calculate Herfindahl index (concentration measure)
        total_assets = len(assets)
        herfindahl = sum((count / total_assets) ** 2 for count in asset_types.values())
        
        # Convert to diversification score (0-10)
        diversification_score = (1 - herfindahl) * 10
        
        return diversification_score
    
    def display_dashboard(self):
        """Display complete current state dashboard"""
        
        # Net worth overview
        self.display_net_worth_overview()
        
        st.divider()
        
        # Asset allocation
        self.display_asset_allocation()
        
        st.divider()
        
        # Ownership breakdown
        self.display_ownership_breakdown()
        
        st.divider()
        
        # Liabilities analysis
        self.display_liabilities_analysis()
        
        st.divider()
        
        # Income breakdown
        self.display_income_breakdown()

