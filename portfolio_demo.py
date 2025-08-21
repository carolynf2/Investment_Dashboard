from investment_dashboard import InvestmentDashboard
from datetime import datetime, timedelta
import json

def generate_sample_portfolio():
    """Generate sample investment portfolio data"""
    dashboard = InvestmentDashboard()
    
    # Set target allocation
    target_allocation = {
        'stocks': 60.0,
        'bonds': 25.0,
        'etf': 10.0,
        'cash': 5.0
    }
    dashboard.set_target_allocation(target_allocation)
    
    # Sample holdings data
    holdings_data = [
        # Stocks
        {
            'symbol': 'AAPL',
            'asset_type': 'stocks',
            'shares': 50,
            'purchase_price': 150.00,
            'current_price': 175.50,
            'purchase_date': '2023-06-15',
            'sector': 'Technology',
            'region': 'domestic'
        },
        {
            'symbol': 'MSFT',
            'asset_type': 'stocks',
            'shares': 30,
            'purchase_price': 280.00,
            'current_price': 310.25,
            'purchase_date': '2023-07-10',
            'sector': 'Technology',
            'region': 'domestic'
        },
        {
            'symbol': 'JNJ',
            'asset_type': 'stocks',
            'shares': 25,
            'purchase_price': 160.00,
            'current_price': 165.80,
            'purchase_date': '2023-05-20',
            'sector': 'Healthcare',
            'region': 'domestic'
        },
        {
            'symbol': 'TSM',
            'asset_type': 'stocks',
            'shares': 40,
            'purchase_price': 85.00,
            'current_price': 92.30,
            'purchase_date': '2023-08-05',
            'sector': 'Technology',
            'region': 'international'
        },
        # ETFs
        {
            'symbol': 'SPY',
            'asset_type': 'etf',
            'shares': 20,
            'purchase_price': 420.00,
            'current_price': 445.75,
            'purchase_date': '2023-04-12',
            'sector': 'Diversified',
            'region': 'domestic'
        },
        {
            'symbol': 'VTI',
            'asset_type': 'etf',
            'shares': 15,
            'purchase_price': 200.00,
            'current_price': 215.40,
            'purchase_date': '2023-09-01',
            'sector': 'Diversified',
            'region': 'domestic'
        },
        # Bonds
        {
            'symbol': 'TLT',
            'asset_type': 'bonds',
            'shares': 35,
            'purchase_price': 120.00,
            'current_price': 118.50,
            'purchase_date': '2023-03-15',
            'sector': 'Government Bonds',
            'region': 'domestic'
        },
        {
            'symbol': 'LQD',
            'asset_type': 'bonds',
            'shares': 25,
            'purchase_price': 110.00,
            'current_price': 112.75,
            'purchase_date': '2023-06-01',
            'sector': 'Corporate Bonds',
            'region': 'domestic'
        },
        # Cash equivalent
        {
            'symbol': 'CASH',
            'asset_type': 'cash',
            'shares': 1,
            'purchase_price': 2500.00,
            'current_price': 2500.00,
            'purchase_date': '2023-01-01',
            'sector': 'Cash',
            'region': 'domestic'
        }
    ]
    
    # Add holdings to portfolio
    for holding in holdings_data:
        dashboard.add_holding(**holding)
    
    # Add some sample transactions
    transactions = [
        ('AAPL', 'buy', 50, 150.00, '2023-06-15'),
        ('MSFT', 'buy', 30, 280.00, '2023-07-10'),
        ('SPY', 'buy', 20, 420.00, '2023-04-12'),
        ('AAPL', 'dividend', 0, 0.24, '2023-11-15'),
        ('MSFT', 'dividend', 0, 0.68, '2023-11-20')
    ]
    
    for symbol, t_type, shares, price, date in transactions:
        dashboard.add_transaction(symbol, t_type, shares, price, date)
    
    # Create portfolio snapshot
    dashboard.create_portfolio_snapshot()
    
    print("Sample portfolio data generated successfully!")
    return dashboard

def display_dashboard():
    """Display comprehensive investment dashboard"""
    dashboard = InvestmentDashboard()
    summary = dashboard.get_dashboard_summary()
    
    print("\n" + "="*80)
    print("PERSONAL INVESTMENT DASHBOARD")
    print("="*80)
    
    # Portfolio Performance
    print("\nPORTFOLIO PERFORMANCE:")
    print("-" * 40)
    perf = summary['portfolio_performance']
    print(f"Total Portfolio Value: ${perf['total_current_value']:,.2f}")
    print(f"Total Cost Basis: ${perf['total_cost_basis']:,.2f}")
    print(f"Total Gain/Loss: ${perf['total_gain_loss']:,.2f}")
    print(f"Total Return: {perf['total_return_pct']:.2f}%")
    print(f"Number of Holdings: {perf['num_holdings']}")
    print(f"Largest Holding: {perf['largest_holding']} ({perf['largest_holding_pct']:.1f}%)")
    
    # Asset Allocation
    print("\nASSET ALLOCATION ANALYSIS:")
    print("-" * 40)
    allocation = summary['asset_allocation']
    print(f"{'Asset Type':<15} {'Current %':<10} {'Target %':<10} {'Difference':<12} {'Value':<12}")
    print("-" * 65)
    for asset_type, data in allocation.items():
        diff_str = f"{data['difference_pct']:+.1f}%"
        print(f"{asset_type:<15} {data['current_pct']:<10.1f} {data['target_pct']:<10.1f} {diff_str:<12} ${data['current_value']:>10,.0f}")
    
    # Returns Analysis
    print("\nRETURNS ANALYSIS:")
    print("-" * 40)
    returns_30d = summary['returns_30d']
    returns_1y = summary['returns_1y']
    print(f"30-Day Return: {returns_30d['period_return_pct']:+.2f}%")
    print(f"1-Year Return: {returns_1y['period_return_pct']:+.2f}%")
    print(f"Annualized Return (30d): {returns_30d['annualized_return_pct']:+.2f}%")
    print(f"Annualized Return (1y): {returns_1y['annualized_return_pct']:+.2f}%")
    
    # Top Holdings
    print("\nTOP HOLDINGS:")
    print("-" * 40)
    top_holdings = summary['top_holdings']
    print(f"{'Symbol':<8} {'Type':<8} {'Shares':<8} {'Value':<12} {'Gain/Loss':<12} {'Return %':<10}")
    print("-" * 65)
    for holding in top_holdings:
        print(f"{holding['symbol']:<8} {holding['asset_type']:<8} {holding['shares']:<8.1f} "
              f"${holding['current_value']:<11,.0f} ${holding['gain_loss']:<11,.0f} "
              f"{holding['gain_loss_pct']:<10.1f}%")
    
    # Rebalancing Recommendations
    print("\nREBALANCING RECOMMENDATIONS:")
    print("-" * 40)
    recommendations = summary['rebalancing_recommendations']
    
    if recommendations:
        print(f"{'Asset Type':<12} {'Action':<6} {'Priority':<8} {'Difference':<12} {'Amount':<12}")
        print("-" * 55)
        for rec in recommendations:
            print(f"{rec['asset_type']:<12} {rec['action']:<6} {rec['priority']:<8} "
                  f"{rec['difference_pct']:+.1f}%{'':<7} ${rec['adjustment_amount']:>10,.0f}")
        
        print("\nREBALANCING INSIGHTS:")
        high_priority = [r for r in recommendations if r['priority'] == 'HIGH']
        if high_priority:
            print("WARNING: High priority rebalancing needed:")
            for rec in high_priority:
                action_verb = "Reduce" if rec['action'] == "SELL" else "Increase"
                print(f"   - {action_verb} {rec['asset_type']} allocation by ${rec['adjustment_amount']:,.0f}")
        else:
            print("GOOD: Portfolio is well-balanced within acceptable thresholds")
    else:
        print("EXCELLENT: No rebalancing needed - portfolio is well-balanced!")
    
    # Portfolio Health Score
    print("\nPORTFOLIO HEALTH SCORE:")
    print("-" * 40)
    
    # Calculate health score based on various factors
    health_factors = []
    
    # Diversification score (number of holdings)
    num_holdings = perf['num_holdings']
    if num_holdings >= 8:
        diversification_score = 100
    elif num_holdings >= 5:
        diversification_score = 80
    else:
        diversification_score = 60
    health_factors.append(('Diversification', diversification_score))
    
    # Allocation balance score
    max_deviation = max([abs(data['difference_pct']) for data in allocation.values()])
    if max_deviation <= 5:
        balance_score = 100
    elif max_deviation <= 10:
        balance_score = 80
    else:
        balance_score = 60
    health_factors.append(('Asset Balance', balance_score))
    
    # Performance score
    total_return = perf['total_return_pct']
    if total_return >= 10:
        performance_score = 100
    elif total_return >= 5:
        performance_score = 80
    elif total_return >= 0:
        performance_score = 70
    else:
        performance_score = 50
    health_factors.append(('Performance', performance_score))
    
    # Overall health score
    overall_score = sum([score for _, score in health_factors]) / len(health_factors)
    
    for factor, score in health_factors:
        status = "EXCELLENT" if score >= 80 else "GOOD" if score >= 70 else "POOR"
        print(f"{factor}: {score}/100 ({status})")
    
    print(f"\nOverall Health Score: {overall_score:.0f}/100", end="")
    if overall_score >= 80:
        print(" - EXCELLENT")
    elif overall_score >= 70:
        print(" - GOOD")
    else:
        print(" - NEEDS ATTENTION")
    
    print(f"\nLast Updated: {summary['last_updated']}")
    
    dashboard.close()

if __name__ == "__main__":
    # Generate sample data
    dashboard = generate_sample_portfolio()
    dashboard.close()
    
    # Display dashboard
    display_dashboard()