import os
import shutil
import mimetypes
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
import json
import streamlit as st

class FileHandler:
    """Handles file operations and management"""
    
    def __init__(self):
        self.upload_dir = Path("./uploads")
        self.temp_dir = Path("./temp")
        self.exports_dir = Path("./exports")
        
        # Create directories if they don't exist
        for directory in [self.upload_dir, self.temp_dir, self.exports_dir]:
            directory.mkdir(exist_ok=True)
    
    def save_uploaded_file(self, uploaded_file) -> str:
        """Save an uploaded file and return the path"""
        
        try:
            # Generate unique filename to avoid conflicts
            timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{uploaded_file.name}"
            file_path = self.upload_dir / filename
            
            # Save the file
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            return str(file_path)
            
        except Exception as e:
            st.error(f"Error saving file: {str(e)}")
            raise
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """Get comprehensive information about a file"""
        
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        stat = path.stat()
        
        info = {
            'name': path.name,
            'size': stat.st_size,
            'size_human': self._format_file_size(stat.st_size),
            'extension': path.suffix.lower(),
            'mime_type': mimetypes.guess_type(str(path))[0],
            'created': pd.Timestamp.fromtimestamp(stat.st_ctime),
            'modified': pd.Timestamp.fromtimestamp(stat.st_mtime),
            'is_data_file': self._is_data_file(path.suffix.lower())
        }
        
        # Additional info for data files
        if info['is_data_file']:
            try:
                data_info = self._get_data_file_info(file_path)
                info.update(data_info)
            except Exception as e:
                info['data_error'] = str(e)
        
        return info
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} PB"
    
    def _is_data_file(self, extension: str) -> bool:
        """Check if file extension indicates a data file"""
        
        data_extensions = {
            '.csv', '.xlsx', '.xls', '.json', '.parquet', 
            '.feather', '.h5', '.hdf5', '.pkl', '.pickle'
        }
        
        return extension in data_extensions
    
    def _get_data_file_info(self, file_path: str) -> Dict[str, Any]:
        """Get information specific to data files"""
        
        path = Path(file_path)
        extension = path.suffix.lower()
        
        info = {}
        
        try:
            if extension == '.csv':
                # Quick CSV analysis
                df_sample = pd.read_csv(file_path, nrows=1000)
                info.update(self._analyze_dataframe(df_sample, is_sample=True))
                
                # Get total row count
                with open(file_path, 'r') as f:
                    total_rows = sum(1 for _ in f) - 1  # Subtract header
                info['total_rows'] = total_rows
                
            elif extension in ['.xlsx', '.xls']:
                df_sample = pd.read_excel(file_path, nrows=1000)
                info.update(self._analyze_dataframe(df_sample, is_sample=True))
                
            elif extension == '.json':
                with open(file_path, 'r') as f:
                    data = json.load(f)
                
                if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
                    # JSON array of objects - can be converted to DataFrame
                    df_sample = pd.DataFrame(data[:1000])
                    info.update(self._analyze_dataframe(df_sample, is_sample=True))
                    info['total_rows'] = len(data)
                else:
                    info['json_type'] = type(data).__name__
                    info['json_keys'] = list(data.keys()) if isinstance(data, dict) else None
                
            elif extension == '.parquet':
                df_sample = pd.read_parquet(file_path)
                info.update(self._analyze_dataframe(df_sample, is_sample=False))
                
        except Exception as e:
            info['analysis_error'] = str(e)
        
        return info
    
    def _analyze_dataframe(self, df: pd.DataFrame, is_sample: bool = False) -> Dict[str, Any]:
        """Analyze a DataFrame and return summary information"""
        
        analysis = {
            'shape': df.shape,
            'columns': list(df.columns),
            'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()},
            'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
            'null_counts': df.isnull().sum().to_dict(),
            'is_sample': is_sample
        }
        
        # Numeric columns
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        if numeric_cols:
            analysis['numeric_columns'] = numeric_cols
            analysis['numeric_summary'] = df[numeric_cols].describe().to_dict()
        
        # Categorical columns
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        if categorical_cols:
            analysis['categorical_columns'] = categorical_cols
            analysis['categorical_summary'] = {}
            
            for col in categorical_cols[:5]:  # Limit to first 5 categorical columns
                analysis['categorical_summary'][col] = {
                    'unique_count': df[col].nunique(),
                    'top_values': df[col].value_counts().head(5).to_dict()
                }
        
        return analysis
    
    def list_uploaded_files(self) -> List[Dict[str, Any]]:
        """List all uploaded files with their information"""
        
        files = []
        
        for file_path in self.upload_dir.glob("*"):
            if file_path.is_file():
                try:
                    file_info = self.get_file_info(str(file_path))
                    file_info['path'] = str(file_path)
                    files.append(file_info)
                except Exception as e:
                    # Skip files that can't be analyzed
                    continue
        
        # Sort by modification time (newest first)
        files.sort(key=lambda x: x['modified'], reverse=True)
        
        return files
    
    def delete_file(self, file_path: str) -> bool:
        """Delete a file"""
        
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                return True
            return False
            
        except Exception as e:
            st.error(f"Error deleting file: {str(e)}")
            return False
    
    def copy_file(self, source: str, destination: str) -> bool:
        """Copy a file to a new location"""
        
        try:
            shutil.copy2(source, destination)
            return True
            
        except Exception as e:
            st.error(f"Error copying file: {str(e)}")
            return False
    
    def move_file(self, source: str, destination: str) -> bool:
        """Move a file to a new location"""
        
        try:
            shutil.move(source, destination)
            return True
            
        except Exception as e:
            st.error(f"Error moving file: {str(e)}")
            return False
    
    def export_data(self, data: Any, filename: str, format: str = 'json') -> str:
        """Export data to a file in the exports directory"""
        
        export_path = self.exports_dir / filename
        
        try:
            if format.lower() == 'json':
                with open(export_path, 'w') as f:
                    json.dump(data, f, indent=2, default=str)
            
            elif format.lower() == 'csv' and isinstance(data, pd.DataFrame):
                data.to_csv(export_path, index=False)
            
            elif format.lower() == 'excel' and isinstance(data, pd.DataFrame):
                data.to_excel(export_path, index=False)
            
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            return str(export_path)
            
        except Exception as e:
            st.error(f"Error exporting data: {str(e)}")
            raise
    
    def cleanup_temp_files(self, max_age_hours: int = 24):
        """Clean up temporary files older than specified hours"""
        
        import time
        
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        for file_path in self.temp_dir.glob("*"):
            if file_path.is_file():
                file_age = current_time - file_path.stat().st_mtime
                
                if file_age > max_age_seconds:
                    try:
                        file_path.unlink()
                    except Exception:
                        # Ignore errors when cleaning up
                        pass
    
    def get_directory_size(self, directory: str) -> Tuple[int, str]:
        """Get total size of a directory"""
        
        total_size = 0
        
        for file_path in Path(directory).rglob("*"):
            if file_path.is_file():
                total_size += file_path.stat().st_size
        
        return total_size, self._format_file_size(total_size)
    
    def validate_file_type(self, file_path: str, allowed_types: List[str]) -> bool:
        """Validate that a file is of an allowed type"""
        
        path = Path(file_path)
        extension = path.suffix.lower()
        
        return extension in [ext.lower() for ext in allowed_types]
