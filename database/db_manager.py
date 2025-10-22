import sqlite3
import json
import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime

class DatabaseManager:
    """Manages SQLite database operations for patrimoine data"""
    
    def __init__(self, db_path: str = "database/patrimoine.db"):
        self.db_path = db_path
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict]:
        """Execute query and return results as list of dictionaries"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute(query, params)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        finally:
            conn.close()
    
    def execute_update(self, query: str, params: tuple = ()) -> int:
        """Execute update/insert query and return last row id"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(query, params)
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()
    
    # Family Members CRUD
    def get_family_members(self) -> List[Dict]:
        """Get all family members"""
        return self.execute_query("SELECT * FROM family_members ORDER BY name")
    
    def add_family_member(self, name: str, role: str, age: int, status: str, 
                         nationality: str = "Française", fiscal_status: str = None) -> int:
        """Add new family member"""
        query = """
            INSERT INTO family_members (name, role, age, status, nationality, fiscal_status)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        return self.execute_update(query, (name, role, age, status, nationality, fiscal_status))
    
    # Assets CRUD
    def get_assets(self) -> List[Dict]:
        """Get all assets"""
        return self.execute_query("SELECT * FROM assets ORDER BY name")
    
    def get_assets_by_type(self, asset_type: str) -> List[Dict]:
        """Get assets by type"""
        return self.execute_query("SELECT * FROM assets WHERE asset_type = ? ORDER BY name", (asset_type,))
    
    def add_asset(self, name: str, asset_type: str, current_value: float, 
                  acquisition_value: float = None, acquisition_date: str = None,
                  ownership_structure: str = None, owner_percentages: str = None,
                  annual_yield: float = 0, notes: str = None) -> int:
        """Add new asset"""
        query = """
            INSERT INTO assets (name, asset_type, current_value, acquisition_value, 
                              acquisition_date, ownership_structure, owner_percentages, 
                              annual_yield, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        return self.execute_update(query, (name, asset_type, current_value, acquisition_value,
                                         acquisition_date, ownership_structure, owner_percentages,
                                         annual_yield, notes))
    
    def update_asset_value(self, asset_id: int, new_value: float) -> None:
        """Update asset current value"""
        query = "UPDATE assets SET current_value = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        self.execute_update(query, (new_value, asset_id))
    
    # Liabilities CRUD
    def get_liabilities(self) -> List[Dict]:
        """Get all liabilities"""
        return self.execute_query("SELECT * FROM liabilities ORDER BY name")
    
    def add_liability(self, name: str, liability_type: str, outstanding_amount: float,
                     original_amount: float = None, interest_rate: float = None,
                     monthly_payment: float = None, remaining_months: int = None,
                     start_date: str = None, end_date: str = None,
                     ownership_structure: str = None, owner_percentages: str = None,
                     notes: str = None) -> int:
        """Add new liability"""
        query = """
            INSERT INTO liabilities (name, liability_type, outstanding_amount, original_amount,
                                   interest_rate, monthly_payment, remaining_months,
                                   start_date, end_date, ownership_structure, owner_percentages, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        return self.execute_update(query, (name, liability_type, outstanding_amount, original_amount,
                                         interest_rate, monthly_payment, remaining_months,
                                         start_date, end_date, ownership_structure, owner_percentages, notes))
    
    # Income Streams CRUD
    def get_income_streams(self) -> List[Dict]:
        """Get all income streams"""
        return self.execute_query("SELECT * FROM income_streams ORDER BY owner, name")
    
    def get_income_by_owner(self, owner: str) -> List[Dict]:
        """Get income streams by owner"""
        return self.execute_query("SELECT * FROM income_streams WHERE owner = ? ORDER BY name", (owner,))
    
    def add_income_stream(self, name: str, income_type: str, annual_amount: float,
                         monthly_amount: float = None, source: str = None, owner: str = None,
                         taxable: bool = True, social_charges: bool = True, notes: str = None) -> int:
        """Add new income stream"""
        if monthly_amount is None:
            monthly_amount = annual_amount / 12
        
        query = """
            INSERT INTO income_streams (name, income_type, annual_amount, monthly_amount,
                                      source, owner, taxable, social_charges, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        return self.execute_update(query, (name, income_type, annual_amount, monthly_amount,
                                         source, owner, taxable, social_charges, notes))
    
    # Scenarios CRUD
    def get_scenarios(self) -> List[Dict]:
        """Get all scenarios"""
        return self.execute_query("SELECT * FROM scenarios ORDER BY created_at DESC")
    
    def get_active_scenario(self) -> Optional[Dict]:
        """Get active scenario"""
        results = self.execute_query("SELECT * FROM scenarios WHERE is_active = 1 LIMIT 1")
        return results[0] if results else None
    
    def create_scenario(self, name: str, description: str = None) -> int:
        """Create new scenario"""
        # Deactivate all other scenarios
        self.execute_update("UPDATE scenarios SET is_active = 0")
        
        # Create new scenario as active
        query = "INSERT INTO scenarios (name, description, is_active) VALUES (?, ?, 1)"
        return self.execute_update(query, (name, description))
    
    def set_active_scenario(self, scenario_id: int) -> None:
        """Set scenario as active"""
        # Deactivate all scenarios
        self.execute_update("UPDATE scenarios SET is_active = 0")
        # Activate selected scenario
        self.execute_update("UPDATE scenarios SET is_active = 1 WHERE id = ?", (scenario_id,))
    
    # Scenario Parameters CRUD
    def get_scenario_parameters(self, scenario_id: int) -> List[Dict]:
        """Get parameters for a scenario"""
        return self.execute_query("SELECT * FROM scenario_parameters WHERE scenario_id = ?", (scenario_id,))
    
    def set_scenario_parameter(self, scenario_id: int, parameter_name: str, 
                              parameter_value: str, parameter_type: str = "string") -> int:
        """Set scenario parameter"""
        # Delete existing parameter if exists
        self.execute_update("DELETE FROM scenario_parameters WHERE scenario_id = ? AND parameter_name = ?",
                          (scenario_id, parameter_name))
        
        # Insert new parameter
        query = """
            INSERT INTO scenario_parameters (scenario_id, parameter_name, parameter_value, parameter_type)
            VALUES (?, ?, ?, ?)
        """
        return self.execute_update(query, (scenario_id, parameter_name, parameter_value, parameter_type))
    
    # Projections CRUD
    def get_projections(self, scenario_id: int = None, year: int = None) -> List[Dict]:
        """Get projections"""
        query = "SELECT * FROM projections WHERE 1=1"
        params = []
        
        if scenario_id:
            query += " AND scenario_id = ?"
            params.append(scenario_id)
        
        if year:
            query += " AND year = ?"
            params.append(year)
        
        query += " ORDER BY year, asset_id, liability_id"
        return self.execute_query(query, tuple(params))
    
    def add_projection(self, year: int, scenario_id: int = None, asset_id: int = None,
                      liability_id: int = None, projected_value: float = None,
                      projected_income: float = None, projected_expense: float = None,
                      notes: str = None) -> int:
        """Add projection"""
        query = """
            INSERT INTO projections (year, scenario_id, asset_id, liability_id,
                                   projected_value, projected_income, projected_expense, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        return self.execute_update(query, (year, scenario_id, asset_id, liability_id,
                                         projected_value, projected_income, projected_expense, notes))
    
    # Tax Calculations CRUD
    def get_tax_calculations(self, scenario_id: int = None, year: int = None) -> List[Dict]:
        """Get tax calculations"""
        query = "SELECT * FROM tax_calculations WHERE 1=1"
        params = []
        
        if scenario_id:
            query += " AND scenario_id = ?"
            params.append(scenario_id)
        
        if year:
            query += " AND year = ?"
            params.append(year)
        
        query += " ORDER BY year, person_name"
        return self.execute_query(query, tuple(params))
    
    def add_tax_calculation(self, scenario_id: int, year: int, person_name: str,
                           income_type: str, gross_income: float, taxable_income: float,
                           income_tax: float, social_charges: float, total_tax: float,
                           effective_rate: float) -> int:
        """Add tax calculation"""
        query = """
            INSERT INTO tax_calculations (scenario_id, year, person_name, income_type,
                                        gross_income, taxable_income, income_tax,
                                        social_charges, total_tax, effective_rate)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        return self.execute_update(query, (scenario_id, year, person_name, income_type,
                                         gross_income, taxable_income, income_tax,
                                         social_charges, total_tax, effective_rate))
    
    # Utility methods
    def get_net_worth(self) -> Dict[str, float]:
        """Calculate current net worth"""
        assets = self.get_assets()
        liabilities = self.get_liabilities()
        
        total_assets = sum(asset['current_value'] for asset in assets)
        total_liabilities = sum(liability['outstanding_amount'] for liability in liabilities)
        
        return {
            'total_assets': total_assets,
            'total_liabilities': total_liabilities,
            'net_worth': total_assets - total_liabilities
        }
    
    def update_asset(self, asset_id: int, **kwargs) -> None:
        """Update asset with new values"""
        # Build update query dynamically
        update_fields = []
        params = []
        
        for field, value in kwargs.items():
            if field in ['name', 'asset_type', 'current_value', 'acquisition_value', 
                        'acquisition_date', 'ownership_structure', 'owner_percentages', 
                        'annual_yield', 'notes']:
                update_fields.append(f"{field} = ?")
                params.append(value)
        
        if update_fields:
            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            query = f"UPDATE assets SET {', '.join(update_fields)} WHERE id = ?"
            params.append(asset_id)
            self.execute_update(query, tuple(params))
    
    def delete_asset(self, asset_id: int) -> None:
        """Delete asset by ID"""
        query = "DELETE FROM assets WHERE id = ?"
        self.execute_update(query, (asset_id,))
    
    def update_liability(self, liability_id: int, **kwargs) -> None:
        """Update liability with new values"""
        # Build update query dynamically
        update_fields = []
        params = []
        
        for field, value in kwargs.items():
            if field in ['name', 'liability_type', 'outstanding_amount', 'original_amount',
                        'interest_rate', 'monthly_payment', 'remaining_months', 'start_date',
                        'end_date', 'ownership_structure', 'owner_percentages', 'notes']:
                update_fields.append(f"{field} = ?")
                params.append(value)
        
        if update_fields:
            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            query = f"UPDATE liabilities SET {', '.join(update_fields)} WHERE id = ?"
            params.append(liability_id)
            self.execute_update(query, tuple(params))
    
    def delete_liability(self, liability_id: int) -> None:
        """Delete liability by ID"""
        query = "DELETE FROM liabilities WHERE id = ?"
        self.execute_update(query, (liability_id,))
    
    def update_income_stream(self, income_id: int, **kwargs) -> None:
        """Update income stream with new values"""
        # Build update query dynamically
        update_fields = []
        params = []
        
        for field, value in kwargs.items():
            if field in ['name', 'income_type', 'annual_amount', 'monthly_amount',
                        'source', 'owner', 'taxable', 'social_charges', 'notes']:
                update_fields.append(f"{field} = ?")
                params.append(value)
        
        if update_fields:
            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            query = f"UPDATE income_streams SET {', '.join(update_fields)} WHERE id = ?"
            params.append(income_id)
            self.execute_update(query, tuple(params))
    
    def delete_income_stream(self, income_id: int) -> None:
        """Delete income stream by ID"""
        query = "DELETE FROM income_streams WHERE id = ?"
        self.execute_update(query, (income_id,))
    
    def update_family_member(self, member_id: int, **kwargs) -> None:
        """Update family member with new values"""
        # Build update query dynamically
        update_fields = []
        params = []
        
        for field, value in kwargs.items():
            if field in ['name', 'role', 'age', 'status', 'nationality', 'fiscal_status']:
                update_fields.append(f"{field} = ?")
                params.append(value)
        
        if update_fields:
            query = f"UPDATE family_members SET {', '.join(update_fields)} WHERE id = ?"
            params.append(member_id)
            self.execute_update(query, tuple(params))
    
    def delete_family_member(self, member_id: int) -> None:
        """Delete family member by ID"""
        query = "DELETE FROM family_members WHERE id = ?"
        self.execute_update(query, (member_id,))
    
    def get_annual_cash_flow(self) -> Dict[str, float]:
        """Calculate annual cash flow"""
        income_streams = self.get_income_streams()
        liabilities = self.get_liabilities()
        
        total_income = sum(stream['annual_amount'] for stream in income_streams)
        total_debt_payments = sum(liability['monthly_payment'] * 12 for liability in liabilities 
                                if liability['monthly_payment'] is not None)
        
        return {
            'total_income': total_income,
            'total_debt_payments': total_debt_payments,
            'net_cash_flow': total_income - total_debt_payments
        }

