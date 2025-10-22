import sqlite3
import os
from datetime import datetime

def init_database():
    """Initialize SQLite database with all required tables"""
    
    # Create database directory if it doesn't exist
    os.makedirs('database', exist_ok=True)
    
    # Connect to database
    conn = sqlite3.connect('database/patrimoine.db')
    cursor = conn.cursor()
    
    # Create tables
    tables = {
        'family_members': '''
            CREATE TABLE IF NOT EXISTS family_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                age INTEGER,
                status TEXT NOT NULL,
                nationality TEXT DEFAULT 'Française',
                fiscal_status TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''',
        
        'assets': '''
            CREATE TABLE IF NOT EXISTS assets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                asset_type TEXT NOT NULL,
                current_value REAL NOT NULL,
                acquisition_value REAL,
                acquisition_date DATE,
                ownership_structure TEXT,
                owner_percentages TEXT, -- JSON string for multiple owners
                annual_yield REAL DEFAULT 0,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''',
        
        'liabilities': '''
            CREATE TABLE IF NOT EXISTS liabilities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                liability_type TEXT NOT NULL,
                outstanding_amount REAL NOT NULL,
                original_amount REAL,
                interest_rate REAL,
                monthly_payment REAL,
                remaining_months INTEGER,
                start_date DATE,
                end_date DATE,
                ownership_structure TEXT,
                owner_percentages TEXT, -- JSON string for multiple owners
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''',
        
        'income_streams': '''
            CREATE TABLE IF NOT EXISTS income_streams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                income_type TEXT NOT NULL,
                annual_amount REAL NOT NULL,
                monthly_amount REAL,
                source TEXT NOT NULL,
                owner TEXT NOT NULL,
                taxable BOOLEAN DEFAULT TRUE,
                social_charges BOOLEAN DEFAULT TRUE,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''',
        
        'scenarios': '''
            CREATE TABLE IF NOT EXISTS scenarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                is_active BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''',
        
        'scenario_parameters': '''
            CREATE TABLE IF NOT EXISTS scenario_parameters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scenario_id INTEGER NOT NULL,
                parameter_name TEXT NOT NULL,
                parameter_value TEXT NOT NULL,
                parameter_type TEXT DEFAULT 'string',
                FOREIGN KEY (scenario_id) REFERENCES scenarios (id) ON DELETE CASCADE
            )
        ''',
        
        'projections': '''
            CREATE TABLE IF NOT EXISTS projections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year INTEGER NOT NULL,
                scenario_id INTEGER,
                asset_id INTEGER,
                liability_id INTEGER,
                projected_value REAL,
                projected_income REAL,
                projected_expense REAL,
                notes TEXT,
                FOREIGN KEY (scenario_id) REFERENCES scenarios (id),
                FOREIGN KEY (asset_id) REFERENCES assets (id),
                FOREIGN KEY (liability_id) REFERENCES liabilities (id)
            )
        ''',
        
        'tax_calculations': '''
            CREATE TABLE IF NOT EXISTS tax_calculations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scenario_id INTEGER,
                year INTEGER NOT NULL,
                person_name TEXT NOT NULL,
                income_type TEXT NOT NULL,
                gross_income REAL NOT NULL,
                taxable_income REAL NOT NULL,
                income_tax REAL NOT NULL,
                social_charges REAL NOT NULL,
                total_tax REAL NOT NULL,
                effective_rate REAL NOT NULL,
                FOREIGN KEY (scenario_id) REFERENCES scenarios (id)
            )
        '''
    }
    
    # Execute table creation
    for table_name, sql in tables.items():
        cursor.execute(sql)
        print(f"Created table: {table_name}")
    
    # Create indexes for better performance
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_assets_type ON assets(asset_type)",
        "CREATE INDEX IF NOT EXISTS idx_liabilities_type ON liabilities(liability_type)",
        "CREATE INDEX IF NOT EXISTS idx_income_owner ON income_streams(owner)",
        "CREATE INDEX IF NOT EXISTS idx_projections_year ON projections(year)",
        "CREATE INDEX IF NOT EXISTS idx_tax_calculations_person ON tax_calculations(person_name)"
    ]
    
    for index_sql in indexes:
        cursor.execute(index_sql)
    
    # Commit and close
    conn.commit()
    conn.close()
    
    print("Database initialization completed successfully!")

if __name__ == "__main__":
    init_database()

