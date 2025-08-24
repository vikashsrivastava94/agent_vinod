import pandas as pd
import boto3
import sqlalchemy
from typing import Dict, List, Any, Optional, Union
import os
import json
from pathlib import Path
import streamlit as st

class DataManager:
    """Manages data connections and operations"""
    
    def __init__(self):
        self.s3_client = None
        self.sql_engines = {}
        self.databricks_client = None
    
    def connect_s3(self, config: Dict[str, str]) -> bool:
        """Connect to S3 with given configuration"""
        
        try:
            if config.get('use_iam_role', True):
                # Use IAM role
                self.s3_client = boto3.client(
                    's3',
                    region_name=config.get('region', 'us-east-1')
                )
            else:
                # Use access keys
                self.s3_client = boto3.client(
                    's3',
                    aws_access_key_id=config['access_key'],
                    aws_secret_access_key=config['secret_key'],
                    region_name=config.get('region', 'us-east-1')
                )
            
            # Test connection
            self.s3_client.list_buckets()
            return True
            
        except Exception as e:
            st.error(f"S3 connection failed: {str(e)}")
            return False
    
    def connect_sql(self, config: Dict[str, str]) -> bool:
        """Connect to SQL database with given configuration"""
        
        try:
            db_type = config['type'].lower()
            
            # Build connection string
            if db_type == 'postgresql':
                connection_string = f"postgresql://{config['username']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"
            elif db_type == 'mysql':
                connection_string = f"mysql+pymysql://{config['username']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"
            elif db_type == 'sqlite':
                connection_string = f"sqlite:///{config['database']}"
            else:
                raise ValueError(f"Unsupported database type: {db_type}")
            
            # Create engine
            engine = sqlalchemy.create_engine(connection_string)
            
            # Test connection
            with engine.connect() as conn:
                conn.execute(sqlalchemy.text("SELECT 1"))
            
            self.sql_engines[db_type] = engine
            return True
            
        except Exception as e:
            st.error(f"SQL connection failed: {str(e)}")
            return False
    
    def load_data(self, path: str, **kwargs) -> Optional[pd.DataFrame]:
        """Load data from various sources"""
        
        try:
            if path.startswith('s3://'):
                return self._load_from_s3(path, **kwargs)
            elif path.startswith('sql://'):
                return self._load_from_sql(path, **kwargs)
            else:
                return self._load_from_file(path, **kwargs)
                
        except Exception as e:
            st.error(f"Failed to load data from {path}: {str(e)}")
            return None
    
    def _load_from_s3(self, s3_path: str, **kwargs) -> pd.DataFrame:
        """Load data from S3"""
        
        if not self.s3_client:
            raise ValueError("S3 client not initialized")
        
        # Parse S3 path
        path_parts = s3_path.replace('s3://', '').split('/', 1)
        bucket = path_parts[0]
        key = path_parts[1] if len(path_parts) > 1 else ''
        
        # Download file to temporary location
        temp_file = f"/tmp/{os.path.basename(key)}"
        self.s3_client.download_file(bucket, key, temp_file)
        
        # Load based on file extension
        return self._load_from_file(temp_file, **kwargs)
    
    def _load_from_sql(self, sql_path: str, **kwargs) -> pd.DataFrame:
        """Load data from SQL database"""
        
        # Parse SQL path: sql://db_type/query or sql://db_type/table
        path_parts = sql_path.replace('sql://', '').split('/', 1)
        db_type = path_parts[0]
        query_or_table = path_parts[1] if len(path_parts) > 1 else ''
        
        if db_type not in self.sql_engines:
            raise ValueError(f"No connection to {db_type} database")
        
        engine = self.sql_engines[db_type]
        
        # Determine if it's a query or table name
        if query_or_table.upper().startswith('SELECT'):
            # It's a query
            return pd.read_sql(query_or_table, engine)
        else:
            # It's a table name
            return pd.read_sql_table(query_or_table, engine)
    
    def _load_from_file(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Load data from local file"""
        
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.csv':
            return pd.read_csv(file_path, **kwargs)
        elif file_ext in ['.xlsx', '.xls']:
            return pd.read_excel(file_path, **kwargs)
        elif file_ext == '.json':
            return pd.read_json(file_path, **kwargs)
        elif file_ext == '.parquet':
            return pd.read_parquet(file_path, **kwargs)
        elif file_ext == '.feather':
            return pd.read_feather(file_path, **kwargs)
        elif file_ext in ['.h5', '.hdf5']:
            return pd.read_hdf(file_path, **kwargs)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
    
    def save_data(self, df: pd.DataFrame, path: str, **kwargs) -> bool:
        """Save DataFrame to various destinations"""
        
        try:
            if path.startswith('s3://'):
                return self._save_to_s3(df, path, **kwargs)
            else:
                return self._save_to_file(df, path, **kwargs)
                
        except Exception as e:
            st.error(f"Failed to save data to {path}: {str(e)}")
            return False
    
    def _save_to_s3(self, df: pd.DataFrame, s3_path: str, **kwargs) -> bool:
        """Save DataFrame to S3"""
        
        if not self.s3_client:
            raise ValueError("S3 client not initialized")
        
        # Parse S3 path
        path_parts = s3_path.replace('s3://', '').split('/', 1)
        bucket = path_parts[0]
        key = path_parts[1] if len(path_parts) > 1 else ''
        
        # Save to temporary file first
        temp_file = f"/tmp/{os.path.basename(key)}"
        self._save_to_file(df, temp_file, **kwargs)
        
        # Upload to S3
        self.s3_client.upload_file(temp_file, bucket, key)
        
        # Clean up temp file
        os.remove(temp_file)
        
        return True
    
    def _save_to_file(self, df: pd.DataFrame, file_path: str, **kwargs) -> bool:
        """Save DataFrame to local file"""
        
        file_ext = Path(file_path).suffix.lower()
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        if file_ext == '.csv':
            df.to_csv(file_path, index=False, **kwargs)
        elif file_ext in ['.xlsx', '.xls']:
            df.to_excel(file_path, index=False, **kwargs)
        elif file_ext == '.json':
            df.to_json(file_path, **kwargs)
        elif file_ext == '.parquet':
            df.to_parquet(file_path, **kwargs)
        elif file_ext == '.feather':
            df.to_feather(file_path, **kwargs)
        elif file_ext in ['.h5', '.hdf5']:
            df.to_hdf(file_path, key='data', **kwargs)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
        
        return True
    
    def get_data_info(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get comprehensive information about a DataFrame"""
        
        info = {
            'shape': df.shape,
            'columns': list(df.columns),
            'dtypes': df.dtypes.to_dict(),
            'memory_usage': df.memory_usage(deep=True).sum(),
            'null_counts': df.isnull().sum().to_dict(),
            'duplicate_rows': df.duplicated().sum(),
        }
        
        # Numeric columns statistics
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            info['numeric_stats'] = df[numeric_cols].describe().to_dict()
        
        # Categorical columns statistics
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns
        if len(categorical_cols) > 0:
            info['categorical_stats'] = {}
            for col in categorical_cols:
                info['categorical_stats'][col] = {
                    'unique_count': df[col].nunique(),
                    'top_values': df[col].value_counts().head().to_dict()
                }
        
        return info
    
    def list_s3_objects(self, bucket: str, prefix: str = '') -> List[str]:
        """List objects in S3 bucket"""
        
        if not self.s3_client:
            raise ValueError("S3 client not initialized")
        
        response = self.s3_client.list_objects_v2(
            Bucket=bucket,
            Prefix=prefix
        )
        
        return [obj['Key'] for obj in response.get('Contents', [])]
    
    def list_sql_tables(self, db_type: str) -> List[str]:
        """List tables in SQL database"""
        
        if db_type not in self.sql_engines:
            raise ValueError(f"No connection to {db_type} database")
        
        engine = self.sql_engines[db_type]
        
        with engine.connect() as conn:
            if db_type == 'postgresql':
                result = conn.execute(sqlalchemy.text(
                    "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"
                ))
            elif db_type == 'mysql':
                result = conn.execute(sqlalchemy.text("SHOW TABLES"))
            elif db_type == 'sqlite':
                result = conn.execute(sqlalchemy.text(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ))
            else:
                raise ValueError(f"Unsupported database type: {db_type}")
            
            return [row[0] for row in result]
