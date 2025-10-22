"""
Interactive Scenario Builder Module
Toggleable optimization strategies with parameter sliders
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import json
from database.db_manager import DatabaseManager
from utils.tax_calculator import FrenchTaxCalculator

class ScenarioBuilder:
    """Interactive scenario builder for tax optimization"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.tax_calculator = FrenchTaxCalculator()
    
    def display_scenario_selector(self):
        """Display scenario selection and creation interface"""
        
        st.header("🎯 Scénarios d'Optimisation")
        
        # Get existing scenarios
        scenarios = self.db.get_scenarios()
        active_scenario = self.db.get_active_scenario()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Scenario selector
            scenario_names = [f"{s['name']} (ID: {s['id']})" for s in scenarios]
            selected_scenario_name = st.selectbox(
                "Sélectionner un scénario:",
                scenario_names,
                index=0 if not active_scenario else next(i for i, s in enumerate(scenarios) if s['id'] == active_scenario['id'])
            )
            
            selected_scenario_id = int(selected_scenario_name.split("ID: ")[1].split(")")[0])
            selected_scenario = next(s for s in scenarios if s['id'] == selected_scenario_id)
        
        with col2:
            # Create new scenario
            if st.button("➕ Nouveau Scénario"):
                new_name = st.text_input("Nom du scénario:", value="Nouveau Scénario")
                if st.button("Créer"):
                    scenario_id = self.db.create_scenario(new_name, "Scénario créé via l'interface")
                    st.success(f"Scénario '{new_name}' créé avec l'ID {scenario_id}")
                    st.rerun()
        
        # Set active scenario
        if selected_scenario['id'] != (active_scenario['id'] if active_scenario else None):
            self.db.set_active_scenario(selected_scenario['id'])
            st.success(f"Scénario '{selected_scenario['name']}' activé")
            st.rerun()
        
        return selected_scenario
    
    def display_optimization_strategies(self, scenario):
        """Display toggleable optimization strategies"""
        
        st.subheader("🔧 Stratégies d'Optimisation")
        
        # Get scenario parameters
        parameters = self.db.get_scenario_parameters(scenario['id'])
        param_dict = {p['parameter_name']: p['parameter_value'] for p in parameters}
        
        # Create strategy toggles
        strategies = {
            'bulgarian_expat': {
                'name': 'Expatriation Bulgarie',
                'description': 'Expatriation JdB, AdB et PedB en Bulgarie avec Bonchateau Bulgarie',
                'parameters': ['bulgarian_tax_rate', 'exit_tax_calculation']
            },
            'holding_familiale': {
                'name': 'Holding Familiale',
                'description': 'Création holding familiale avec régime mère-fille',
                'parameters': ['holding_ownership_percentage', 'dividend_distribution']
            },
            'donation_optimization': {
                'name': 'Optimisation Transmission',
                'description': 'Donations en pleine propriété et usufruit temporaire',
                'parameters': ['donation_amount_per_child', 'usufruit_duration']
            },
            'assurance_vie_lux': {
                'name': 'Assurance Vie Luxembourg',
                'description': 'Restructuration assurance vie vers Luxembourg',
                'parameters': ['luxembourg_tax_rate', 'transfer_amount']
            },
            'lbo_structure': {
                'name': 'Structure LBO',
                'description': 'Leveraged Buyout pour acquisition/restructuration',
                'parameters': ['lbo_debt_ratio', 'lbo_interest_rate']
            },
            'credit_lombard': {
                'name': 'Crédit Lombard',
                'description': 'Liquidité sans vente d\'actifs',
                'parameters': ['lombard_amount', 'lombard_rate']
            },
            'bonchateau_international': {
                'name': 'Bonchateau International',
                'description': 'Profit shifting via HK/Dubai/Singapore',
                'parameters': ['international_profit_share', 'offshore_tax_rate']
            },
            'per_optimization': {
                'name': 'Optimisation PER',
                'description': 'Optimisation Plan Épargne Retraite',
                'parameters': ['per_contribution_increase', 'per_deduction_rate']
            }
        }
        
        # Display strategy toggles
        enabled_strategies = {}
        
        for strategy_key, strategy_info in strategies.items():
            col1, col2 = st.columns([1, 3])
            
            with col1:
                enabled = st.checkbox(
                    strategy_info['name'],
                    value=strategy_key in param_dict,
                    key=f"strategy_{strategy_key}"
                )
                enabled_strategies[strategy_key] = enabled
            
            with col2:
                st.write(f"*{strategy_info['description']}*")
        
        return enabled_strategies, strategies
    
    def display_parameter_sliders(self, enabled_strategies, strategies, scenario):
        """Display parameter sliders for enabled strategies"""
        
        st.subheader("⚙️ Paramètres des Stratégies")
        
        # Parameter definitions
        parameter_definitions = {
            'bulgarian_tax_rate': {'min': 5, 'max': 15, 'step': 0.5, 'default': 10, 'label': 'Taux d\'imposition Bulgarie (%)'},
            'exit_tax_calculation': {'type': 'boolean', 'default': True, 'label': 'Calculer exit tax'},
            'holding_ownership_percentage': {'min': 50, 'max': 100, 'step': 5, 'default': 100, 'label': 'Pourcentage holding (%)'},
            'dividend_distribution': {'type': 'boolean', 'default': True, 'label': 'Distribution dividendes'},
            'donation_amount_per_child': {'min': 50000, 'max': 200000, 'step': 10000, 'default': 100000, 'label': 'Montant donation par enfant (€)'},
            'usufruit_duration': {'min': 5, 'max': 30, 'step': 1, 'default': 15, 'label': 'Durée usufruit (années)'},
            'luxembourg_tax_rate': {'min': 0, 'max': 10, 'step': 0.5, 'default': 5, 'label': 'Taux Luxembourg (%)'},
            'transfer_amount': {'min': 100000, 'max': 500000, 'step': 25000, 'default': 250000, 'label': 'Montant transfert (€)'},
            'lbo_debt_ratio': {'min': 0.3, 'max': 0.8, 'step': 0.05, 'default': 0.7, 'label': 'Ratio dette LBO (%)'},
            'lbo_interest_rate': {'min': 2, 'max': 8, 'step': 0.25, 'default': 5, 'label': 'Taux intérêt LBO (%)'},
            'lombard_amount': {'min': 50000, 'max': 500000, 'step': 25000, 'default': 150000, 'label': 'Montant crédit lombard (€)'},
            'lombard_rate': {'min': 1, 'max': 6, 'step': 0.25, 'default': 3, 'label': 'Taux crédit lombard (%)'},
            'international_profit_share': {'min': 10, 'max': 50, 'step': 5, 'default': 30, 'label': 'Part profits offshore (%)'},
            'offshore_tax_rate': {'min': 0, 'max': 15, 'step': 1, 'default': 5, 'label': 'Taux offshore (%)'},
            'per_contribution_increase': {'min': 0, 'max': 100000, 'step': 5000, 'default': 20000, 'label': 'Augmentation contribution PER (€)'},
            'per_deduction_rate': {'min': 0.2, 'max': 0.5, 'step': 0.05, 'default': 0.3, 'label': 'Taux déduction PER (%)'}
        }
        
        # Get current parameters
        parameters = self.db.get_scenario_parameters(scenario['id'])
        param_dict = {p['parameter_name']: p['parameter_value'] for p in parameters}
        
        # Display sliders for enabled strategies
        updated_parameters = {}
        
        for strategy_key, enabled in enabled_strategies.items():
            if enabled:
                strategy_info = strategies[strategy_key]
                
                st.write(f"**{strategy_info['name']}**")
                
                for param_name in strategy_info['parameters']:
                    if param_name in parameter_definitions:
                        param_def = parameter_definitions[param_name]
                        
                        # Get current value
                        current_value = param_dict.get(param_name, param_def['default'])
                        if isinstance(current_value, str):
                            try:
                                current_value = float(current_value)
                            except:
                                current_value = param_def['default']
                        
                        # Display appropriate input
                        if param_def['type'] == 'boolean':
                            new_value = st.checkbox(
                                param_def['label'],
                                value=current_value if isinstance(current_value, bool) else current_value == 'true',
                                key=f"param_{param_name}"
                            )
                        else:
                            new_value = st.slider(
                                param_def['label'],
                                min_value=param_def['min'],
                                max_value=param_def['max'],
                                step=param_def['step'],
                                value=current_value,
                                key=f"param_{param_name}"
                            )
                        
                        updated_parameters[param_name] = str(new_value)
                
                st.divider()
        
        # Save parameters
        if st.button("💾 Sauvegarder Paramètres"):
            for param_name, param_value in updated_parameters.items():
                self.db.set_scenario_parameter(
                    scenario['id'],
                    param_name,
                    param_value,
                    'float' if param_name != 'exit_tax_calculation' and param_name != 'dividend_distribution' else 'boolean'
                )
            st.success("Paramètres sauvegardés!")
            st.rerun()
        
        return updated_parameters
    
    def display_scenario_comparison(self, scenario):
        """Display scenario comparison with current state"""
        
        st.subheader("📊 Comparaison des Scénarios")
        
        # Get current state data
        current_net_worth = self.db.get_net_worth()
        current_cash_flow = self.db.get_annual_cash_flow()
        
        # Calculate scenario impact
        scenario_impact = self._calculate_scenario_impact(scenario)
        
        # Create comparison data
        comparison_data = {
            'Métrique': [
                'Patrimoine Net',
                'Revenus Annuels',
                'Charges Annuelles',
                'Impôts Annuels',
                'Cash Flow Net',
                'Taux d\'Imposition Effectif'
            ],
            'Situation Actuelle': [
                current_net_worth['net_worth'],
                current_cash_flow['total_income'],
                current_cash_flow['total_debt_payments'],
                scenario_impact['current_tax_burden'],
                current_cash_flow['net_cash_flow'],
                scenario_impact['current_tax_rate']
            ],
            'Scénario Optimisé': [
                scenario_impact['optimized_net_worth'],
                scenario_impact['optimized_income'],
                scenario_impact['optimized_expenses'],
                scenario_impact['optimized_tax_burden'],
                scenario_impact['optimized_cash_flow'],
                scenario_impact['optimized_tax_rate']
            ]
        }
        
        df_comparison = pd.DataFrame(comparison_data)
        
        # Calculate differences
        df_comparison['Différence'] = df_comparison['Scénario Optimisé'] - df_comparison['Situation Actuelle']
        df_comparison['Différence %'] = (df_comparison['Différence'] / df_comparison['Situation Actuelle'] * 100).round(1)
        
        # Display comparison table
        st.dataframe(
            df_comparison.style.format({
                'Situation Actuelle': '€{:,.0f}',
                'Scénario Optimisé': '€{:,.0f}',
                'Différence': '€{:,.0f}',
                'Différence %': '{:.1f}%'
            }),
            use_container_width=True
        )
        
        # Create comparison charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Net worth comparison
            fig_networth = px.bar(
                x=['Situation Actuelle', 'Scénario Optimisé'],
                y=[current_net_worth['net_worth'], scenario_impact['optimized_net_worth']],
                title="Comparaison Patrimoine Net",
                color=['Situation Actuelle', 'Scénario Optimisé'],
                color_discrete_sequence=['#FF6B6B', '#4ECDC4']
            )
            fig_networth.update_traces(texttemplate='€%{y:,.0f}', textposition='auto')
            st.plotly_chart(fig_networth, use_container_width=True)
        
        with col2:
            # Tax burden comparison
            fig_tax = px.bar(
                x=['Situation Actuelle', 'Scénario Optimisé'],
                y=[scenario_impact['current_tax_burden'], scenario_impact['optimized_tax_burden']],
                title="Comparaison Charge Fiscale",
                color=['Situation Actuelle', 'Scénario Optimisé'],
                color_discrete_sequence=['#FF6B6B', '#4ECDC4']
            )
            fig_tax.update_traces(texttemplate='€%{y:,.0f}', textposition='auto')
            st.plotly_chart(fig_tax, use_container_width=True)
        
        # Key metrics
        col3, col4, col5 = st.columns(3)
        
        with col3:
            tax_savings = scenario_impact['current_tax_burden'] - scenario_impact['optimized_tax_burden']
            st.metric(
                "Économies Fiscales",
                f"€{tax_savings:,.0f}",
                delta=f"{tax_savings/current_net_worth['net_worth']*100:.1f}%"
            )
        
        with col4:
            net_worth_increase = scenario_impact['optimized_net_worth'] - current_net_worth['net_worth']
            st.metric(
                "Gain Patrimoine",
                f"€{net_worth_increase:,.0f}",
                delta=f"{net_worth_increase/current_net_worth['net_worth']*100:.1f}%"
            )
        
        with col5:
            cash_flow_increase = scenario_impact['optimized_cash_flow'] - current_cash_flow['net_cash_flow']
            st.metric(
                "Gain Cash Flow",
                f"€{cash_flow_increase:,.0f}",
                delta=f"{cash_flow_increase/current_cash_flow['net_cash_flow']*100:.1f}%"
            )
    
    def _calculate_scenario_impact(self, scenario):
        """Calculate the impact of optimization scenario"""
        
        # Get scenario parameters
        parameters = self.db.get_scenario_parameters(scenario['id'])
        param_dict = {p['parameter_name']: p['parameter_value'] for p in parameters}
        
        # Get current data
        current_net_worth = self.db.get_net_worth()
        current_cash_flow = self.db.get_annual_cash_flow()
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
        
        # Calculate optimized scenario (simplified)
        optimized_tax_burden = current_tax_burden
        optimized_net_worth = current_net_worth['net_worth']
        optimized_income = current_cash_flow['total_income']
        optimized_expenses = current_cash_flow['total_debt_payments']
        
        # Apply Bulgarian expat optimization
        if 'bulgarian_tax_rate' in param_dict:
            bulgarian_rate = float(param_dict['bulgarian_tax_rate']) / 100
            # Assume 70% of income is from JdB and AdB
            expat_income = current_cash_flow['total_income'] * 0.7
            bulgarian_tax = expat_income * bulgarian_rate
            french_tax_saved = expat_income * 0.35  # Assume 35% French rate
            tax_savings = french_tax_saved - bulgarian_tax
            optimized_tax_burden -= tax_savings
            optimized_net_worth += tax_savings * 5  # 5-year NPV
        
        # Apply holding structure optimization
        if 'holding_ownership_percentage' in param_dict:
            holding_percentage = float(param_dict['holding_ownership_percentage']) / 100
            # Assume dividend distribution optimization
            dividend_income = current_cash_flow['total_income'] * 0.3  # 30% dividends
            holding_tax = dividend_income * 0.05 * 0.25  # 5% taxed at 25%
            current_dividend_tax = dividend_income * 0.30  # 30% current rate
            tax_savings = current_dividend_tax - holding_tax
            optimized_tax_burden -= tax_savings
            optimized_net_worth += tax_savings * 3  # 3-year NPV
        
        # Apply donation optimization
        if 'donation_amount_per_child' in param_dict:
            donation_amount = float(param_dict['donation_amount_per_child'])
            # Tax savings from donation
            donation_savings = donation_amount * 0.75 * 0.41  # 75% abatement, 41% marginal rate
            optimized_tax_burden -= donation_savings
            # Net worth impact (donation reduces net worth but saves taxes)
            optimized_net_worth -= donation_amount - donation_savings
        
        optimized_cash_flow = optimized_income - optimized_expenses - optimized_tax_burden
        optimized_tax_rate = optimized_tax_burden / optimized_income if optimized_income > 0 else 0
        current_tax_rate = current_tax_burden / current_cash_flow['total_income'] if current_cash_flow['total_income'] > 0 else 0
        
        return {
            'current_tax_burden': current_tax_burden,
            'optimized_tax_burden': optimized_tax_burden,
            'current_tax_rate': current_tax_rate,
            'optimized_tax_rate': optimized_tax_rate,
            'optimized_net_worth': optimized_net_worth,
            'optimized_income': optimized_income,
            'optimized_expenses': optimized_expenses,
            'optimized_cash_flow': optimized_cash_flow
        }
    
    def display_dashboard(self):
        """Display complete scenario builder dashboard"""
        
        # Scenario selector
        scenario = self.display_scenario_selector()
        
        st.divider()
        
        # Optimization strategies
        enabled_strategies, strategies = self.display_optimization_strategies(scenario)
        
        st.divider()
        
        # Parameter sliders
        updated_parameters = self.display_parameter_sliders(enabled_strategies, strategies, scenario)
        
        st.divider()
        
        # Scenario comparison
        self.display_scenario_comparison(scenario)

