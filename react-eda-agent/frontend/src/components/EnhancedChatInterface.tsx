import React, { useState, useRef, useEffect } from 'react';
import { Send, Upload, Code, Database, Loader2, MessageSquare, Plus, FileText, Link, Play } from 'lucide-react';
import { useDropzone } from 'react-dropzone';
import toast from 'react-hot-toast';
import MessageBubble from './MessageBubble';
import ToolCallIndicator from './ToolCallIndicator';
import { ChatSession, ChatMessage, ModelConfig, DataConnector } from '../types';
import { apiService } from '../services/api';

interface EnhancedChatInterfaceProps {
  session: ChatSession | null;
  onUpdateSession: (session: ChatSession) => void;
  modelConfig: ModelConfig;
  dataConnectors: DataConnector[];
}

const EnhancedChatInterface: React.FC<EnhancedChatInterfaceProps> = ({
  session,
  onUpdateSession,
  modelConfig,
  dataConnectors
}) => {
  const [message, setMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState<string[]>([]);
  const [showAddMenu, setShowAddMenu] = useState(false);
  const [showCodeEditor, setShowCodeEditor] = useState(false);
  const [showDataSelector, setShowDataSelector] = useState(false);
  const [customCode, setCustomCode] = useState('');
  const [selectedDataPath, setSelectedDataPath] = useState('');
  const [currentToolCall, setCurrentToolCall] = useState<string | null>(null);
  const [streamingMessage, setStreamingMessage] = useState('');
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const addMenuRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [session?.messages, streamingMessage]);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [message]);

  // Close add menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (addMenuRef.current && !addMenuRef.current.contains(event.target as Node)) {
        setShowAddMenu(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSendMessage = async () => {
    console.log('DEBUG: handleSendMessage called, uploadedFiles:', uploadedFiles);
    if (!message.trim() || !session || isLoading) return;

    let fullMessage = message.trim();
    
    // Add context from custom code
    if (customCode.trim()) {
      fullMessage += `\n\n**Custom Code Context:**\n\`\`\`python\n${customCode}\n\`\`\``;
    }
    
    // Add context from selected data
    if (selectedDataPath.trim()) {
      fullMessage += `\n\n**Data Context:** ${selectedDataPath}`;
    }

    setMessage('');
    setCustomCode('');
    setSelectedDataPath('');
    setIsLoading(true);
    setCurrentToolCall('Initializing analysis...');

    try {
      const response = await apiService.sendMessage({
        session_id: session.session_id,
        message: fullMessage,
        files: uploadedFiles.length > 0 ? uploadedFiles : undefined
      });

      // Simulate streaming and tool calls
      setCurrentToolCall('Loading data...');
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      setCurrentToolCall('Analyzing structure...');
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      setCurrentToolCall('Generating insights...');
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      setCurrentToolCall(null);

      // Update session with new messages
      const updatedSession = {
        ...session,
        messages: [...session.messages, 
          {
            role: 'user' as const,
            content: fullMessage,
            timestamp: new Date().toISOString()
          },
          response.message
        ],
        updated_at: new Date().toISOString()
      };

      onUpdateSession(updatedSession);
      setUploadedFiles([]);
      setShowCodeEditor(false);
      setShowDataSelector(false);

      if (response.error) {
        toast.error(`Error: ${response.error}`);
      }
    } catch (error) {
      console.error('Failed to send message:', error);
      toast.error('Failed to send message. Please try again.');
      setCurrentToolCall(null);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const onDrop = async (acceptedFiles: File[]) => {
    console.log('DEBUG: onDrop called with files:', acceptedFiles);
    for (const file of acceptedFiles) {
      try {
        console.log('DEBUG: Uploading file:', file.name);
        const uploadResponse = await apiService.uploadFile(file);
        console.log('DEBUG: Upload response:', uploadResponse);
        setUploadedFiles(prev => {
          const newFiles = [...prev, uploadResponse.filename];
          console.log('DEBUG: Updated uploadedFiles:', newFiles);
          return newFiles;
        });
        toast.success(`File "${file.name}" uploaded successfully`);
      } catch (error) {
        console.error('File upload failed:', error);
        toast.error(`Failed to upload "${file.name}"`);
      }
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/json': ['.json'],
      'application/octet-stream': ['.parquet'],
      'text/plain': ['.txt'],
      'application/vnd.ms-excel': ['.xls']
    },
    multiple: true,
    noClick: true
  });

  const removeUploadedFile = (filePath: string) => {
    setUploadedFiles(prev => prev.filter(f => f !== filePath));
  };

  if (!session) {
    return (
      <div className="h-full flex items-center justify-center bg-gray-50">
        <div className="text-center max-w-md">
          <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <Database className="w-8 h-8 text-primary-600" />
          </div>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Welcome to EDA Agent Pro</h2>
          <p className="text-gray-600 mb-6">
            Your intelligent data analysis companion with advanced features for comprehensive EDA.
          </p>
          <div className="grid grid-cols-2 gap-4 text-sm text-gray-500">
            <div className="flex items-center space-x-2">
              <Code className="w-4 h-4 text-primary-500" />
              <span>Custom Code</span>
            </div>
            <div className="flex items-center space-x-2">
              <Database className="w-4 h-4 text-primary-500" />
              <span>Data Connectors</span>
            </div>
            <div className="flex items-center space-x-2">
              <Upload className="w-4 h-4 text-primary-500" />
              <span>File Upload</span>
            </div>
            <div className="flex items-center space-x-2">
              <MessageSquare className="w-4 h-4 text-primary-500" />
              <span>Smart Analysis</span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col bg-white relative" {...getRootProps()}>
      <input {...getInputProps()} />
      
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto custom-scrollbar p-4 space-y-4 pb-40">
        {session.messages.length === 0 ? (
          <div className="text-center py-12">
            <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <MessageSquare className="w-6 h-6 text-primary-600" />
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Start Your Advanced Analysis</h3>
            <p className="text-gray-600 mb-4">
              Upload data, add custom code, or connect to your data sources to begin comprehensive EDA.
            </p>
            <div className="flex flex-wrap justify-center gap-2 text-sm">
              <span className="bg-gray-100 px-3 py-1 rounded-full">📊 Comprehensive EDA</span>
              <span className="bg-gray-100 px-3 py-1 rounded-full">📈 Advanced Visualizations</span>
              <span className="bg-gray-100 px-3 py-1 rounded-full">🧹 Data Quality Assessment</span>
              <span className="bg-gray-100 px-3 py-1 rounded-full">🤖 ML-Ready Insights</span>
            </div>
          </div>
        ) : (
          session.messages.map((msg, index) => (
            <MessageBubble key={index} message={msg} />
          ))
        )}
        
        {/* Tool Call Indicator */}
        {currentToolCall && (
          <ToolCallIndicator toolName={currentToolCall} />
        )}
        
        {/* Loading Indicator */}
        {isLoading && !currentToolCall && (
          <div className="flex items-center space-x-2 text-gray-500">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span className="text-sm">EDA Agent is processing...</span>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Fixed Input Area at Bottom */}
      <div className="absolute bottom-0 left-0 right-0 bg-white border-t border-gray-200 chat-input-shadow">
        
        {/* Context Areas */}
        {(uploadedFiles.length > 0 || showCodeEditor || showDataSelector) && (
          <div className="border-b border-gray-100 p-4 space-y-3">
            
            {/* Uploaded Files */}
            {uploadedFiles.length > 0 && (
              <div>
                <div className="text-xs font-medium text-gray-500 mb-2">Uploaded Files:</div>
                <div className="flex flex-wrap gap-2">
                  {uploadedFiles.map((filePath, index) => (
                    <div key={index} className="flex items-center space-x-2 bg-blue-50 px-3 py-1 rounded-full text-sm">
                      <FileText className="w-3 h-3 text-blue-600" />
                      <span className="text-blue-700">{filePath.split('/').pop()}</span>
                      <button
                        onClick={() => removeUploadedFile(filePath)}
                        className="text-blue-600 hover:text-blue-800"
                      >
                        ×
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Code Editor */}
            {showCodeEditor && (
              <div>
                <div className="text-xs font-medium text-gray-500 mb-2">Custom Code Context:</div>
                <textarea
                  value={customCode}
                  onChange={(e) => setCustomCode(e.target.value)}
                  placeholder="Add your Python code here for context..."
                  className="w-full h-24 px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent font-mono"
                />
              </div>
            )}

            {/* Data Selector */}
            {showDataSelector && (
              <div>
                <div className="text-xs font-medium text-gray-500 mb-2">Data Source:</div>
                <div className="flex space-x-2">
                  <input
                    type="text"
                    value={selectedDataPath}
                    onChange={(e) => setSelectedDataPath(e.target.value)}
                    placeholder="Enter data path or select from connectors..."
                    className="flex-1 px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  />
                  <select className="px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent">
                    <option value="">Select Connector</option>
                    {dataConnectors.map(connector => (
                      <option key={connector.id} value={connector.name}>
                        {connector.name} ({connector.type})
                      </option>
                    ))}
                  </select>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Input Controls */}
        <div className="p-4">
          <div className="max-w-4xl mx-auto">
            <div className="flex items-end space-x-3">
              
              {/* Add Menu */}
              <div className="relative" ref={addMenuRef}>
                <button
                  onClick={() => setShowAddMenu(!showAddMenu)}
                  className="p-3 bg-gray-100 hover:bg-gray-200 text-gray-600 rounded-lg transition-colors"
                >
                  <Plus className="w-5 h-5" />
                </button>

                {/* Add Menu Dropdown */}
                {showAddMenu && (
                  <div className="absolute bottom-full left-0 mb-2 w-48 bg-white border border-gray-200 rounded-lg shadow-lg py-2">
                    <button
                      onClick={() => {
                        setShowCodeEditor(!showCodeEditor);
                        setShowAddMenu(false);
                      }}
                      className="w-full flex items-center space-x-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                    >
                      <Code className="w-4 h-4" />
                      <span>Add Code</span>
                    </button>
                    <button
                      onClick={() => {
                        setShowDataSelector(!showDataSelector);
                        setShowAddMenu(false);
                      }}
                      className="w-full flex items-center space-x-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                    >
                      <Database className="w-4 h-4" />
                      <span>Add Data</span>
                    </button>
                    <div {...getRootProps({ onClick: (e) => e.stopPropagation() })}>
                      <input {...getInputProps()} />
                      <button
                        className="w-full flex items-center space-x-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                        onClick={(e) => {
                          e.stopPropagation();
                          const input = e.currentTarget.parentElement?.querySelector('input[type="file"]') as HTMLInputElement;
                          if (input) {
                            input.click();
                          }
                          setShowAddMenu(false);
                        }}
                      >
                        <Upload className="w-4 h-4" />
                        <span>Upload Files</span>
                      </button>
                    </div>
                  </div>
                )}
              </div>

              {/* Message Input */}
              <div className="flex-1">
                <textarea
                  ref={textareaRef}
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Ask me anything about your data..."
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none max-h-32 shadow-sm"
                  rows={1}
                  disabled={isLoading}
                />
              </div>

              {/* Upload Button */}
              <div {...getRootProps({ onClick: (e) => e.stopPropagation() })}>
                <input {...getInputProps()} />
                <button
                  className="flex-shrink-0 p-3 bg-gray-100 hover:bg-gray-200 text-gray-600 rounded-lg transition-colors"
                  onClick={(e) => {
                    e.stopPropagation();
                    const input = e.currentTarget.parentElement?.querySelector('input[type="file"]') as HTMLInputElement;
                    if (input) {
                      input.click();
                    }
                  }}
                  title="Upload files"
                >
                  <Upload className="w-5 h-5" />
                </button>
              </div>

              {/* Send Button */}
              <button
                onClick={handleSendMessage}
                disabled={!message.trim() || isLoading}
                className="flex-shrink-0 p-3 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-300 text-white rounded-lg transition-colors shadow-sm"
              >
                {isLoading ? (
                  <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                  <Send className="w-5 h-5" />
                )}
              </button>
            </div>
          </div>
        </div>

        {/* Drag and Drop Overlay */}
        {isDragActive && (
          <div className="absolute inset-0 bg-primary-50 bg-opacity-90 flex items-center justify-center border-2 border-dashed border-primary-300 rounded-lg">
            <div className="text-center">
              <Upload className="w-12 h-12 text-primary-600 mx-auto mb-2" />
              <p className="text-primary-700 font-medium">Drop your files here</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default EnhancedChatInterface;
