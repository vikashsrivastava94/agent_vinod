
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
