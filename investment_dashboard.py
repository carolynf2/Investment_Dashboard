import sqlite3
import pandas as pd
from datetime import datetime, date, timedelta
from typing import Dict, List, Any, Tuple
import json
import numpy as np

class InvestmentDashboard:
    def __init__(self, db_path: str = "investment_portfolio.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
    
    def create_tables(self):
        """Create database tables for investment portfolio tracking"""
        cursor = self.conn.cursor()
        
        # Holdings table - current portfolio positions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS holdings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                asset_type TEXT NOT NULL, -- stocks, bonds, etf, mutual_fund, crypto, cash
                shares REAL NOT NULL,
                purchase_price REAL NOT NULL,
                current_price REAL NOT NULL,
                purchase_date DATE NOT NULL,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                sector TEXT,
                region TEXT -- domestic, international, emerging
            )
        ''')
        
        # Price history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                price REAL NOT NULL,
                date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(symbol, date)
            )
        ''')
        
        # Transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                transaction_type TEXT NOT NULL, -- buy, sell, dividend
                shares REAL NOT NULL,
                price REAL NOT NULL,
                total_amount REAL NOT NULL,
                transaction_date DATE NOT NULL,
                fees REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Target allocation table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS target_allocation (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_type TEXT NOT NULL UNIQUE,
                target_percentage REAL NOT NULL,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Portfolio snapshots for historical tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS portfolio_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_value REAL NOT NULL,
                total_cost_basis REAL NOT NULL,
                total_gain_loss REAL NOT NULL,
                snapshot_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def add_holding(self, symbol: str, asset_type: str, shares: float, 
                   purchase_price: float, current_price: float, 
                   purchase_date: str, sector: str = None, region: str = "domestic") -> int:
        """Add a new holding to the portfolio"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO holdings (
                symbol, asset_type, shares, purchase_price, current_price,
                purchase_date, sector, region
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (symbol, asset_type, shares, purchase_price, current_price, 
              purchase_date, sector, region))
        self.conn.commit()
        return cursor.lastrowid
    
    def update_price(self, symbol: str, new_price: float, date: str = None):
        """Update current price for a holding"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        cursor = self.conn.cursor()
        
        # Update holdings table
        cursor.execute('''
            UPDATE holdings SET current_price = ?, last_updated = CURRENT_TIMESTAMP
            WHERE symbol = ?
        ''', (new_price, symbol))
        
        # Add to price history
        cursor.execute('''
            INSERT OR REPLACE INTO price_history (symbol, price, date)
            VALUES (?, ?, ?)
        ''', (symbol, new_price, date))
        
        self.conn.commit()
    
    def add_transaction(self, symbol: str, transaction_type: str, shares: float,
                       price: float, transaction_date: str, fees: float = 0) -> int:
        """Record a transaction"""
        total_amount = shares * price + fees
        
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO transactions (
                symbol, transaction_type, shares, price, total_amount,
                transaction_date, fees
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (symbol, transaction_type, shares, price, total_amount, 
              transaction_date, fees))
        self.conn.commit()
        return cursor.lastrowid
    
    def set_target_allocation(self, allocations: Dict[str, float]):
        """Set target asset allocation percentages"""
        cursor = self.conn.cursor()
        
        for asset_type, percentage in allocations.items():
            cursor.execute('''
                INSERT OR REPLACE INTO target_allocation (asset_type, target_percentage)
                VALUES (?, ?)
            ''', (asset_type, percentage))
        
        self.conn.commit()
    
    def get_current_portfolio(self) -> pd.DataFrame:
        """Get current portfolio holdings with calculations"""
        query = '''
            SELECT 
                symbol, asset_type, shares, purchase_price, current_price,
                purchase_date, sector, region,
                (shares * purchase_price) as cost_basis,
                (shares * current_price) as current_value,
                (shares * current_price - shares * purchase_price) as gain_loss,
                ((current_price - purchase_price) / purchase_price * 100) as gain_loss_pct
            FROM holdings
            WHERE shares > 0
            ORDER BY current_value DESC
        '''
        return pd.read_sql_query(query, self.conn)
    
    def calculate_portfolio_performance(self) -> Dict[str, float]:
        """Calculate overall portfolio performance metrics"""
        df = self.get_current_portfolio()
        
        if df.empty:
            return {}
        
        total_cost_basis = df['cost_basis'].sum()
        total_current_value = df['current_value'].sum()
        total_gain_loss = df['gain_loss'].sum()
        
        performance = {
            'total_cost_basis': total_cost_basis,
            'total_current_value': total_current_value,
            'total_gain_loss': total_gain_loss,
            'total_return_pct': (total_gain_loss / total_cost_basis * 100) if total_cost_basis > 0 else 0,
            'num_holdings': len(df),
            'largest_holding': df.iloc[0]['symbol'] if len(df) > 0 else None,
            'largest_holding_pct': (df.iloc[0]['current_value'] / total_current_value * 100) if len(df) > 0 else 0
        }
        
        return performance
    
    def analyze_asset_allocation(self) -> Dict[str, Any]:
        """Analyze current vs target asset allocation"""
        df = self.get_current_portfolio()
        
        if df.empty:
            return {}
        
        # Calculate current allocation
        total_value = df['current_value'].sum()
        current_allocation = df.groupby('asset_type')['current_value'].sum() / total_value * 100
        
        # Get target allocation
        target_query = "SELECT asset_type, target_percentage FROM target_allocation"
        target_df = pd.read_sql_query(target_query, self.conn)
        target_allocation = dict(zip(target_df['asset_type'], target_df['target_percentage']))
        
        # Calculate allocation differences
        allocation_analysis = {}
        for asset_type in set(list(current_allocation.index) + list(target_allocation.keys())):
            current_pct = current_allocation.get(asset_type, 0)
            target_pct = target_allocation.get(asset_type, 0)
            difference = current_pct - target_pct
            
            allocation_analysis[asset_type] = {
                'current_pct': current_pct,
                'target_pct': target_pct,
                'difference_pct': difference,
                'current_value': df[df['asset_type'] == asset_type]['current_value'].sum() if asset_type in current_allocation.index else 0
            }
        
        return allocation_analysis
    
    def calculate_returns(self, period_days: int = 30) -> Dict[str, float]:
        """Calculate returns over specified period"""
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=period_days)).strftime('%Y-%m-%d')
        
        # Get current portfolio value
        current_performance = self.calculate_portfolio_performance()
        current_value = current_performance.get('total_current_value', 0)
        
        # Get historical value (simplified - using current holdings with historical prices)
        cursor = self.conn.cursor()
        
        returns_data = {
            'period_days': period_days,
            'start_date': start_date,
            'end_date': end_date,
            'current_value': current_value,
            'period_return_pct': 0,  # Simplified for demo
            'annualized_return_pct': 0
        }
        
        # In a real implementation, you would calculate based on historical portfolio values
        # For demo purposes, we'll simulate some returns
        if period_days <= 30:
            returns_data['period_return_pct'] = np.random.uniform(-5, 8)
        elif period_days <= 365:
            returns_data['period_return_pct'] = np.random.uniform(-15, 25)
        
        # Annualized return calculation
        if period_days > 0:
            returns_data['annualized_return_pct'] = (
                (1 + returns_data['period_return_pct'] / 100) ** (365 / period_days) - 1
            ) * 100
        
        return returns_data
    
    def generate_rebalancing_recommendations(self, threshold_pct: float = 5.0) -> List[Dict[str, Any]]:
        """Generate rebalancing recommendations"""
        allocation_analysis = self.analyze_asset_allocation()
        portfolio_performance = self.calculate_portfolio_performance()
        total_value = portfolio_performance.get('total_current_value', 0)
        
        recommendations = []
        
        for asset_type, data in allocation_analysis.items():
            difference = data['difference_pct']
            
            if abs(difference) > threshold_pct:
                target_value = (data['target_pct'] / 100) * total_value
                current_value = data['current_value']
                adjustment_needed = target_value - current_value
                
                action = "SELL" if difference > 0 else "BUY"
                
                recommendations.append({
                    'asset_type': asset_type,
                    'action': action,
                    'current_pct': data['current_pct'],
                    'target_pct': data['target_pct'],
                    'difference_pct': difference,
                    'current_value': current_value,
                    'target_value': target_value,
                    'adjustment_amount': abs(adjustment_needed),
                    'priority': 'HIGH' if abs(difference) > 10 else 'MEDIUM'
                })
        
        # Sort by priority and difference magnitude
        recommendations.sort(key=lambda x: (x['priority'] == 'HIGH', abs(x['difference_pct'])), reverse=True)
        
        return recommendations
    
    def create_portfolio_snapshot(self):
        """Create a snapshot of current portfolio for historical tracking"""
        performance = self.calculate_portfolio_performance()
        
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO portfolio_snapshots (
                total_value, total_cost_basis, total_gain_loss, snapshot_date
            ) VALUES (?, ?, ?, ?)
        ''', (
            performance.get('total_current_value', 0),
            performance.get('total_cost_basis', 0),
            performance.get('total_gain_loss', 0),
            datetime.now().strftime('%Y-%m-%d')
        ))
        self.conn.commit()
    
    def get_dashboard_summary(self) -> Dict[str, Any]:
        """Get comprehensive dashboard summary"""
        summary = {
            'portfolio_performance': self.calculate_portfolio_performance(),
            'asset_allocation': self.analyze_asset_allocation(),
            'returns_30d': self.calculate_returns(30),
            'returns_1y': self.calculate_returns(365),
            'rebalancing_recommendations': self.generate_rebalancing_recommendations(),
            'top_holdings': self.get_current_portfolio().head(5).to_dict('records'),
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return summary
    
    def close(self):
        """Close database connection"""
        self.conn.close()