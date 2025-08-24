#!/usr/bin/env python3
"""
Demo script showing how the agent generates code instead of analyzing data directly.
"""

import pandas as pd
import json
from datetime import datetime
from bedrock_integration import invoke_model

def create_sample_data():
    """Create sample data for demonstration."""
    
    # Sample e-commerce data
    data = {
        'order_id': range(1, 101),
        'customer_id': [f'CUST_{i:04d}' for i in range(1, 101)],
        'product_category': ['Electronics', 'Clothing', 'Books', 'Home'] * 25,
        'order_amount': [100, 250, 75, 150, 300] * 20,
        'order_date': pd.date_range('2023-01-01', periods=100, freq='D'),
        'customer_age': [25, 35, 45, 30, 40] * 20,
        'region': ['North', 'South', 'East', 'West'] * 25
    }
    
    return pd.DataFrame(data)

def extract_metadata(df, filename):
    """Extract metadata from dataframe (what gets sent to LLM)."""
    
    return {
        'filename': filename,
        'shape': df.shape,
        'columns': df.columns.tolist(),
        'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()},
        'numeric_columns': df.select_dtypes(include=['number']).columns.tolist(),
        'categorical_columns': df.select_dtypes(include=['object']).columns.tolist(),
        'sample_data': df.head(2).to_dict('records'),
        'dbfs_path': f"/FileStore/shared_uploads/agent_data/{filename}"
    }

def generate_databricks_code(request, metadata):
    """Generate PySpark code for the analysis request."""
    
    files_context = f"""
File: {metadata['filename']} (uploaded to {metadata['dbfs_path']})
- Shape: {metadata['shape'][0]} rows × {metadata['shape'][1]} columns
- Columns: {', '.join(metadata['columns'])}
- Numeric columns: {', '.join(metadata['numeric_columns'])}
- Categorical columns: {', '.join(metadata['categorical_columns'])}
- Load with: spark.read.csv("{metadata['dbfs_path']}", header=True, inferSchema=True)
"""

    system_prompt = f"""You are an expert PySpark developer for Databricks. Generate production-ready PySpark code.

Available file in DBFS:
{files_context}

Requirements:
1. Load data from DBFS path
2. Include proper imports and error handling
3. Use display() for showing results
4. Add execution tracking with print statements
5. Include comments explaining each step
6. Follow Databricks best practices

Generate clean, executable PySpark code."""

    prompt = f"""Generate PySpark code for Databricks to: {request}

Include:
- Data loading from DBFS
- Proper error handling
- Execution tracking
- Results display with display()
- Performance monitoring

Return only executable Python code."""

    try:
        code = invoke_model(
            model_name="Titan Text G1 - Express",
            prompt=prompt,
            temperature=0.1,
            max_tokens=2000,
            system_prompt=system_prompt
        )
        return code
    except Exception as e:
        return f"# Error generating code: {str(e)}"

def main():
    """Main demo function."""
    
    print("🚀 Databricks Code Generation Demo")
    print("=" * 50)
    print(f"⏰ Started at: {datetime.now()}")
    
    # 1. Create sample data
    print("\n1. 📊 Creating sample e-commerce data...")
    df = create_sample_data()
    print(f"   Created dataset: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"   Columns: {', '.join(df.columns.tolist())}")
    
    # 2. Extract metadata (this is what goes to LLM)
    print("\n2. 📋 Extracting metadata (sent to LLM)...")
    metadata = extract_metadata(df, "ecommerce_orders.csv")
    metadata_size = len(json.dumps(metadata, default=str))
    data_size = len(df.to_string())
    
    print(f"   Metadata size: {metadata_size} characters")
    print(f"   Full data size: {data_size} characters")
    print(f"   Reduction: {((data_size - metadata_size) / data_size * 100):.1f}% less data to LLM")
    
    # 3. Generate code for different analysis requests
    requests = [
        "Create summary statistics for all numeric columns",
        "Analyze sales trends by product category over time",
        "Find top customers by total order amount",
        "Create age group analysis with visualizations"
    ]
    
    print(f"\n3. 🤖 Generating code for {len(requests)} analysis requests...")
    
    for i, request in enumerate(requests, 1):
        print(f"\n   Request {i}: {request}")
        print("   🔄 Generating PySpark code...")
        
        code = generate_databricks_code(request, metadata)
        
        if code and not code.startswith("# Error"):
            print("   ✅ Code generated successfully!")
            print(f"   📏 Code length: {len(code)} characters")
            print(f"   📝 Lines: {len(code.splitlines())} lines")
            
            # Show code preview
            print("   📋 Code preview:")
            print("   " + "=" * 40)
            lines = code.split('\n')[:8]  # First 8 lines
            for line in lines:
                print("   " + line)
            if len(code.split('\n')) > 8:
                print("   ...")
            print("   " + "=" * 40)
            
        else:
            print("   ❌ Code generation failed")
    
    print("\n" + "=" * 60)
    print("🎯 KEY BENEFITS OF THIS APPROACH")
    print("=" * 60)
    
    print("\n✅ ADVANTAGES:")
    print("   1. 🔒 Data Privacy: Raw data never leaves Databricks")
    print("   2. 📈 Scalability: Handle datasets of any size")
    print("   3. 🔍 Transparency: See exactly what code AI generates")
    print("   4. 🛠️  Customization: Modify generated code as needed")
    print("   5. 📊 Monitoring: Track AI's analytical approaches")
    print("   6. ⚡ Performance: Execute on powerful Databricks clusters")
    
    print("\n🚀 NEXT STEPS:")
    print("   1. Open: http://localhost:8502 (Databricks app)")
    print("   2. Upload your data files")
    print("   3. Request analysis (e.g., 'Create customer segmentation')")
    print("   4. Watch AI generate PySpark code")
    print("   5. See code execute in your Databricks cluster!")
    print("   6. Monitor execution patterns and performance")
    
    print(f"\n⏰ Demo completed at: {datetime.now()}")

if __name__ == "__main__":
    main()
