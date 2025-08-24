import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, X, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';
import toast from 'react-hot-toast';
import apiService from '../services/api';

interface FileUploadInfo {
  filename: string;
  file_path: string;
  size: number;
  uploaded_at: string;
  status: 'uploading' | 'success' | 'error';
  error?: string;
}

interface ImprovedFileUploadProps {
  onFilesUploaded: (filenames: string[]) => void;
  uploadedFiles: string[];
  onRemoveFile: (filename: string) => void;
  maxFiles?: number;
  acceptedFileTypes?: string[];
}

const ImprovedFileUpload: React.FC<ImprovedFileUploadProps> = ({
  onFilesUploaded,
  uploadedFiles,
  onRemoveFile,
  maxFiles = 10,
  acceptedFileTypes = ['.csv', '.xlsx', '.xls', '.json', '.parquet', '.tsv']
}) => {
  const [uploadingFiles, setUploadingFiles] = useState<Map<string, FileUploadInfo>>(new Map());

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const isFileTypeAccepted = (filename: string): boolean => {
    const extension = '.' + filename.split('.').pop()?.toLowerCase();
    return acceptedFileTypes.includes(extension);
  };

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    console.log('Files dropped:', acceptedFiles);

    // Check file limits
    if (uploadedFiles.length + acceptedFiles.length > maxFiles) {
      toast.error(`Maximum ${maxFiles} files allowed`);
      return;
    }

    // Process each file
    for (const file of acceptedFiles) {
      // Check file type
      if (!isFileTypeAccepted(file.name)) {
        toast.error(`File type not supported: ${file.name}`);
        continue;
      }

      // Check if file already uploaded
      if (uploadedFiles.includes(file.name)) {
        toast.error(`File already uploaded: ${file.name}`);
        continue;
      }

      // Add to uploading state
      const uploadInfo: FileUploadInfo = {
        filename: file.name,
        file_path: '',
        size: file.size,
        uploaded_at: new Date().toISOString(),
        status: 'uploading'
      };

      setUploadingFiles(prev => new Map(prev.set(file.name, uploadInfo)));

      try {
        console.log('Uploading file:', file.name);
        const uploadResponse = await apiService.uploadFile(file);
        console.log('Upload successful:', uploadResponse);

        // Update upload state to success
        setUploadingFiles(prev => {
          const newMap = new Map(prev);
          newMap.set(file.name, {
            filename: uploadResponse.filename,
            file_path: uploadResponse.file_path,
            size: uploadResponse.size,
            uploaded_at: uploadResponse.uploaded_at,
            status: 'success'
          });
          return newMap;
        });

        // Notify parent component
        onFilesUploaded([...uploadedFiles, uploadResponse.filename]);
        
        toast.success(`File "${file.name}" uploaded successfully`);

        // Remove from uploading state after a delay
        setTimeout(() => {
          setUploadingFiles(prev => {
            const newMap = new Map(prev);
            newMap.delete(file.name);
            return newMap;
          });
        }, 2000);

      } catch (error: any) {
        console.error('Upload failed:', error);
        
        // Update upload state to error
        setUploadingFiles(prev => {
          const newMap = new Map(prev);
          newMap.set(file.name, {
            ...uploadInfo,
            status: 'error',
            error: error.message || 'Upload failed'
          });
          return newMap;
        });

        toast.error(`Failed to upload "${file.name}": ${error.message || 'Unknown error'}`);

        // Remove from uploading state after a delay
        setTimeout(() => {
          setUploadingFiles(prev => {
            const newMap = new Map(prev);
            newMap.delete(file.name);
            return newMap;
          });
        }, 5000);
      }
    }
  }, [uploadedFiles, onFilesUploaded, maxFiles, acceptedFileTypes]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
      'application/json': ['.json'],
      'application/parquet': ['.parquet'],
      'text/tab-separated-values': ['.tsv']
    },
    maxFiles,
    multiple: true
  });

  const getStatusIcon = (status: 'uploading' | 'success' | 'error') => {
    switch (status) {
      case 'uploading':
        return <Loader2 className="w-4 h-4 text-blue-500 animate-spin" />;
      case 'success':
        return <CheckCircle className="w-4 h-4 text-green-500" />;
      case 'error':
        return <AlertCircle className="w-4 h-4 text-red-500" />;
    }
  };

  return (
    <div className="space-y-4">
      {/* Drop Zone */}
      <div
        {...getRootProps()}
        className={`
          relative border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors
          ${isDragActive 
            ? 'border-blue-400 bg-blue-50' 
            : 'border-gray-300 hover:border-gray-400 hover:bg-gray-50'
          }
        `}
      >
        <input {...getInputProps()} />
        <Upload className="w-8 h-8 text-gray-400 mx-auto mb-2" />
        {isDragActive ? (
          <p className="text-blue-600 font-medium">Drop your files here...</p>
        ) : (
          <div>
            <p className="text-gray-600 font-medium mb-1">
              Drag & drop files here, or click to select
            </p>
            <p className="text-sm text-gray-500">
              Supported: {acceptedFileTypes.join(', ')} (max {maxFiles} files)
            </p>
          </div>
        )}
      </div>

      {/* Uploading Files */}
      {uploadingFiles.size > 0 && (
        <div className="space-y-2">
          <h4 className="text-sm font-medium text-gray-700">Uploading Files:</h4>
          {Array.from(uploadingFiles.values()).map((fileInfo) => (
            <div
              key={fileInfo.filename}
              className={`
                flex items-center justify-between p-3 rounded-lg border
                ${fileInfo.status === 'success' ? 'bg-green-50 border-green-200' :
                  fileInfo.status === 'error' ? 'bg-red-50 border-red-200' :
                  'bg-blue-50 border-blue-200'}
              `}
            >
              <div className="flex items-center space-x-3">
                {getStatusIcon(fileInfo.status)}
                <div>
                  <p className="text-sm font-medium text-gray-900">
                    {fileInfo.filename}
                  </p>
                  <p className="text-xs text-gray-500">
                    {formatFileSize(fileInfo.size)}
                    {fileInfo.status === 'error' && fileInfo.error && (
                      <span className="text-red-500 ml-2">• {fileInfo.error}</span>
                    )}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Uploaded Files */}
      {uploadedFiles.length > 0 && (
        <div className="space-y-2">
          <h4 className="text-sm font-medium text-gray-700">Uploaded Files:</h4>
          {uploadedFiles.map((filename, index) => (
            <div
              key={index}
              className="flex items-center justify-between p-3 bg-green-50 border border-green-200 rounded-lg"
            >
              <div className="flex items-center space-x-3">
                <FileText className="w-4 h-4 text-green-600" />
                <div>
                  <p className="text-sm font-medium text-gray-900">{filename}</p>
                  <p className="text-xs text-green-600">Ready for analysis</p>
                </div>
              </div>
              <button
                onClick={() => onRemoveFile(filename)}
                className="text-gray-400 hover:text-red-500 transition-colors"
                title="Remove file"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      )}

      {/* File Type Info */}
      <div className="text-xs text-gray-500 bg-gray-50 p-3 rounded-lg">
        <p className="font-medium mb-1">Supported file formats:</p>
        <ul className="list-disc list-inside space-y-1">
          <li><strong>CSV</strong> - Comma-separated values</li>
          <li><strong>Excel</strong> - .xlsx, .xls files</li>
          <li><strong>JSON</strong> - JavaScript Object Notation</li>
          <li><strong>Parquet</strong> - Columnar storage format</li>
          <li><strong>TSV</strong> - Tab-separated values</li>
        </ul>
      </div>
    </div>
  );
};

export default ImprovedFileUpload;
