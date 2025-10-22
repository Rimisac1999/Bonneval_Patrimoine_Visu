"""
Cash Flow Analysis Module
Displays income/expense breakdown and waterfall charts
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import json
from database.db_manager import DatabaseManager
from utils.tax_calculator import FrenchTaxCalculator

class CashFlowAnalysis:
    """Cash flow analysis and visualization"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.tax_calculator = FrenchTaxCalculator()
    
    def display_cash_flow_overview(self):
        """Display cash flow overview with key metrics"""
        
        st.header("💰 Analyse du Cash Flow")
        
        # Get cash flow data
        cash_flow = self.db.get_annual_cash_flow()
        income_streams = self.db.get_income_streams()
        liabilities = self.db.get_liabilities()
        
        # Calculate tax burden
        tax_burden = self._calculate_total_tax_burden()
        
        # Create metrics columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Revenus Bruts",
                value=f"€{cash_flow['total_income']:,.0f}",
                delta=None
            )
        
        with col2:
            st.metric(
                label="Charges Déductibles",
                value=f"€{cash_flow['total_debt_payments']:,.0f}",
                delta=None
            )
        
        with col3:
            st.metric(
                label="Impôts & Charges",
                value=f"€{tax_burden['total_tax']:,.0f}",
                delta=None
            )
        
        with col4:
            net_after_tax = cash_flow['total_income'] - cash_flow['total_debt_payments'] - tax_burden['total_tax']
            st.metric(
                label="Cash Flow Net",
                value=f"€{net_after_tax:,.0f}",
                delta=None
            )
    
    def display_waterfall_chart(self):
        """Display cash flow waterfall chart"""
        
        st.subheader("🌊 Waterfall du Cash Flow")
        
        # Get data
        income_streams = self.db.get_income_streams()
        liabilities = self.db.get_liabilities()
        tax_burden = self._calculate_total_tax_burden()
        
        # Calculate components
        total_income = sum(stream['annual_amount'] for stream in income_streams)
        total_debt_payments = sum((liability['monthly_payment'] or 0) * 12 for liability in liabilities)
        
        # Create waterfall data
        waterfall_data = [
            {'category': 'Revenus Bruts', 'amount': total_income, 'type': 'positive'},
            {'category': 'Charges Déductibles', 'amount': -total_debt_payments, 'type': 'negative'},
            {'category': 'Impôts sur le Revenu', 'amount': -tax_burden['total_ir_tax'], 'type': 'negative'},
            {'category': 'Charges Sociales', 'amount': -tax_burden['total_social_charges'], 'type': 'negative'},
            {'category': 'Cash Flow Net', 'amount': total_income - total_debt_payments - tax_burden['total_tax'], 'type': 'net'}
        ]
        
        df_waterfall = pd.DataFrame(waterfall_data)
        
        # Create waterfall chart
        fig = go.Figure()
        
        # Calculate cumulative values for waterfall
        cumulative = 0
        for i, row in df_waterfall.iterrows():
            if row['type'] == 'positive':
                fig.add_trace(go.Bar(
                    name=row['category'],
                    x=[row['category']],
                    y=[row['amount']],
                    marker_color='green',
                    text=[f"€{row['amount']:,.0f}"],
                    textposition='auto'
                ))
                cumulative += row['amount']
            elif row['type'] == 'negative':
                fig.add_trace(go.Bar(
                    name=row['category'],
                    x=[row['category']],
                    y=[row['amount']],
                    marker_color='red',
                    text=[f"€{row['amount']:,.0f}"],
                    textposition='auto'
                ))
                cumulative += row['amount']
            else:  # net
                fig.add_trace(go.Bar(
                    name=row['category'],
                    x=[row['category']],
                    y=[row['amount']],
                    marker_color='blue',
                    text=[f"€{row['amount']:,.0f}"],
                    textposition='auto'
                ))
        
        fig.update_layout(
            title="Waterfall du Cash Flow Annuel",
            xaxis_title="Catégorie",
            yaxis_title="Montant (€)",
            showlegend=False,
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def display_income_breakdown(self):
        """Display detailed income breakdown"""
        
        st.subheader("📈 Détail des Revenus")
        
        # Get income streams
        income_streams = self.db.get_income_streams()
        
        # Group by owner
        income_by_owner = {}
        for stream in income_streams:
            owner = stream['owner']
            if owner not in income_by_owner:
                income_by_owner[owner] = []
            income_by_owner[owner].append(stream)
        
        # Create tabs for each owner
        tabs = st.tabs(list(income_by_owner.keys()))
        
        for i, (owner, streams) in enumerate(income_by_owner.items()):
            with tabs[i]:
                # Calculate tax burden for this owner
                tax_result = self.tax_calculator.calculate_total_tax_burden(owner, streams)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Income pie chart
                    income_data = [{'name': s['name'], 'amount': s['annual_amount']} for s in streams]
                    df_income = pd.DataFrame(income_data)
                    
                    fig = px.pie(
                        df_income,
                        values='amount',
                        names='name',
                        title=f"Revenus de {owner}",
                        color_discrete_sequence=px.colors.qualitative.Set3
                    )
                    fig.update_traces(textposition='inside', textinfo='percent+label')
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Tax breakdown
                    tax_data = {
                        'Revenus Bruts': tax_result['total_gross_income'],
                        'Impôt sur le Revenu': -tax_result['total_ir_tax'],
                        'Charges Sociales': -tax_result['total_social_charges'],
                        'Revenus Nets': tax_result['net_income']
                    }
                    
                    fig = px.bar(
                        x=list(tax_data.keys()),
                        y=list(tax_data.values()),
                        title=f"Répartition Fiscale - {owner}",
                        color=list(tax_data.values()),
                        color_continuous_scale=['red', 'orange', 'green']
                    )
                    fig.update_traces(texttemplate='€%{y:,.0f}', textposition='auto')
                    st.plotly_chart(fig, use_container_width=True)
                
                # Detailed table
                st.write(f"**Détail des Revenus - {owner}**")
                detail_data = []
                for stream in streams:
                    detail_data.append({
                        'Source': stream['name'],
                        'Type': stream['income_type'],
                        'Montant Brut': f"€{stream['annual_amount']:,.0f}",
                        'Imposable': "Oui" if stream['taxable'] else "Non",
                        'Charges Sociales': "Oui" if stream['social_charges'] else "Non"
                    })
                
                st.dataframe(pd.DataFrame(detail_data), use_container_width=True)
    
    def display_expense_breakdown(self):
        """Display detailed expense breakdown"""
        
        st.subheader("💸 Détail des Charges")
        
        # Get liabilities
        liabilities = self.db.get_liabilities()
        
        if not liabilities:
            st.info("Aucune charge enregistrée")
            return
        
        # Calculate expense categories
        expense_data = []
        for liability in liabilities:
            annual_payment = (liability['monthly_payment'] or 0) * 12
            expense_data.append({
                'name': liability['name'],
                'type': liability['liability_type'],
                'annual_amount': annual_payment,
                'monthly_amount': liability['monthly_payment'] or 0,
                'interest_rate': liability['interest_rate'] or 0,
                'remaining_months': liability['remaining_months'] or 0
            })
        
        df_expenses = pd.DataFrame(expense_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Expenses by type
            expense_by_type = df_expenses.groupby('type')['annual_amount'].sum().reset_index()
            
            fig = px.pie(
                expense_by_type,
                values='annual_amount',
                names='type',
                title="Répartition des Charges par Type",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Monthly payments timeline
            fig = px.bar(
                df_expenses,
                x='name',
                y='monthly_amount',
                title="Mensualités par Charge",
                color='type',
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        
        # Expenses summary table
        st.write("**Résumé des Charges**")
        summary_data = []
        for _, expense in df_expenses.iterrows():
            summary_data.append({
                'Charge': expense['name'],
                'Type': expense['type'],
                'Mensuel': f"€{expense['monthly_amount']:,.0f}",
                'Annuel': f"€{expense['annual_amount']:,.0f}",
                'Taux': f"{expense['interest_rate']:.1%}",
                'Mois Restants': expense['remaining_months']
            })
        
        st.dataframe(pd.DataFrame(summary_data), use_container_width=True)
    
    def display_tax_analysis(self):
        """Display detailed tax analysis"""
        
        st.subheader("🏛️ Analyse Fiscale")
        
        # Get all income streams
        income_streams = self.db.get_income_streams()
        
        # Group by owner for tax calculation
        owners = set(stream['owner'] for stream in income_streams)
        
        tax_analysis_data = []
        total_tax_burden = {'total_ir_tax': 0, 'total_social_charges': 0, 'total_tax': 0}
        
        for owner in owners:
            owner_streams = [s for s in income_streams if s['owner'] == owner]
            tax_result = self.tax_calculator.calculate_total_tax_burden(owner, owner_streams)
            
            tax_analysis_data.append({
                'Propriétaire': owner,
                'Revenus Bruts': tax_result['total_gross_income'],
                'Impôt sur le Revenu': tax_result['total_ir_tax'],
                'Charges Sociales': tax_result['total_social_charges'],
                'Total Impôts': tax_result['total_tax'],
                'Taux Effectif': tax_result['effective_rate']
            })
            
            total_tax_burden['total_ir_tax'] += tax_result['total_ir_tax']
            total_tax_burden['total_social_charges'] += tax_result['total_social_charges']
            total_tax_burden['total_tax'] += tax_result['total_tax']
        
        df_tax = pd.DataFrame(tax_analysis_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Tax burden by person
            fig = px.bar(
                df_tax,
                x='Propriétaire',
                y='Total Impôts',
                title="Charge Fiscale par Propriétaire",
                color='Taux Effectif',
                color_continuous_scale='Reds'
            )
            fig.update_traces(texttemplate='€%{y:,.0f}', textposition='auto')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Tax composition
            tax_composition = {
                'Impôt sur le Revenu': total_tax_burden['total_ir_tax'],
                'Charges Sociales': total_tax_burden['total_social_charges']
            }
            
            fig = px.pie(
                values=list(tax_composition.values()),
                names=list(tax_composition.keys()),
                title="Composition de la Charge Fiscale",
                color_discrete_sequence=['#FF6B6B', '#4ECDC4']
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        
        # Tax summary table
        st.write("**Résumé Fiscal**")
        st.dataframe(df_tax.style.format({
            'Revenus Bruts': '€{:,.0f}',
            'Impôt sur le Revenu': '€{:,.0f}',
            'Charges Sociales': '€{:,.0f}',
            'Total Impôts': '€{:,.0f}',
            'Taux Effectif': '{:.1%}'
        }), use_container_width=True)
    
    def display_monthly_cash_flow(self):
        """Display monthly cash flow projection"""
        
        st.subheader("📅 Cash Flow Mensuel")
        
        # Get data
        income_streams = self.db.get_income_streams()
        liabilities = self.db.get_liabilities()
        
        # Calculate monthly components
        monthly_income = sum(stream['monthly_amount'] or stream['annual_amount'] / 12 for stream in income_streams)
        monthly_expenses = sum(liability['monthly_payment'] or 0 for liability in liabilities)
        
        # Estimate monthly taxes (simplified)
        annual_tax_burden = self._calculate_total_tax_burden()
        monthly_taxes = annual_tax_burden['total_tax'] / 12
        
        monthly_cash_flow = monthly_income - monthly_expenses - monthly_taxes
        
        # Create monthly breakdown
        monthly_data = {
            'Revenus Mensuels': monthly_income,
            'Charges Mensuelles': -monthly_expenses,
            'Impôts Mensuels': -monthly_taxes,
            'Cash Flow Mensuel': monthly_cash_flow
        }
        
        fig = px.bar(
            x=list(monthly_data.keys()),
            y=list(monthly_data.values()),
            title="Cash Flow Mensuel",
            color=list(monthly_data.values()),
            color_continuous_scale=['red', 'orange', 'green']
        )
        fig.update_traces(texttemplate='€%{y:,.0f}', textposition='auto')
        fig.update_layout(showlegend=False)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Monthly metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Revenus Mensuels", f"€{monthly_income:,.0f}")
        with col2:
            st.metric("Charges Mensuelles", f"€{monthly_expenses:,.0f}")
        with col3:
            st.metric("Impôts Mensuels", f"€{monthly_taxes:,.0f}")
        with col4:
            st.metric("Cash Flow Mensuel", f"€{monthly_cash_flow:,.0f}")
    
    def _calculate_total_tax_burden(self) -> dict:
        """Calculate total tax burden for all family members"""
        
        income_streams = self.db.get_income_streams()
        owners = set(stream['owner'] for stream in income_streams)
        
        total_ir_tax = 0
        total_social_charges = 0
        
        for owner in owners:
            owner_streams = [s for s in income_streams if s['owner'] == owner]
            tax_result = self.tax_calculator.calculate_total_tax_burden(owner, owner_streams)
            
            total_ir_tax += tax_result['total_ir_tax']
            total_social_charges += tax_result['total_social_charges']
        
        return {
            'total_ir_tax': total_ir_tax,
            'total_social_charges': total_social_charges,
            'total_tax': total_ir_tax + total_social_charges
        }
    
    def display_dashboard(self):
        """Display complete cash flow dashboard"""
        
        # Cash flow overview
        self.display_cash_flow_overview()
        
        st.divider()
        
        # Waterfall chart
        self.display_waterfall_chart()
        
        st.divider()
        
        # Income breakdown
        self.display_income_breakdown()
        
        st.divider()
        
        # Expense breakdown
        self.display_expense_breakdown()
        
        st.divider()
        
        # Tax analysis
        self.display_tax_analysis()
        
        st.divider()
        
        # Monthly cash flow
        self.display_monthly_cash_flow()

