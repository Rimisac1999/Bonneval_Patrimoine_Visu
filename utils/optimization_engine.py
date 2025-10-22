"""
Optimization Engine Module
Recommendation engine with scoring logic and strategy prioritization
"""

import streamlit as st
import pandas as pd
from database.db_manager import DatabaseManager
from utils.tax_calculator import FrenchTaxCalculator

class OptimizationEngine:
    """Recommendation engine for tax optimization strategies"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.tax_calculator = FrenchTaxCalculator()
    
    def analyze_optimization_potential(self):
        """Analyze potential for different optimization strategies"""
        
        # Get current data
        net_worth = self.db.get_net_worth()
        cash_flow = self.db.get_annual_cash_flow()
        income_streams = self.db.get_income_streams()
        
        # Calculate current tax burden
        current_tax_burden = 0
        for stream in income_streams:
            if stream['taxable']:
                ir_result = self.tax_calculator.calculate_income_tax(stream['annual_amount'])
                current_tax_burden += ir_result['total_tax']
            if stream['social_charges']:
                social_result = self.tax_calculator.calculate_social_charges(stream['annual_amount'], stream['income_type'])
                current_tax_burden += social_result['charges']
        
        # Define optimization strategies with scoring
        strategies = {
            'bulgarian_expat': {
                'name': 'Expatriation Bulgarie',
                'description': 'Expatriation JdB, AdB et PedB en Bulgarie',
                'tax_savings_potential': self._calculate_bulgarian_savings(income_streams),
                'implementation_complexity': 8,  # High complexity
                'family_impact': 7,  # High impact
                'legal_risk': 6,  # Medium-high risk
                'time_to_implement': 12,  # months
                'cost_to_implement': 50000,  # euros
                'priority_score': 0
            },
            'holding_familiale': {
                'name': 'Holding Familiale',
                'description': 'Création holding avec régime mère-fille',
                'tax_savings_potential': self._calculate_holding_savings(income_streams),
                'implementation_complexity': 5,  # Medium complexity
                'family_impact': 3,  # Low impact
                'legal_risk': 2,  # Low risk
                'time_to_implement': 6,  # months
                'cost_to_implement': 15000,  # euros
                'priority_score': 0
            },
            'donation_optimization': {
                'name': 'Optimisation Transmission',
                'description': 'Donations en pleine propriété et usufruit',
                'tax_savings_potential': self._calculate_donation_savings(),
                'implementation_complexity': 4,  # Medium-low complexity
                'family_impact': 2,  # Low impact
                'legal_risk': 1,  # Low risk
                'time_to_implement': 3,  # months
                'cost_to_implement': 10000,  # euros
                'priority_score': 0
            },
            'assurance_vie_lux': {
                'name': 'Assurance Vie Luxembourg',
                'description': 'Restructuration vers Luxembourg',
                'tax_savings_potential': self._calculate_luxembourg_savings(),
                'implementation_complexity': 6,  # Medium-high complexity
                'family_impact': 2,  # Low impact
                'legal_risk': 4,  # Medium risk
                'time_to_implement': 9,  # months
                'cost_to_implement': 25000,  # euros
                'priority_score': 0
            },
            'lbo_structure': {
                'name': 'Structure LBO',
                'description': 'Leveraged Buyout pour restructuration',
                'tax_savings_potential': self._calculate_lbo_savings(net_worth),
                'implementation_complexity': 9,  # Very high complexity
                'family_impact': 8,  # High impact
                'legal_risk': 7,  # High risk
                'time_to_implement': 18,  # months
                'cost_to_implement': 100000,  # euros
                'priority_score': 0
            },
            'credit_lombard': {
                'name': 'Crédit Lombard',
                'description': 'Liquidité sans vente d\'actifs',
                'tax_savings_potential': self._calculate_lombard_savings(),
                'implementation_complexity': 3,  # Low complexity
                'family_impact': 1,  # Very low impact
                'legal_risk': 2,  # Low risk
                'time_to_implement': 1,  # month
                'cost_to_implement': 5000,  # euros
                'priority_score': 0
            }
        }
        
        # Calculate priority scores
        for strategy_key, strategy in strategies.items():
            strategy['priority_score'] = self._calculate_priority_score(strategy, current_tax_burden)
        
        # Sort by priority score
        sorted_strategies = sorted(strategies.items(), key=lambda x: x[1]['priority_score'], reverse=True)
        
        return sorted_strategies, current_tax_burden
    
    def _calculate_bulgarian_savings(self, income_streams):
        """Calculate potential savings from Bulgarian expatriation"""
        # Assume 70% of income is from JdB and AdB
        expat_income = sum(stream['annual_amount'] for stream in income_streams 
                          if stream['owner'] in ['Jean de Bonneval', 'Anne de Bonneval'])
        
        bulgarian_tax = expat_income * 0.10  # 10% Bulgarian rate
        french_tax = expat_income * 0.35  # Assume 35% French rate
        
        return french_tax - bulgarian_tax
    
    def _calculate_holding_savings(self, income_streams):
        """Calculate potential savings from holding structure"""
        dividend_income = sum(stream['annual_amount'] for stream in income_streams 
                            if stream['income_type'] == 'Dividendes')
        
        holding_tax = dividend_income * 0.05 * 0.25  # 5% taxed at 25%
        current_tax = dividend_income * 0.30  # 30% current rate
        
        return current_tax - holding_tax
    
    def _calculate_donation_savings(self):
        """Calculate potential savings from donations"""
        # Assume €100k donation per child
        donation_amount = 100000 * 3  # 3 children
        tax_savings = donation_amount * 0.75 * 0.41  # 75% abatement, 41% marginal rate
        
        return tax_savings
    
    def _calculate_luxembourg_savings(self):
        """Calculate potential savings from Luxembourg assurance vie"""
        # Assume €250k transfer
        transfer_amount = 250000
        luxembourg_tax = transfer_amount * 0.05  # 5% Luxembourg rate
        french_tax = transfer_amount * 0.075  # 7.5% French rate
        
        return french_tax - luxembourg_tax
    
    def _calculate_lbo_savings(self, net_worth):
        """Calculate potential savings from LBO structure"""
        # Assume 70% debt ratio
        debt_amount = net_worth['total_assets'] * 0.7
        interest_deduction = debt_amount * 0.05 * 0.25  # 5% interest, 25% tax rate
        
        return interest_deduction
    
    def _calculate_lombard_savings(self):
        """Calculate potential savings from credit lombard"""
        # Liquidity benefit rather than tax savings
        return 0
    
    def _calculate_priority_score(self, strategy, current_tax_burden):
        """Calculate priority score for strategy"""
        
        # Weighted scoring system
        weights = {
            'tax_savings': 0.4,
            'implementation_complexity': -0.2,  # Negative weight (lower is better)
            'family_impact': -0.1,  # Negative weight (lower is better)
            'legal_risk': -0.1,  # Negative weight (lower is better)
            'time_to_implement': -0.1,  # Negative weight (lower is better)
            'cost_to_implement': -0.1  # Negative weight (lower is better)
        }
        
        # Normalize scores (0-10 scale)
        tax_savings_score = min(10, strategy['tax_savings_potential'] / current_tax_burden * 10) if current_tax_burden > 0 else 0
        complexity_score = strategy['implementation_complexity']
        impact_score = strategy['family_impact']
        risk_score = strategy['legal_risk']
        time_score = min(10, strategy['time_to_implement'] / 2)  # Convert months to 0-10 scale
        cost_score = min(10, strategy['cost_to_implement'] / 10000)  # Convert to 0-10 scale
        
        # Calculate weighted score
        priority_score = (
            tax_savings_score * weights['tax_savings'] +
            complexity_score * weights['implementation_complexity'] +
            impact_score * weights['family_impact'] +
            risk_score * weights['legal_risk'] +
            time_score * weights['time_to_implement'] +
            cost_score * weights['cost_to_implement']
        )
        
        return priority_score
    
    def display_recommendations(self):
        """Display optimization recommendations"""
        
        st.header("🎯 Recommandations d'Optimisation")
        
        # Analyze optimization potential
        sorted_strategies, current_tax_burden = self.analyze_optimization_potential()
        
        # Display current tax burden
        st.subheader("📊 Situation Actuelle")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Charge Fiscale Actuelle", f"€{current_tax_burden:,.0f}")
        
        with col2:
            total_savings = sum(strategy[1]['tax_savings_potential'] for strategy in sorted_strategies)
            st.metric("Économies Potentielles", f"€{total_savings:,.0f}")
        
        with col3:
            savings_percentage = (total_savings / current_tax_burden * 100) if current_tax_burden > 0 else 0
            st.metric("Réduction Fiscale", f"{savings_percentage:.1f}%")
        
        st.divider()
        
        # Display strategy recommendations
        st.subheader("🏆 Stratégies Recommandées")
        
        for i, (strategy_key, strategy) in enumerate(sorted_strategies):
            with st.expander(f"#{i+1} {strategy['name']} (Score: {strategy['priority_score']:.1f})"):
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Description:** {strategy['description']}")
                    st.write(f"**Économies Potentielles:** €{strategy['tax_savings_potential']:,.0f}")
                    st.write(f"**Complexité:** {strategy['implementation_complexity']}/10")
                    st.write(f"**Impact Familial:** {strategy['family_impact']}/10")
                
                with col2:
                    st.write(f"**Risque Légal:** {strategy['legal_risk']}/10")
                    st.write(f"**Délai:** {strategy['time_to_implement']} mois")
                    st.write(f"**Coût:** €{strategy['cost_to_implement']:,.0f}")
                    st.write(f"**Score Priorité:** {strategy['priority_score']:.1f}")
                
                # Recommendation rationale
                if strategy['priority_score'] > 5:
                    st.success("✅ **Recommandation Forte** - Impact élevé, risque modéré")
                elif strategy['priority_score'] > 2:
                    st.warning("⚠️ **Recommandation Modérée** - À évaluer selon contexte")
                else:
                    st.info("ℹ️ **Recommandation Faible** - Complexité élevée ou impact limité")
        
        # Implementation roadmap
        st.divider()
        st.subheader("🗺️ Feuille de Route d'Implémentation")
        
        # Sort by implementation complexity and time
        implementation_order = sorted(sorted_strategies, 
                                     key=lambda x: (x[1]['implementation_complexity'], x[1]['time_to_implement']))
        
        roadmap_data = []
        cumulative_time = 0
        
        for i, (strategy_key, strategy) in enumerate(implementation_order):
            roadmap_data.append({
                'Phase': f"Phase {i+1}",
                'Stratégie': strategy['name'],
                'Délai': f"{strategy['time_to_implement']} mois",
                'Complexité': f"{strategy['implementation_complexity']}/10",
                'Économies': f"€{strategy['tax_savings_potential']:,.0f}",
                'Cumul Économies': f"€{sum(s[1]['tax_savings_potential'] for s in implementation_order[:i+1]):,.0f}"
            })
            cumulative_time += strategy['time_to_implement']
        
        df_roadmap = pd.DataFrame(roadmap_data)
        st.dataframe(df_roadmap, use_container_width=True)
        
        st.info(f"**Durée totale d'implémentation:** {cumulative_time} mois")
        
        # Risk assessment
        st.divider()
        st.subheader("⚠️ Évaluation des Risques")
        
        high_risk_strategies = [s for s in sorted_strategies if s[1]['legal_risk'] >= 6]
        medium_risk_strategies = [s for s in sorted_strategies if 3 <= s[1]['legal_risk'] < 6]
        low_risk_strategies = [s for s in sorted_strategies if s[1]['legal_risk'] < 3]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.error(f"**Risque Élevé ({len(high_risk_strategies)}):**")
            for strategy in high_risk_strategies:
                st.write(f"• {strategy[1]['name']}")
        
        with col2:
            st.warning(f"**Risque Modéré ({len(medium_risk_strategies)}):**")
            for strategy in medium_risk_strategies:
                st.write(f"• {strategy[1]['name']}")
        
        with col3:
            st.success(f"**Risque Faible ({len(low_risk_strategies)}):**")
            for strategy in low_risk_strategies:
                st.write(f"• {strategy[1]['name']}")
        
        # Final recommendations
        st.divider()
        st.subheader("💡 Recommandations Finales")
        
        st.write("**1. Actions Immédiates (0-3 mois):**")
        immediate_strategies = [s for s in sorted_strategies if s[1]['time_to_implement'] <= 3]
        for strategy in immediate_strategies:
            st.write(f"• {strategy[1]['name']} - Économies: €{strategy[1]['tax_savings_potential']:,.0f}")
        
        st.write("**2. Actions à Moyen Terme (3-12 mois):**")
        medium_term_strategies = [s for s in sorted_strategies if 3 < s[1]['time_to_implement'] <= 12]
        for strategy in medium_term_strategies:
            st.write(f"• {strategy[1]['name']} - Économies: €{strategy[1]['tax_savings_potential']:,.0f}")
        
        st.write("**3. Actions à Long Terme (12+ mois):**")
        long_term_strategies = [s for s in sorted_strategies if s[1]['time_to_implement'] > 12]
        for strategy in long_term_strategies:
            st.write(f"• {strategy[1]['name']} - Économies: €{strategy[1]['tax_savings_potential']:,.0f}")
        
        st.warning("**Important:** Toutes ces recommandations nécessitent une validation par un conseiller fiscal professionnel avant implémentation.")

