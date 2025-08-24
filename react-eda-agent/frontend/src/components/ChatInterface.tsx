import React, { useState, useRef, useEffect } from 'react';
import { Send, Upload, Code, Database, Loader2, MessageSquare } from 'lucide-react';
import { useDropzone } from 'react-dropzone';
import toast from 'react-hot-toast';
import MessageBubble from './MessageBubble';
import { ChatSession, ChatMessage, ModelConfig } from '../types';
import { apiService } from '../services/api';

interface ChatInterfaceProps {
  session: ChatSession | null;
  onUpdateSession: (session: ChatSession) => void;
  modelConfig: ModelConfig;
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({
  session,
  onUpdateSession,
  modelConfig
}) => {
  const [message, setMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState<string[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [session?.messages]);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [message]);

  const handleSendMessage = async () => {
    if (!message.trim() || !session || isLoading) return;

    const userMessage = message.trim();
    setMessage('');
    setIsLoading(true);

    try {
      const response = await apiService.sendMessage({
        session_id: session.session_id,
        message: userMessage,
        files: uploadedFiles.length > 0 ? uploadedFiles : undefined
      });

      // Update session with new messages
      const updatedSession = {
        ...session,
        messages: [...session.messages, 
          {
            role: 'user' as const,
            content: userMessage,
            timestamp: new Date().toISOString()
          },
          response.message
        ],
        updated_at: new Date().toISOString()
      };

      onUpdateSession(updatedSession);
      setUploadedFiles([]); // Clear uploaded files after sending

      if (response.error) {
        toast.error(`Error: ${response.error}`);
      }
    } catch (error) {
      console.error('Failed to send message:', error);
      toast.error('Failed to send message. Please try again.');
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
    for (const file of acceptedFiles) {
      try {
        const uploadResponse = await apiService.uploadFile(file);
        // Store the filename, not the file_path, so backend can find it in uploaded_files dict
        setUploadedFiles(prev => [...prev, uploadResponse.filename]);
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
    multiple: true
  });

  const removeUploadedFile = (filePath: string) => {
    setUploadedFiles(prev => prev.filter(f => f !== filePath));
  };

  if (!session) {
    return (
      <div className="h-full flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <Database className="w-8 h-8 text-primary-600" />
          </div>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Welcome to EDA Agent</h2>
          <p className="text-gray-600 mb-6 max-w-md">
            Your intelligent data analysis companion. Create a new chat session to start exploring your data.
          </p>
          <div className="grid grid-cols-2 gap-4 max-w-md mx-auto text-sm text-gray-500">
            <div className="flex items-center space-x-2">
              <Code className="w-4 h-4 text-primary-500" />
              <span>Code Generation</span>
            </div>
            <div className="flex items-center space-x-2">
              <Database className="w-4 h-4 text-primary-500" />
              <span>Data Analysis</span>
            </div>
            <div className="flex items-center space-x-2">
              <Upload className="w-4 h-4 text-primary-500" />
              <span>File Processing</span>
            </div>
            <div className="flex items-center space-x-2">
              <Send className="w-4 h-4 text-primary-500" />
              <span>Interactive Chat</span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col bg-white relative">
      {/* Messages Area - Scrollable with proper padding for input */}
      <div className="flex-1 overflow-y-auto custom-scrollbar p-4 space-y-4 pb-32">
        {session.messages.length === 0 ? (
          <div className="text-center py-12">
            <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <MessageSquare className="w-6 h-6 text-primary-600" />
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Start Your Analysis</h3>
            <p className="text-gray-600 mb-4">
              Ask me anything about your data or upload files to get started.
            </p>
            <div className="flex flex-wrap justify-center gap-2 text-sm">
              <span className="bg-gray-100 px-3 py-1 rounded-full">📊 Analyze my data</span>
              <span className="bg-gray-100 px-3 py-1 rounded-full">📈 Create visualizations</span>
              <span className="bg-gray-100 px-3 py-1 rounded-full">🧹 Clean my dataset</span>
              <span className="bg-gray-100 px-3 py-1 rounded-full">🤖 Build ML models</span>
            </div>
          </div>
        ) : (
          session.messages.map((msg, index) => (
            <MessageBubble key={index} message={msg} />
          ))
        )}
        
        {isLoading && (
          <div className="flex items-center space-x-2 text-gray-500">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span className="text-sm">EDA Agent is thinking...</span>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Fixed Input Area at Bottom */}
      <div className="absolute bottom-0 left-0 right-0 bg-white border-t border-gray-200 chat-input-shadow">
        {/* File Upload Area */}
        {uploadedFiles.length > 0 && (
          <div className="p-4 border-b border-gray-100">
            <div className="flex flex-wrap gap-2">
              {uploadedFiles.map((filePath, index) => (
                <div key={index} className="flex items-center space-x-2 bg-primary-50 px-3 py-1 rounded-full text-sm">
                  <Upload className="w-3 h-3 text-primary-600" />
                  <span className="text-primary-700">{filePath.split('/').pop()}</span>
                  <button
                    onClick={() => removeUploadedFile(filePath)}
                    className="text-primary-600 hover:text-primary-800"
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Input Controls */}
        <div className="p-4">
          <div className="max-w-4xl mx-auto">
            <div className="flex items-end space-x-3">
              {/* File Upload Button */}
              <div {...getRootProps()} className="flex-shrink-0">
                <input {...getInputProps()} />
                <button
                  className={`p-3 rounded-lg transition-colors ${
                    isDragActive
                      ? 'bg-primary-100 text-primary-600'
                      : 'bg-gray-100 hover:bg-gray-200 text-gray-600'
                  }`}
                >
                  <Upload className="w-5 h-5" />
                </button>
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

export default ChatInterface;
