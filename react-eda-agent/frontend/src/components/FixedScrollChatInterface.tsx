import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Send, Code, Database, Loader2, MessageSquare, Plus, Play } from 'lucide-react';
import toast from 'react-hot-toast';
import MessageBubble from './MessageBubble';
import ImprovedFileUpload from './ImprovedFileUpload';
import PortalDropdown from './PortalDropdown';
import apiService from '../services/api';
import { ChatSession, ChatMessage } from '../types';

interface FixedScrollChatInterfaceProps {
  session: ChatSession | null;
  onUpdateSession: (session: ChatSession) => void;
}

const FixedScrollChatInterface: React.FC<FixedScrollChatInterfaceProps> = ({
  session,
  onUpdateSession
}) => {
  const [message, setMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState<string[]>([]);
  const [showAddMenu, setShowAddMenu] = useState(false);
  const [showCodeEditor, setShowCodeEditor] = useState(false);
  const [showDataSelector, setShowDataSelector] = useState(false);
  const [showFileUpload, setShowFileUpload] = useState(false);
  const [customCode, setCustomCode] = useState('');
  const [selectedDataSource, setSelectedDataSource] = useState('');
  const [streamingMessage, setStreamingMessage] = useState<string>('');
  const [isStreaming, setIsStreaming] = useState(false);
  
  const messagesContainerRef = useRef<HTMLDivElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  const addButtonRef = useRef<HTMLButtonElement>(null);

  const scrollToBottom = useCallback(() => {
    if (messagesContainerRef.current) {
      const container = messagesContainerRef.current;
      container.scrollTo({
        top: container.scrollHeight,
        behavior: 'smooth'
      });
    }
  }, []);

  // Only scroll to bottom when messages change, not when session changes
  useEffect(() => {
    if (session?.messages && session.messages.length > 0) {
      // Small delay to ensure DOM is updated
      setTimeout(scrollToBottom, 100);
    }
  }, [session?.messages?.length, streamingMessage, scrollToBottom]);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = textareaRef.current.scrollHeight + 'px';
    }
  }, [message]);

  const simulateStreaming = useCallback((content: string) => {
    setIsStreaming(true);
    setStreamingMessage('');
    
    const words = content.split(' ');
    let currentIndex = 0;
    
    const streamInterval = setInterval(() => {
      if (currentIndex < words.length) {
        setStreamingMessage(prev => {
          const newContent = prev + (prev ? ' ' : '') + words[currentIndex];
          return newContent;
        });
        currentIndex++;
        
        // Scroll to bottom during streaming
        setTimeout(scrollToBottom, 50);
      } else {
        clearInterval(streamInterval);
        setIsStreaming(false);
        setStreamingMessage('');
      }
    }, 50);

    return () => clearInterval(streamInterval);
  }, [scrollToBottom]);

  const handleSendMessage = async () => {
    console.log('DEBUG: handleSendMessage called, uploadedFiles:', uploadedFiles);
    if (!message.trim() || !session || isLoading) {
      console.log('DEBUG: Early return - message:', message.trim(), 'session:', !!session, 'isLoading:', isLoading);
      return;
    }

    // Validate session has required properties
    if (!session.session_id) {
      console.error('DEBUG: Session missing session_id:', session);
      toast.error('Invalid session - please refresh the page');
      return;
    }

    let fullMessage = message.trim();
    
    if (showCodeEditor && customCode.trim()) {
      fullMessage += `\n\n**Custom Code to Execute:**\n\`\`\`python\n${customCode.trim()}\n\`\`\``;
    }
    
    if (showDataSelector && selectedDataSource) {
      fullMessage += `\n\n**Data Source:** ${selectedDataSource}`;
    }

    abortControllerRef.current = new AbortController();

    setIsLoading(true);
    const userMessage = message;
    setMessage('');
    setCustomCode('');
    setSelectedDataSource('');

    const userChatMessage: ChatMessage = {
      role: 'user',
      content: fullMessage,
      timestamp: new Date().toISOString()
    };

    const updatedSessionWithUser: ChatSession = {
      ...session,
      messages: [...session.messages, userChatMessage],
      updated_at: new Date().toISOString()
    };

    onUpdateSession(updatedSessionWithUser);

    try {
      console.log('DEBUG: Sending message with request:', {
        session_id: session.session_id,
        message: fullMessage,
        files: uploadedFiles.length > 0 ? uploadedFiles : undefined,
        stream: false
      });
      
      const response = await apiService.sendMessage({
        session_id: session.session_id,
        message: fullMessage,
        files: uploadedFiles.length > 0 ? uploadedFiles : undefined,
        stream: false
      });

      console.log('DEBUG: Message sent successfully:', response);

      // Validate response structure
      if (!response || !response.message) {
        throw new Error('Invalid response structure: missing message');
      }

      if (!response.message.content) {
        throw new Error('Invalid response structure: missing message content');
      }

      const cleanup = simulateStreaming(response.message.content);

      setTimeout(() => {
        const updatedSessionWithResponse: ChatSession = {
          ...updatedSessionWithUser,
          messages: [...updatedSessionWithUser.messages, response.message],
          updated_at: new Date().toISOString()
        };

        onUpdateSession(updatedSessionWithResponse);
        setShowCodeEditor(false);
        setShowDataSelector(false);
        setShowFileUpload(false);
        
        cleanup();
      }, (response.message.content?.split(' ').length || 10) * 50 + 100);

    } catch (error: any) {
      console.error('Failed to send message:', error);
      
      onUpdateSession(session);
      setMessage(userMessage);
      
      if (error.name !== 'AbortError') {
        toast.error('Failed to send message: ' + (error.message || 'Unknown error'));
      }
    } finally {
      setIsLoading(false);
      abortControllerRef.current = null;
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleFilesUploaded = (filenames: string[]) => {
    console.log('DEBUG: Files uploaded:', filenames);
    setUploadedFiles(filenames);
  };

  const handleRemoveFile = (filename: string) => {
    console.log('DEBUG: Removing file:', filename);
    setUploadedFiles(prev => prev.filter(f => f !== filename));
  };

  const stopStreaming = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    setIsStreaming(false);
    setStreamingMessage('');
    setIsLoading(false);
  };

  if (!session) {
    return (
      <div className="h-full flex items-center justify-center bg-gray-50">
        <div className="text-center max-w-md mx-auto p-8">
          <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center mx-auto mb-6">
            <MessageSquare className="w-8 h-8 text-white" />
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">Start Your Advanced Analysis</h3>
          <p className="text-gray-600 mb-4">
            Upload data, add custom code, or connect to your data sources to begin comprehensive EDA.
          </p>
          <div className="flex flex-wrap justify-center gap-2 text-sm">
            <span className="bg-gray-100 px-3 py-1 rounded-full">📊 Comprehensive EDA</span>
            <span className="bg-gray-100 px-3 py-1 rounded-full">🐍 Python Execution</span>
            <span className="bg-gray-100 px-3 py-1 rounded-full">📈 Real Visualizations</span>
            <span className="bg-gray-100 px-3 py-1 rounded-full">🔍 Deep Insights</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col bg-white relative">
      {/* Messages Area - Fixed height with internal scrolling */}
      <div 
        ref={messagesContainerRef}
        className="flex-1 overflow-y-auto p-4 space-y-4"
        style={{ 
          height: 'calc(100vh - 200px)', // Fixed height to prevent layout issues
          maxHeight: 'calc(100vh - 200px)',
          scrollBehavior: 'smooth'
        }}
      >
        {session.messages.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center max-w-md mx-auto p-8">
              <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center mx-auto mb-6">
                <MessageSquare className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-lg font-medium text-gray-900 mb-2">Ready for Advanced EDA</h3>
              <p className="text-gray-600 mb-6">
                Upload your data files and start asking questions for comprehensive analysis.
              </p>
              
              <div className="max-w-md mx-auto">
                <ImprovedFileUpload
                  onFilesUploaded={handleFilesUploaded}
                  uploadedFiles={uploadedFiles}
                  onRemoveFile={handleRemoveFile}
                  maxFiles={5}
                />
              </div>
            </div>
          </div>
        ) : (
          <>
            {session.messages.map((msg, index) => (
              <MessageBubble key={index} message={msg} />
            ))}
            
            {/* Streaming Message */}
            {isStreaming && streamingMessage && (
              <div className="flex justify-start">
                <div className="max-w-4xl bg-gray-50 rounded-lg p-4 shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></div>
                      <span className="text-sm text-gray-600">Assistant is typing...</span>
                    </div>
                    <button
                      onClick={stopStreaming}
                      className="text-xs text-gray-500 hover:text-red-500 px-2 py-1 rounded"
                    >
                      Stop
                    </button>
                  </div>
                  <div className="prose prose-sm max-w-none">
                    <div dangerouslySetInnerHTML={{ __html: streamingMessage.replace(/\n/g, '<br>') }} />
                    <span className="inline-block w-2 h-4 bg-blue-500 animate-pulse ml-1"></span>
                  </div>
                </div>
              </div>
            )}
            
            {/* Scroll anchor */}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      {/* Input Area - Fixed at bottom with relative positioning for dropdown */}
      <div className="flex-shrink-0 border-t border-gray-200 bg-white relative">
        
        {/* Portal Dropdown */}
        <PortalDropdown
          isOpen={showAddMenu}
          onClose={() => setShowAddMenu(false)}
          triggerRef={addButtonRef}
          onUploadFiles={() => setShowFileUpload(!showFileUpload)}
          onCustomCode={() => setShowCodeEditor(!showCodeEditor)}
          onDataSource={() => setShowDataSelector(!showDataSelector)}
        />
        
        {/* Context Areas */}
        {(uploadedFiles.length > 0 || showCodeEditor || showDataSelector || showFileUpload) && (
          <div className="border-b border-gray-100 p-4 space-y-3 max-h-60 overflow-y-auto">
            
            {/* File Upload Area */}
            {showFileUpload && (
              <div>
                <div className="text-xs font-medium text-gray-500 mb-2">File Upload:</div>
                <ImprovedFileUpload
                  onFilesUploaded={handleFilesUploaded}
                  uploadedFiles={uploadedFiles}
                  onRemoveFile={handleRemoveFile}
                  maxFiles={10}
                />
              </div>
            )}

            {/* Uploaded Files Display */}
            {uploadedFiles.length > 0 && !showFileUpload && (
              <div>
                <div className="text-xs font-medium text-gray-500 mb-2">
                  Files Ready for Analysis ({uploadedFiles.length}):
                </div>
                <div className="flex flex-wrap gap-2">
                  {uploadedFiles.map((filename, index) => (
                    <div key={index} className="flex items-center space-x-2 bg-green-50 px-3 py-1 rounded-full text-sm border border-green-200">
                      <span className="text-green-700">{filename}</span>
                      <button
                        onClick={() => handleRemoveFile(filename)}
                        className="text-green-600 hover:text-red-600 transition-colors"
                      >
                        ×
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}
            
            {/* Custom Code Editor */}
            {showCodeEditor && (
              <div>
                <div className="text-xs font-medium text-gray-500 mb-2">Custom Python Code:</div>
                <textarea
                  value={customCode}
                  onChange={(e) => setCustomCode(e.target.value)}
                  placeholder="Enter Python code to execute..."
                  className="w-full p-3 border border-gray-200 rounded-lg text-sm font-mono resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
                  rows={4}
                />
              </div>
            )}
            
            {/* Data Source Selector */}
            {showDataSelector && (
              <div>
                <div className="text-xs font-medium text-gray-500 mb-2">Data Source:</div>
                <select
                  value={selectedDataSource}
                  onChange={(e) => setSelectedDataSource(e.target.value)}
                  className="w-full p-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">Select a data source...</option>
                  <option value="database">Database Connection</option>
                  <option value="api">API Endpoint</option>
                  <option value="cloud">Cloud Storage</option>
                </select>
              </div>
            )}
          </div>
        )}

        {/* Main Input */}
        <div className="p-4">
          <div className="flex items-end space-x-3">
            {/* Add Button */}
            <button
              ref={addButtonRef}
              onClick={(e) => {
                e.preventDefault();
                e.stopPropagation();
                console.log('Add button clicked, current showAddMenu:', showAddMenu);
                setShowAddMenu(!showAddMenu);
              }}
              disabled={isLoading || isStreaming}
              className="add-button flex-shrink-0 w-10 h-10 bg-gray-100 hover:bg-gray-200 disabled:bg-gray-50 rounded-lg flex items-center justify-center transition-colors relative z-10"
              title="Add files, code, or data sources"
            >
              <Plus className="w-5 h-5 text-gray-600" />
            </button>

            {/* Message Input */}
            <div className="flex-1 relative">
              <textarea
                ref={textareaRef}
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Ask me to analyze your data, create visualizations, or run custom code..."
                className="w-full p-3 pr-12 border border-gray-200 rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 max-h-32"
                rows={1}
                disabled={isLoading || isStreaming}
              />
            </div>

            {/* Send Button */}
            <button
              onClick={handleSendMessage}
              disabled={!message.trim() || isLoading || isStreaming}
              className="flex-shrink-0 w-10 h-10 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 rounded-lg flex items-center justify-center transition-colors"
              title="Send message"
            >
              {isLoading ? (
                <Loader2 className="w-5 h-5 text-white animate-spin" />
              ) : (
                <Send className="w-5 h-5 text-white" />
              )}
            </button>
          </div>

          {/* Quick Actions */}
          {uploadedFiles.length > 0 && !isLoading && !isStreaming && (
            <div className="mt-3 flex flex-wrap gap-2">
              <button
                onClick={() => setMessage("Please provide a comprehensive analysis of the uploaded data including statistics, missing values, and insights.")}
                className="px-3 py-1 bg-blue-50 text-blue-700 text-sm rounded-full hover:bg-blue-100 transition-colors"
              >
                📊 Full Analysis
              </button>
              <button
                onClick={() => setMessage("Create visualizations for the key relationships in this data.")}
                className="px-3 py-1 bg-green-50 text-green-700 text-sm rounded-full hover:bg-green-100 transition-colors"
              >
                📈 Visualizations
              </button>
              <button
                onClick={() => setMessage("Check for missing values, outliers, and data quality issues.")}
                className="px-3 py-1 bg-yellow-50 text-yellow-700 text-sm rounded-full hover:bg-yellow-100 transition-colors"
              >
                🔍 Data Quality
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default FixedScrollChatInterface;
