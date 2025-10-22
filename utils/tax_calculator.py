"""
French Tax Calculator for Patrimoine Optimization
Implements current French tax rates and rules for IR, social charges, and IS
"""

class FrenchTaxCalculator:
    """French tax calculation engine"""
    
    def __init__(self):
        # 2024 French Income Tax Brackets (IR)
        self.ir_brackets = [
            (0, 11294, 0.0),      # 0%
            (11294, 28797, 0.11), # 11%
            (28797, 82341, 0.30), # 30%
            (82341, 177106, 0.41), # 41%
            (177106, float('inf'), 0.45) # 45%
        ]
        
        # Social charges rates (2024)
        self.social_charges_rates = {
            'salarie': 0.22,      # Salarié
            'tns': 0.45,          # TNS (Travailleur Non Salarié)
            'profession_liberale': 0.25, # Profession Libérale
            'dividendes': 0.17,   # Dividendes
            'revenus_fonciers': 0.17, # Revenus Fonciers
            'assurance_vie': 0.075, # Assurance Vie (après 8 ans)
            'plus_values': 0.17    # Plus-values mobilières
        }
        
        # Corporate Tax (IS) rates
        self.is_rates = {
            'small_company': 0.15,  # < 38,120€
            'medium_company': 0.25, # 38,120€ - 75,000€
            'large_company': 0.25   # > 75,000€
        }
        
        # Tax deductions and allowances
        self.deductions = {
            'standard_deduction': 0.10,  # 10% standard deduction
            'professional_expenses': 0.10, # Professional expenses
            'family_quotient': 0.5,       # Half share per child
            'donation_abatement': 0.75     # 75% donation abatement (up to limits)
        }
    
    def calculate_income_tax(self, taxable_income: float, family_quotient: int = 1) -> dict:
        """Calculate French income tax (IR)"""
        
        # Apply family quotient
        adjusted_income = taxable_income / family_quotient
        
        total_tax = 0
        bracket_details = []
        
        for min_income, max_income, rate in self.ir_brackets:
            if adjusted_income <= min_income:
                break
                
            taxable_in_bracket = min(adjusted_income, max_income) - min_income
            tax_in_bracket = taxable_in_bracket * rate
            
            total_tax += tax_in_bracket
            bracket_details.append({
                'bracket': f"{min_income:,.0f}€ - {max_income:,.0f}€",
                'rate': f"{rate*100:.0f}%",
                'taxable_amount': taxable_in_bracket,
                'tax_amount': tax_in_bracket
            })
        
        # Multiply by family quotient
        final_tax = total_tax * family_quotient
        
        return {
            'taxable_income': taxable_income,
            'family_quotient': family_quotient,
            'adjusted_income': adjusted_income,
            'total_tax': final_tax,
            'effective_rate': final_tax / taxable_income if taxable_income > 0 else 0,
            'bracket_details': bracket_details
        }
    
    def calculate_social_charges(self, income: float, income_type: str) -> dict:
        """Calculate social charges based on income type"""
        
        rate = self.social_charges_rates.get(income_type, 0.22)  # Default to salarié rate
        charges = income * rate
        
        return {
            'income': income,
            'income_type': income_type,
            'rate': rate,
            'charges': charges,
            'net_income': income - charges
        }
    
    def calculate_corporate_tax(self, profit: float) -> dict:
        """Calculate corporate tax (IS)"""
        
        if profit <= 38120:
            rate = self.is_rates['small_company']
        elif profit <= 75000:
            rate = self.is_rates['medium_company']
        else:
            rate = self.is_rates['large_company']
        
        tax = profit * rate
        
        return {
            'profit': profit,
            'rate': rate,
            'tax': tax,
            'net_profit': profit - tax
        }
    
    def calculate_total_tax_burden(self, person_name: str, income_streams: list) -> dict:
        """Calculate total tax burden for a person"""
        
        total_gross_income = 0
        total_ir_tax = 0
        total_social_charges = 0
        income_details = []
        
        for stream in income_streams:
            gross_income = stream['annual_amount']
            income_type = stream['income_type']
            
            total_gross_income += gross_income
            
            # Calculate IR (simplified - would need more complex logic for different income types)
            if stream['taxable']:
                ir_result = self.calculate_income_tax(gross_income)
                total_ir_tax += ir_result['total_tax']
            
            # Calculate social charges
            if stream['social_charges']:
                social_result = self.calculate_social_charges(gross_income, income_type)
                total_social_charges += social_result['charges']
            
            income_details.append({
                'name': stream['name'],
                'gross_income': gross_income,
                'income_type': income_type,
                'ir_tax': ir_result['total_tax'] if stream['taxable'] else 0,
                'social_charges': social_result['charges'] if stream['social_charges'] else 0,
                'net_income': gross_income - (ir_result['total_tax'] if stream['taxable'] else 0) - (social_result['charges'] if stream['social_charges'] else 0)
            })
        
        total_tax = total_ir_tax + total_social_charges
        
        return {
            'person_name': person_name,
            'total_gross_income': total_gross_income,
            'total_ir_tax': total_ir_tax,
            'total_social_charges': total_social_charges,
            'total_tax': total_tax,
            'net_income': total_gross_income - total_tax,
            'effective_rate': total_tax / total_gross_income if total_gross_income > 0 else 0,
            'income_details': income_details
        }
    
    def calculate_bulgarian_tax_scenario(self, income: float) -> dict:
        """Calculate Bulgarian flat tax scenario"""
        
        bulgarian_rate = 0.10  # 10% flat tax
        bulgarian_tax = income * bulgarian_rate
        
        # French tax for comparison
        french_result = self.calculate_income_tax(income)
        french_social = self.calculate_social_charges(income, 'tns')
        french_total = french_result['total_tax'] + french_social['charges']
        
        savings = french_total - bulgarian_tax
        
        return {
            'income': income,
            'bulgarian_tax': bulgarian_tax,
            'bulgarian_rate': bulgarian_rate,
            'french_tax': french_total,
            'french_rate': french_total / income if income > 0 else 0,
            'tax_savings': savings,
            'savings_percentage': savings / french_total if french_total > 0 else 0
        }
    
    def calculate_holding_structure_tax(self, dividend_amount: float, holding_percentage: float = 1.0) -> dict:
        """Calculate tax under holding structure with régime mère-fille"""
        
        # Régime mère-fille: 95% exemption + 5% taxed at normal rate
        exempt_amount = dividend_amount * 0.95
        taxable_amount = dividend_amount * 0.05
        
        # Tax on 5% portion
        tax_on_5_percent = taxable_amount * 0.25  # Corporate tax rate
        
        # Total effective rate
        effective_rate = tax_on_5_percent / dividend_amount
        
        return {
            'dividend_amount': dividend_amount,
            'holding_percentage': holding_percentage,
            'exempt_amount': exempt_amount,
            'taxable_amount': taxable_amount,
            'tax_paid': tax_on_5_percent,
            'effective_rate': effective_rate,
            'net_dividend': dividend_amount - tax_on_5_percent
        }
    
    def calculate_donation_tax_savings(self, donation_amount: float, recipient_age: int) -> dict:
        """Calculate tax savings from donations"""
        
        # Donation abatement rates (simplified)
        if recipient_age < 18:
            abatement_rate = 0.75  # 75% abatement
        else:
            abatement_rate = 0.60  # 60% abatement
        
        # Tax savings = donation_amount * abatement_rate * marginal_tax_rate
        # Assuming 41% marginal rate for high earners
        marginal_rate = 0.41
        tax_savings = donation_amount * abatement_rate * marginal_rate
        
        return {
            'donation_amount': donation_amount,
            'recipient_age': recipient_age,
            'abatement_rate': abatement_rate,
            'marginal_tax_rate': marginal_rate,
            'tax_savings': tax_savings,
            'net_cost': donation_amount - tax_savings
        }
    
    def calculate_assurance_vie_tax(self, withdrawal_amount: float, contract_age: int, 
                                   premium_amount: float = None) -> dict:
        """Calculate assurance vie tax"""
        
        if contract_age < 8:
            # Before 8 years: full taxation
            taxable_amount = withdrawal_amount
            tax_rate = 0.30  # Flat rate
        else:
            # After 8 years: favorable taxation
            if premium_amount and withdrawal_amount <= premium_amount:
                # Withdrawal <= premiums: no tax
                taxable_amount = 0
                tax_rate = 0
            else:
                # Withdrawal > premiums: favorable rate
                taxable_amount = max(0, withdrawal_amount - (premium_amount or 0))
                tax_rate = 0.075  # 7.5% after 8 years
        
        tax_amount = taxable_amount * tax_rate
        
        return {
            'withdrawal_amount': withdrawal_amount,
            'contract_age': contract_age,
            'premium_amount': premium_amount,
            'taxable_amount': taxable_amount,
            'tax_rate': tax_rate,
            'tax_amount': tax_amount,
            'net_withdrawal': withdrawal_amount - tax_amount
        }
    
    def calculate_lbo_structure(self, company_value: float, debt_ratio: float = 0.7) -> dict:
        """Calculate LBO structure tax implications"""
        
        equity_amount = company_value * (1 - debt_ratio)
        debt_amount = company_value * debt_ratio
        
        # Interest deduction benefits
        interest_rate = 0.05  # 5% interest rate
        annual_interest = debt_amount * interest_rate
        
        # Tax savings from interest deduction
        tax_savings = annual_interest * 0.25  # Corporate tax rate
        
        return {
            'company_value': company_value,
            'debt_ratio': debt_ratio,
            'equity_amount': equity_amount,
            'debt_amount': debt_amount,
            'annual_interest': annual_interest,
            'tax_savings': tax_savings,
            'effective_cost_of_debt': interest_rate * (1 - 0.25)  # After tax cost
        }

