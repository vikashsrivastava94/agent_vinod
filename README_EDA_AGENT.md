# EDA Agent - Robust Data Analysis Application

A comprehensive Streamlit-based application for exploratory data analysis with AI-powered insights.

## Features

### 🎯 Three-Pane Layout
- **Left Sidebar**: Chat history management with folder organization
- **Center Panel**: Main chat interface (60% width) with rich content display
- **Right Sidebar**: Settings and data connector configurations

### 💬 Chat Management
- Create new chats and organize them in folders
- Drag and drop chats between folders
- Chat history with timestamps and message counts
- Export chat conversations to JSON

### 🤖 AI Model Support
- **Claude 3.5 Sonnet** (Recommended)
- **Claude 4 Sonnet**
- **Claude 4 Opus**
- **GPT-4o**
- **GPT-o3-mini**

### 📊 Data Connectors
- **Amazon S3**: Connect to S3 buckets with IAM role or access keys
- **SQL Databases**: PostgreSQL, MySQL, SQL Server, Oracle, SQLite
- **Local Files**: CSV, Excel, JSON, Parquet, Feather, HDF5
- **Databricks**: Integration with Databricks clusters

### 🔧 Advanced Features
- **Code Context**: Add Python, SQL, R, or JavaScript code to chat context
- **Data Upload**: Drag-and-drop file upload with automatic analysis
- **Rich Visualizations**: Interactive Plotly charts and tables
- **Metric Highlighting**: Automatic highlighting of numbers and key metrics
- **Tool Call Visibility**: See agent thinking process and tool usage
- **Streaming Responses**: Real-time response streaming (when supported)

## Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd /home/ec2-user/vikash/agent_vinod
   ```

2. **Install required packages**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python run_eda_agent.py
   ```

   Or directly with Streamlit:
   ```bash
   streamlit run eda_agent_app.py
   ```

## Configuration

### AWS Configuration
For S3 and Bedrock access, ensure your AWS credentials are configured:

```bash
aws configure
```

Or use IAM roles if running on EC2.

### Model API Keys
- **OpenAI**: Set your API key in the right sidebar settings
- **Anthropic/Bedrock**: Uses AWS credentials (no separate API key needed)

### Databricks Setup
1. Enter your Databricks workspace URL
2. Provide access token
3. Select available cluster from the dropdown

## Usage

### Starting a New Analysis
1. Click "➕ New Chat" in the left sidebar
2. Upload data using the file uploader or "📊 Add Data" button
3. Ask questions about your data in natural language

### Example Queries
- "Analyze the sales data and show trends by region"
- "What are the key statistics for this dataset?"
- "Create a correlation matrix for numeric columns"
- "Show me the distribution of customer ages"
- "Find outliers in the revenue column"

### Adding Context
- **Code**: Click "➕ Add Code" to provide existing analysis code
- **Data**: Click "📊 Add Data" to specify file paths or S3 locations
- **Files**: Drag and drop files directly into the upload area

### Organizing Chats
1. Create folders using the "Create New Folder" option
2. Move chats to folders using the 📁 button
3. Expand folders to see contained chats
4. Delete chats or folders as needed

## File Structure

```
agent_vinod/
├── eda_agent_app.py              # Main application file
├── run_eda_agent.py              # Run script
├── requirements.txt              # Python dependencies
├── components/
│   ├── sidebar_left.py           # Left sidebar component
│   ├── sidebar_right.py          # Right sidebar component
│   ├── chat_interface.py         # Main chat interface
│   ├── data_manager.py           # Data connection manager
│   └── model_manager.py          # AI model manager
├── utils/
│   ├── session_state.py          # Session state management
│   └── file_handler.py           # File operations
├── uploads/                      # Uploaded files directory
├── temp/                         # Temporary files
├── exports/                      # Exported analysis results
└── data/                         # Sample data files
```

## Supported Data Formats

### Input Formats
- **CSV**: Comma-separated values
- **Excel**: .xlsx, .xls files
- **JSON**: JSON arrays of objects
- **Parquet**: Apache Parquet format
- **Feather**: Apache Arrow Feather format
- **HDF5**: Hierarchical Data Format

### Output Formats
- **Interactive Tables**: Sortable and filterable DataFrames
- **Plotly Charts**: Interactive visualizations
- **Metrics Cards**: Key performance indicators
- **Code Blocks**: Generated Python/SQL code
- **Export Options**: JSON, CSV, Excel downloads

## Advanced Configuration

### Model Parameters
- **Temperature**: Control response creativity (0.0-1.0)
- **Max Tokens**: Maximum response length
- **Streaming**: Enable real-time response streaming

### Plot Settings
- **Theme**: Choose from plotly, plotly_white, plotly_dark, ggplot2, seaborn
- **Dimensions**: Set default plot width and height
- **Auto-save**: Automatically save analysis results

### Execution Settings
- **Timeout**: Set maximum code execution time
- **Show Code**: Display generated code blocks
- **Show Thinking**: Display agent reasoning process

## Troubleshooting

### Common Issues

1. **Import Errors**: Install missing packages with `pip install -r requirements.txt`

2. **AWS Connection Issues**: 
   - Check AWS credentials: `aws sts get-caller-identity`
   - Verify IAM permissions for S3 and Bedrock

3. **Database Connection Failures**:
   - Verify connection parameters
   - Check network connectivity
   - Ensure database drivers are installed

4. **File Upload Problems**:
   - Check file format is supported
   - Verify file size limits
   - Ensure sufficient disk space

### Performance Tips

1. **Large Datasets**: Use sampling for initial analysis
2. **Memory Usage**: Monitor DataFrame memory usage in file info
3. **Response Time**: Adjust model parameters for faster responses
4. **Storage**: Regularly clean up temp files

## Security Considerations

- **API Keys**: Store securely, never commit to version control
- **Data Privacy**: Uploaded files are stored locally
- **Network**: Use HTTPS in production environments
- **Access Control**: Implement authentication for multi-user deployments

## Contributing

To extend the application:

1. **Add New Data Connectors**: Extend `DataManager` class
2. **Support New Models**: Update `ModelManager` configuration
3. **Custom Visualizations**: Add new plot types to chat interface
4. **Additional File Formats**: Extend `FileHandler` class

## License

This project is part of the agent_vinod framework for robust data analysis.
