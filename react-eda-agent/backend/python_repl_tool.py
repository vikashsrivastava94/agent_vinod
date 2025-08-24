#!/usr/bin/env python3
"""
Python REPL Tool for executing code and showing results
"""

import sys
import io
import contextlib
import traceback
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, Any, Optional, List
import base64
from pathlib import Path

class PythonREPL:
    """Python REPL for executing code with proper output capture"""
    
    def __init__(self):
        self.globals_dict = {
            'pd': pd,
            'np': np,
            'plt': plt,
            'sns': sns,
            'px': px,
            'go': go,
            '__builtins__': __builtins__
        }
        self.execution_history = []
    
    def execute_code(self, code: str, description: str = "") -> Dict[str, Any]:
        """Execute Python code and capture all outputs"""
        
        execution_result = {
            "code": code,
            "description": description,
            "success": False,
            "output": "",
            "error": "",
            "plots": [],
            "variables_created": [],
            "execution_time": None
        }
        
        try:
            # Capture stdout and stderr
            old_stdout = sys.stdout
            old_stderr = sys.stderr
            
            stdout_capture = io.StringIO()
            stderr_capture = io.StringIO()
            
            sys.stdout = stdout_capture
            sys.stderr = stderr_capture
            
            # Clear any existing plots
            plt.clf()
            plt.close('all')
            
            # Track variables before execution
            vars_before = set(self.globals_dict.keys())
            
            # Execute the code
            import time
            start_time = time.time()
            
            # Handle both expressions and statements
            try:
                # Try to compile as expression first
                compiled_code = compile(code, '<string>', 'eval')
                result = eval(compiled_code, self.globals_dict)
                if result is not None:
                    print(repr(result))
            except SyntaxError:
                # If it fails, compile as statement
                compiled_code = compile(code, '<string>', 'exec')
                exec(compiled_code, self.globals_dict)
            
            end_time = time.time()
            execution_result["execution_time"] = round(end_time - start_time, 3)
            
            # Capture output
            sys.stdout = old_stdout
            sys.stderr = old_stderr
            
            stdout_content = stdout_capture.getvalue()
            stderr_content = stderr_capture.getvalue()
            
            execution_result["output"] = stdout_content
            if stderr_content:
                execution_result["error"] = stderr_content
            
            # Track new variables
            vars_after = set(self.globals_dict.keys())
            new_vars = vars_after - vars_before
            execution_result["variables_created"] = list(new_vars)
            
            # Handle matplotlib plots
            if plt.get_fignums():
                for fig_num in plt.get_fignums():
                    fig = plt.figure(fig_num)
                    
                    # Save plot to base64
                    img_buffer = io.BytesIO()
                    fig.savefig(img_buffer, format='png', bbox_inches='tight', dpi=150)
                    img_buffer.seek(0)
                    img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
                    
                    execution_result["plots"].append({
                        "type": "matplotlib",
                        "data": f"data:image/png;base64,{img_base64}",
                        "figure_number": fig_num
                    })
                    
                    plt.close(fig)
            
            execution_result["success"] = True
            
        except Exception as e:
            sys.stdout = old_stdout
            sys.stderr = old_stderr
            
            execution_result["error"] = f"{type(e).__name__}: {str(e)}"
            execution_result["traceback"] = traceback.format_exc()
            execution_result["success"] = False
        
        # Add to history
        self.execution_history.append(execution_result)
        
        return execution_result
    
    def get_variable_info(self, var_name: str) -> Dict[str, Any]:
        """Get information about a variable"""
        if var_name not in self.globals_dict:
            return {"exists": False}
        
        var = self.globals_dict[var_name]
        info = {
            "exists": True,
            "type": type(var).__name__,
            "value": str(var)[:500] + "..." if len(str(var)) > 500 else str(var)
        }
        
        # Special handling for pandas DataFrames
        if isinstance(var, pd.DataFrame):
            info.update({
                "shape": var.shape,
                "columns": var.columns.tolist(),
                "dtypes": var.dtypes.to_dict(),
                "head": var.head().to_dict(),
                "memory_usage": var.memory_usage(deep=True).sum()
            })
        
        # Special handling for numpy arrays
        elif isinstance(var, np.ndarray):
            info.update({
                "shape": var.shape,
                "dtype": str(var.dtype),
                "size": var.size
            })
        
        return info
    
    def list_variables(self) -> Dict[str, Any]:
        """List all user-defined variables"""
        user_vars = {}
        builtin_names = set(dir(__builtins__)) if hasattr(__builtins__, '__iter__') else set()
        
        for name, value in self.globals_dict.items():
            if (not name.startswith('_') and 
                name not in builtin_names and 
                name not in ['pd', 'np', 'plt', 'sns', 'px', 'go']):
                
                user_vars[name] = {
                    "type": type(value).__name__,
                    "value": str(value)[:100] + "..." if len(str(value)) > 100 else str(value)
                }
        
        return user_vars
    
    def clear_variables(self, keep_imports: bool = True) -> Dict[str, Any]:
        """Clear all user-defined variables"""
        if keep_imports:
            # Keep only the imports
            self.globals_dict = {
                'pd': pd,
                'np': np,
                'plt': plt,
                'sns': sns,
                'px': px,
                'go': go,
                '__builtins__': __builtins__
            }
        else:
            self.globals_dict = {'__builtins__': __builtins__}
        
        return {"message": "Variables cleared successfully"}
    
    def get_execution_history(self) -> List[Dict[str, Any]]:
        """Get the execution history"""
        return self.execution_history
    
    def generate_analysis_code(self, df_name: str, analysis_type: str) -> str:
        """Generate common analysis code patterns"""
        
        code_templates = {
            "basic_info": f"""
# Basic information about the dataset
print("Dataset Shape:", {df_name}.shape)
print("\\nColumn Info:")
print({df_name}.info())
print("\\nFirst 5 rows:")
print({df_name}.head())
print("\\nDescriptive Statistics:")
print({df_name}.describe())
""",
            
            "missing_data": f"""
# Missing data analysis
missing_data = {df_name}.isnull().sum()
missing_percent = ({df_name}.isnull().sum() / len({df_name})) * 100

missing_df = pd.DataFrame({{
    'Missing Count': missing_data,
    'Missing Percentage': missing_percent
}})
missing_df = missing_df[missing_df['Missing Count'] > 0].sort_values('Missing Count', ascending=False)

print("Missing Data Summary:")
print(missing_df)

# Visualize missing data
if len(missing_df) > 0:
    plt.figure(figsize=(10, 6))
    missing_df['Missing Percentage'].plot(kind='bar')
    plt.title('Missing Data Percentage by Column')
    plt.ylabel('Percentage Missing')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()
""",
            
            "correlation": f"""
# Correlation analysis for numeric columns
numeric_cols = {df_name}.select_dtypes(include=[np.number]).columns
if len(numeric_cols) > 1:
    correlation_matrix = {df_name}[numeric_cols].corr()
    
    plt.figure(figsize=(12, 8))
    sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, 
                square=True, fmt='.2f')
    plt.title('Correlation Matrix')
    plt.tight_layout()
    plt.show()
    
    print("Correlation Matrix:")
    print(correlation_matrix)
else:
    print("Not enough numeric columns for correlation analysis")
""",
            
            "distribution": f"""
# Distribution analysis
numeric_cols = {df_name}.select_dtypes(include=[np.number]).columns

if len(numeric_cols) > 0:
    n_cols = min(len(numeric_cols), 4)
    n_rows = (len(numeric_cols) + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 4*n_rows))
    if n_rows == 1:
        axes = [axes] if n_cols == 1 else axes
    else:
        axes = axes.flatten()
    
    for i, col in enumerate(numeric_cols):
        if i < len(axes):
            {df_name}[col].hist(bins=30, ax=axes[i], alpha=0.7)
            axes[i].set_title(f'Distribution of {{col}}')
            axes[i].set_xlabel(col)
            axes[i].set_ylabel('Frequency')
    
    # Hide empty subplots
    for i in range(len(numeric_cols), len(axes)):
        axes[i].set_visible(False)
    
    plt.tight_layout()
    plt.show()
""",
            
            "outliers": f"""
# Outlier detection using boxplots
numeric_cols = {df_name}.select_dtypes(include=[np.number]).columns

if len(numeric_cols) > 0:
    n_cols = min(len(numeric_cols), 3)
    n_rows = (len(numeric_cols) + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 4*n_rows))
    if n_rows == 1:
        axes = [axes] if n_cols == 1 else axes
    else:
        axes = axes.flatten()
    
    for i, col in enumerate(numeric_cols):
        if i < len(axes):
            {df_name}.boxplot(column=col, ax=axes[i])
            axes[i].set_title(f'Outliers in {{col}}')
    
    # Hide empty subplots
    for i in range(len(numeric_cols), len(axes)):
        axes[i].set_visible(False)
    
    plt.tight_layout()
    plt.show()
    
    # Statistical outlier detection
    for col in numeric_cols:
        Q1 = {df_name}[col].quantile(0.25)
        Q3 = {df_name}[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = {df_name}[(({df_name}[col] < lower_bound) | ({df_name}[col] > upper_bound))]
        print(f"{{col}}: {{len(outliers)}} outliers detected")
"""
        }
        
        return code_templates.get(analysis_type, f"# Analysis type '{analysis_type}' not found")
