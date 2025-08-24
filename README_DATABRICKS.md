# 🚀 Databricks AI Code Generator

## Overview

This enhanced agent uses LLM to **generate PySpark code** instead of passing data directly to the LLM. The generated code is then executed in a **real Databricks environment**, allowing you to:

1. **Track code generation patterns** - See what types of analysis code the AI creates
2. **Monitor execution in Databricks** - Watch real code run on your data
3. **Understand agent reasoning** - Analyze the generated code to understand the AI's approach
4. **Scale to large datasets** - Process data that's too large to pass to LLM directly

## 🏗️ Architecture Changes

### Before (Original Approach)
```
User Query → [File Data + Query] → LLM → Analysis Response
```

### After (New Approach)
```
User Query → [File Metadata + Query] → LLM → Generated Code → Databricks Execution → Results
```

## 🔧 Key Components

### 1. **app_databricks.py** - Main Application
- Streamlit interface for the new architecture
- File upload and metadata extraction
- Code generation using LLM
- Real Databricks execution
- Execution tracking and analytics

### 2. **databricks_integration.py** - Databricks Client
- Real Databricks REST API integration
- Cluster management and code execution
- File upload to DBFS
- Execution result processing
- Code execution tracking

### 3. **databricks_code_generator.py** - Simulated Version
- Demonstrates the concept with simulated execution
- Useful for testing without Databricks access
- Shows the UI and workflow

### 4. **setup_databricks.py** - Configuration Helper
- Interactive setup for Databricks credentials
- Connection testing
- Sample data generation

## 🚀 Getting Started

### Step 1: Setup Databricks Connection

```bash
cd /home/ec2-user/vikash/agent_vinod
python setup_databricks.py
```

This will:
- Guide you through credential setup
- Test your Databricks connection
- Create sample data for testing

### Step 2: Configure Credentials

**Option A: Configuration File**
```json
{
  "workspace_url": "https://your-workspace.databricks.com",
  "access_token": "your-databricks-access-token",
  "default_cluster_id": "your-cluster-id"
}
```

**Option B: Environment Variables**
```bash
export DATABRICKS_WORKSPACE_URL="https://your-workspace.databricks.com"
export DATABRICKS_ACCESS_TOKEN="your-access-token"
export DATABRICKS_DEFAULT_CLUSTER="your-cluster-id"
```

### Step 3: Run the Application

```bash
# For real Databricks integration
streamlit run app_databricks.py

# For simulated version (no Databricks needed)
streamlit run databricks_code_generator.py
```

## 📊 How It Works

### 1. **File Analysis (No Data to LLM)**
- Upload CSV, TXT, or JSON files
- Extract metadata: columns, data types, shape, etc.
- **Only metadata** is used for code generation
- Files are uploaded to Databricks DBFS

### 2. **Code Generation**
- LLM receives file metadata and analysis request
- Generates production-ready PySpark code
- Includes error handling, logging, and best practices
- Code is optimized for Databricks environment

### 3. **Databricks Execution**
- Code is executed on real Databricks cluster
- Execution is monitored and logged
- Results are captured and displayed
- Performance metrics are tracked

### 4. **Analysis Tracking**
- Track what types of code are generated
- Monitor execution patterns
- Analyze success rates and performance
- Understand the agent's analytical approach

## 🧮 Example Code Generation

**User Request:** "Create a correlation analysis and heatmap"

**Generated Code:**
```python
# Execution tracking and setup
import time
from datetime import datetime
from pyspark.sql import SparkSession
import matplotlib.pyplot as plt
import seaborn as sns

print(f"🚀 Starting analysis at {datetime.now()}")
execution_start_time = time.time()

try:
    # Initialize Spark session
    spark = SparkSession.builder.appName("AI_Generated_Analysis").getOrCreate()
    print("✅ Spark session initialized")
    
    # Load data from DBFS
    df = spark.read.csv("/FileStore/shared_uploads/agent_data/sales_data.csv", 
                        header=True, inferSchema=True)
    print(f"📊 Loaded data: {df.count()} rows")
    
    # Convert to Pandas for correlation analysis
    pandas_df = df.toPandas()
    
    # Calculate correlation matrix
    numeric_cols = pandas_df.select_dtypes(include=['number']).columns
    correlation_matrix = pandas_df[numeric_cols].corr()
    
    # Create heatmap
    plt.figure(figsize=(10, 8))
    sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
    plt.title('Correlation Matrix Heatmap')
    plt.tight_layout()
    
    # Display results
    display(correlation_matrix)
    plt.show()
    
    # Save results to Delta table
    correlation_df = spark.createDataFrame(correlation_matrix.reset_index())
    correlation_df.write.mode("overwrite").saveAsTable("correlation_analysis")
    
    execution_time = time.time() - execution_start_time
    print(f"✅ Analysis completed successfully in {execution_time:.2f} seconds")
    
except Exception as e:
    execution_time = time.time() - execution_start_time
    print(f"❌ Analysis failed after {execution_time:.2f} seconds")
    print(f"Error: {str(e)}")
    raise e
```

## 📈 Benefits of This Approach

### 1. **Scalability**
- Handle large datasets that can't fit in LLM context
- Process data directly in Databricks compute environment
- No data transfer limitations

### 2. **Transparency**
- See exactly what code the AI generates
- Understand the analytical approach
- Debug and modify generated code

### 3. **Real Execution**
- Code runs on actual data in Databricks
- Real performance metrics and results
- Production-ready analysis environment

### 4. **Pattern Analysis**
- Track what types of analysis the AI performs
- Identify common code patterns
- Understand AI reasoning through generated code

### 5. **Security**
- Data never leaves your Databricks environment
- Only metadata is shared with LLM
- Full control over code execution

## 🔍 Monitoring & Analytics

The application tracks:

- **Execution Metrics**: Success rate, execution time, error patterns
- **Code Patterns**: Types of operations generated (joins, aggregations, ML, etc.)
- **Performance**: Cluster utilization, execution efficiency
- **Analysis Types**: Most common analysis requests and approaches

## 🛠️ Advanced Features

### Custom Code Templates
Modify the code generation prompts to include your organization's:
- Coding standards
- Security requirements
- Performance optimizations
- Specific libraries or frameworks

### Integration with MLflow
Generated code can include MLflow tracking for:
- Experiment logging
- Model versioning
- Performance monitoring

### Delta Lake Integration
Automatic integration with Delta Lake for:
- Data versioning
- ACID transactions
- Time travel queries

## 🚨 Troubleshooting

### Connection Issues
1. Verify workspace URL format
2. Check access token permissions
3. Ensure cluster is running
4. Test network connectivity

### Code Execution Failures
1. Check cluster resources
2. Verify file upload to DBFS
3. Review generated code for errors
4. Check Databricks logs

### Performance Issues
1. Monitor cluster utilization
2. Optimize generated code
3. Consider cluster scaling
4. Review data partitioning

## 📚 Next Steps

1. **Test with Sample Data**: Use `sample_analysis.py` to create test datasets
2. **Customize Code Generation**: Modify prompts for your specific needs
3. **Integrate with CI/CD**: Automate code generation and testing
4. **Scale to Production**: Deploy on larger clusters with real datasets

## 🤝 Contributing

To extend this framework:
1. Add new code generation templates
2. Implement additional Databricks features
3. Create custom analysis patterns
4. Enhance monitoring and analytics

---

**🎯 Goal**: Understand how AI agents analyze data by observing the code they generate and execute, rather than just seeing their final conclusions.
