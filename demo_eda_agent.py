#!/usr/bin/env python3
"""
Demo script for EDA Agent
Creates sample data and demonstrates key features
"""

import pandas as pd
import numpy as np
import json
from pathlib import Path
import os

def create_sample_data():
    """Create sample datasets for demonstration"""
    
    # Create data directory
    data_dir = Path("./data")
    data_dir.mkdir(exist_ok=True)
    
    # Sample 1: Sales data
    np.random.seed(42)
    n_records = 1000
    
    sales_data = pd.DataFrame({
        'date': pd.date_range('2023-01-01', periods=n_records, freq='D'),
        'region': np.random.choice(['North', 'South', 'East', 'West'], n_records),
        'product': np.random.choice(['Product A', 'Product B', 'Product C', 'Product D'], n_records),
        'sales_amount': np.random.normal(1000, 300, n_records).round(2),
        'quantity': np.random.poisson(10, n_records),
        'customer_age': np.random.normal(35, 12, n_records).round().astype(int),
        'customer_segment': np.random.choice(['Premium', 'Standard', 'Basic'], n_records, p=[0.2, 0.5, 0.3])
    })
    
    # Add some realistic patterns
    sales_data.loc[sales_data['region'] == 'North', 'sales_amount'] *= 1.2
    sales_data.loc[sales_data['customer_segment'] == 'Premium', 'sales_amount'] *= 1.5
    sales_data.loc[sales_data['customer_age'] > 50, 'sales_amount'] *= 1.1
    
    sales_data.to_csv(data_dir / "sales_data.csv", index=False)
    print("✅ Created sales_data.csv")
    
    # Sample 2: Customer data
    customer_data = pd.DataFrame({
        'customer_id': range(1, 501),
        'name': [f'Customer_{i}' for i in range(1, 501)],
        'email': [f'customer{i}@email.com' for i in range(1, 501)],
        'registration_date': pd.date_range('2022-01-01', periods=500, freq='D'),
        'total_purchases': np.random.exponential(5, 500).round().astype(int),
        'lifetime_value': np.random.lognormal(6, 1, 500).round(2),
        'churn_risk': np.random.choice(['Low', 'Medium', 'High'], 500, p=[0.6, 0.3, 0.1])
    })
    
    customer_data.to_csv(data_dir / "customer_data.csv", index=False)
    print("✅ Created customer_data.csv")
    
    # Sample 3: Financial data (JSON format)
    financial_data = []
    for i in range(100):
        financial_data.append({
            'company': f'Company_{i+1}',
            'revenue': round(np.random.lognormal(15, 1), 2),
            'profit_margin': round(np.random.normal(0.15, 0.05), 3),
            'employees': np.random.randint(10, 10000),
            'industry': np.random.choice(['Tech', 'Finance', 'Healthcare', 'Retail', 'Manufacturing']),
            'founded_year': np.random.randint(1990, 2020)
        })
    
    with open(data_dir / "financial_data.json", 'w') as f:
        json.dump(financial_data, f, indent=2)
    print("✅ Created financial_data.json")
    
    # Sample 4: Time series data
    dates = pd.date_range('2023-01-01', '2023-12-31', freq='H')
    time_series_data = pd.DataFrame({
        'timestamp': dates,
        'temperature': 20 + 10 * np.sin(2 * np.pi * np.arange(len(dates)) / (24 * 365)) + np.random.normal(0, 2, len(dates)),
        'humidity': 50 + 20 * np.sin(2 * np.pi * np.arange(len(dates)) / (24 * 365) + np.pi/4) + np.random.normal(0, 5, len(dates)),
        'pressure': 1013 + 10 * np.sin(2 * np.pi * np.arange(len(dates)) / (24 * 30)) + np.random.normal(0, 3, len(dates))
    })
    
    time_series_data.to_parquet(data_dir / "weather_data.parquet", index=False)
    print("✅ Created weather_data.parquet")

def create_sample_code():
    """Create sample code snippets for demonstration"""
    
    code_dir = Path("./sample_code")
    code_dir.mkdir(exist_ok=True)
    
    # Sample analysis code
    analysis_code = '''
import pandas as pd
import plotly.express as px

def analyze_sales_by_region(df):
    """Analyze sales performance by region"""
    
    # Group by region and calculate metrics
    region_stats = df.groupby('region').agg({
        'sales_amount': ['sum', 'mean', 'count'],
        'quantity': 'sum'
    }).round(2)
    
    # Flatten column names
    region_stats.columns = ['total_sales', 'avg_sales', 'num_transactions', 'total_quantity']
    
    return region_stats

def create_sales_visualization(df):
    """Create sales visualization"""
    
    fig = px.box(df, x='region', y='sales_amount', 
                 title='Sales Distribution by Region')
    
    return fig
'''
    
    with open(code_dir / "sales_analysis.py", 'w') as f:
        f.write(analysis_code)
    print("✅ Created sample_code/sales_analysis.py")
    
    # Sample SQL queries
    sql_queries = '''
-- Customer segmentation analysis
SELECT 
    customer_segment,
    COUNT(*) as customer_count,
    AVG(sales_amount) as avg_sales,
    SUM(sales_amount) as total_sales
FROM sales_data 
GROUP BY customer_segment
ORDER BY total_sales DESC;

-- Monthly sales trend
SELECT 
    DATE_TRUNC('month', date) as month,
    SUM(sales_amount) as monthly_sales,
    COUNT(*) as transaction_count
FROM sales_data 
GROUP BY month
ORDER BY month;

-- Top performing products
SELECT 
    product,
    SUM(sales_amount) as total_revenue,
    SUM(quantity) as total_quantity,
    AVG(sales_amount) as avg_order_value
FROM sales_data 
GROUP BY product
ORDER BY total_revenue DESC;
'''
    
    with open(code_dir / "sample_queries.sql", 'w') as f:
        f.write(sql_queries)
    print("✅ Created sample_code/sample_queries.sql")

def print_demo_instructions():
    """Print instructions for using the demo"""
    
    print("\n" + "="*60)
    print("🎯 EDA AGENT DEMO SETUP COMPLETE")
    print("="*60)
    
    print("\n📊 Sample Data Created:")
    print("  • sales_data.csv - Sales transactions with regions and products")
    print("  • customer_data.csv - Customer information and metrics")
    print("  • financial_data.json - Company financial data")
    print("  • weather_data.parquet - Time series weather data")
    
    print("\n💻 Sample Code Created:")
    print("  • sales_analysis.py - Python analysis functions")
    print("  • sample_queries.sql - SQL analysis queries")
    
    print("\n🚀 To start the EDA Agent:")
    print("  1. Run: python run_eda_agent.py")
    print("  2. Open browser to: http://localhost:8501")
    print("  3. Upload sample data files from ./data/ directory")
    print("  4. Try these example queries:")
    
    print("\n💬 Example Questions to Ask:")
    print("  • 'Analyze the sales data and show trends by region'")
    print("  • 'What are the key statistics for customer lifetime value?'")
    print("  • 'Create a correlation matrix for the financial data'")
    print("  • 'Show me the distribution of sales amounts by customer segment'")
    print("  • 'Find outliers in the weather temperature data'")
    
    print("\n🔧 Features to Try:")
    print("  • Upload files using drag-and-drop")
    print("  • Add code context using the '➕ Add Code' button")
    print("  • Create folders to organize your analysis chats")
    print("  • Configure data connectors in the right sidebar")
    print("  • Export your analysis results")
    
    print("\n" + "="*60)

def main():
    """Main demo setup function"""
    
    print("🔧 Setting up EDA Agent Demo...")
    print("-" * 40)
    
    # Create sample data
    create_sample_data()
    
    # Create sample code
    create_sample_code()
    
    # Print instructions
    print_demo_instructions()

if __name__ == "__main__":
    main()
