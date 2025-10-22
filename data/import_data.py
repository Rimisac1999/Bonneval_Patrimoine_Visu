import json
import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager

def import_initial_data():
    """Import initial de Bonneval family data into database"""
    
    # Load initial data
    with open('data/initial_data.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Initialize database manager
    db = DatabaseManager()
    
    print("Importing family members...")
    for member in data['family_members']:
        db.add_family_member(
            name=member['name'],
            role=member['role'],
            age=member['age'],
            status=member['status'],
            nationality=member['nationality'],
            fiscal_status=member['fiscal_status']
        )
    
    print("Importing assets...")
    for asset in data['assets']:
        db.add_asset(
            name=asset['name'],
            asset_type=asset['asset_type'],
            current_value=asset['current_value'],
            acquisition_value=asset['acquisition_value'],
            acquisition_date=asset['acquisition_date'],
            ownership_structure=asset['ownership_structure'],
            owner_percentages=asset['owner_percentages'],
            annual_yield=asset['annual_yield'],
            notes=asset['notes']
        )
    
    print("Importing liabilities...")
    for liability in data['liabilities']:
        db.add_liability(
            name=liability['name'],
            liability_type=liability['liability_type'],
            outstanding_amount=liability['outstanding_amount'],
            original_amount=liability['original_amount'],
            interest_rate=liability['interest_rate'],
            monthly_payment=liability['monthly_payment'],
            remaining_months=liability['remaining_months'],
            start_date=liability['start_date'],
            end_date=liability['end_date'],
            ownership_structure=liability['ownership_structure'],
            owner_percentages=liability['owner_percentages'],
            notes=liability['notes']
        )
    
    print("Importing income streams...")
    for income in data['income_streams']:
        db.add_income_stream(
            name=income['name'],
            income_type=income['income_type'],
            annual_amount=income['annual_amount'],
            monthly_amount=income['monthly_amount'],
            source=income['source'],
            owner=income['owner'],
            taxable=income['taxable'],
            social_charges=income['social_charges'],
            notes=income['notes']
        )
    
    print("Importing scenarios...")
    for scenario in data['scenarios']:
        scenario_id = db.create_scenario(
            name=scenario['name'],
            description=scenario['description']
        )
        if not scenario['is_active']:
            # Deactivate scenario if not active
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE scenarios SET is_active = 0 WHERE id = ?", (scenario_id,))
            conn.commit()
            conn.close()
    
    print("Importing scenario parameters...")
    for param in data['scenario_parameters']:
        db.set_scenario_parameter(
            scenario_id=param['scenario_id'],
            parameter_name=param['parameter_name'],
            parameter_value=param['parameter_value'],
            parameter_type=param['parameter_type']
        )
    
    print("Data import completed successfully!")
    
    # Display summary
    net_worth = db.get_net_worth()
    cash_flow = db.get_annual_cash_flow()
    
    print(f"\nSummary:")
    print(f"Total Assets: €{net_worth['total_assets']:,.0f}")
    print(f"Total Liabilities: €{net_worth['total_liabilities']:,.0f}")
    print(f"Net Worth: €{net_worth['net_worth']:,.0f}")
    print(f"Annual Income: €{cash_flow['total_income']:,.0f}")
    print(f"Annual Debt Payments: €{cash_flow['total_debt_payments']:,.0f}")
    print(f"Net Cash Flow: €{cash_flow['net_cash_flow']:,.0f}")

if __name__ == "__main__":
    import_initial_data()
