import React, { useState, useEffect } from 'react';
import { Toaster } from 'react-hot-toast';
import LeftSidebar from './components/LeftSidebar';
import FixedScrollChatInterface from './components/FixedScrollChatInterface';
import RightSidebar from './components/RightSidebar';

import { ChatSession, ModelConfig, SessionSummary, Folder, DataConnector } from './types';
import { apiService } from './services/api';
import './App.css';

function App() {
  const [currentSession, setCurrentSession] = useState<ChatSession | null>(null);
  const [sessions, setSessions] = useState<Array<SessionSummary & { folder_id?: string }>>([]);
  const [folders, setFolders] = useState<Folder[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [leftSidebarOpen, setLeftSidebarOpen] = useState(true);
  const [rightSidebarOpen, setRightSidebarOpen] = useState(true);
  
  // Model and data configuration
  const [modelConfig, setModelConfig] = useState<ModelConfig>({
    model_name: 'anthropic.claude-3-haiku-20240307-v1:0',
    temperature: 0.7,
    max_tokens: 2000,
    top_p: 1.0
  });
  
  const [dataConnectors, setDataConnectors] = useState<DataConnector[]>([
    {
      id: '1',
      name: 'Default S3 Bucket',
      type: 's3',
      config: { bucket: 'my-data-bucket' },
      status: 'connected'
    }
  ]);
  
  const [selectedCluster, setSelectedCluster] = useState('analytics-cluster-1');

  // Load sessions and folders on mount
  // Test API connectivity on component mount
  useEffect(() => {
    const testAPI = async () => {
      try {
        console.log('Testing API connectivity...');
        const response = await apiService.healthCheck();
        const data = response;
        console.log('API Health Check Success:', data);
      } catch (error) {
        console.error('API Health Check Failed:', error);
      }
    };
    testAPI();
  }, []);

  useEffect(() => {
    loadSessions();
    loadFolders();
  }, []);

  const loadSessions = async () => {
    try {
      console.log('Loading sessions...');
      const response = await apiService.listSessions();
      console.log('Sessions loaded:', response);
      setSessions(response.sessions || []);
    } catch (error) {
      console.error('Failed to load sessions:', error);
      setSessions([]);
    }
  };

  const loadFolders = async () => {
    try {
      // Mock folders for now - replace with API call when backend supports it
      setFolders([
        { id: '1', name: 'Sales Analysis', created_at: new Date().toISOString(), session_count: 3 },
        { id: '2', name: 'Customer Insights', created_at: new Date().toISOString(), session_count: 2 }
      ]);
    } catch (error) {
      console.error('Failed to load folders:', error);
    }
  };

  const createNewSession = async (folderId?: string) => {
    setIsLoading(true);
    try {
      console.log('Creating new session with config:', modelConfig);
      const response = await apiService.createSession(modelConfig);
      console.log('Session created:', response);
      
      // Add folder_id if provided
      const sessionWithFolder = { ...response.session, folder_id: folderId };
      setCurrentSession(sessionWithFolder);
      await loadSessions();
    } catch (error) {
      console.error('Failed to create session:', error);
      alert('Failed to create new session. Please check if the backend is running.');
    } finally {
      setIsLoading(false);
    }
  };

  const selectSession = async (sessionId: string) => {
    setIsLoading(true);
    try {
      const session = await apiService.getSession(sessionId);
      setCurrentSession(session);
    } catch (error) {
      console.error('Failed to load session:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const deleteSession = async (sessionId: string) => {
    try {
      await apiService.deleteSession(sessionId);
      if (currentSession?.session_id === sessionId) {
        setCurrentSession(null);
      }
      await loadSessions();
    } catch (error) {
      console.error('Failed to delete session:', error);
    }
  };

  const createFolder = async (name: string) => {
    try {
      // Mock folder creation - replace with API call when backend supports it
      const newFolder: Folder = {
        id: Date.now().toString(),
        name,
        created_at: new Date().toISOString(),
        session_count: 0
      };
      setFolders([...folders, newFolder]);
    } catch (error) {
      console.error('Failed to create folder:', error);
    }
  };

  const moveSession = async (sessionId: string, folderId: string | null) => {
    try {
      // Mock session move - replace with API call when backend supports it
      setSessions(sessions.map(session => 
        session.session_id === sessionId 
          ? { ...session, folder_id: folderId || undefined }
          : session
      ));
      
      if (currentSession?.session_id === sessionId) {
        setCurrentSession({ ...currentSession, folder_id: folderId || undefined });
      }
    } catch (error) {
      console.error('Failed to move session:', error);
    }
  };

  const updateSession = (updatedSession: ChatSession) => {
    setCurrentSession(updatedSession);
    loadSessions(); // Refresh session list
  };

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      <Toaster position="top-right" />
      

      
      {/* Left Sidebar - Chat History & Folders (20% width) */}
      <div className={`${leftSidebarOpen ? 'w-80' : 'w-0'} transition-all duration-300 flex-shrink-0 border-r border-gray-200 bg-white`}>
        <div className="h-full overflow-hidden">
          <LeftSidebar
            sessions={sessions}
            folders={folders}
            currentSessionId={currentSession?.session_id}
            onCreateSession={createNewSession}
            onSelectSession={selectSession}
            onDeleteSession={deleteSession}
            onCreateFolder={createFolder}
            onMoveSession={moveSession}
            isLoading={isLoading}
          />
        </div>
      </div>

      {/* Main Content Area - Chat Interface (60% width) */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-6 py-4 flex-shrink-0">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setLeftSidebarOpen(!leftSidebarOpen)}
                className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
                title="Toggle chat history"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                </svg>
              </button>
              <h1 className="text-xl font-semibold text-gray-900">
                🔍 EDA Agent Pro
              </h1>
              {currentSession && (
                <span className="text-sm text-gray-500">
                  • {currentSession.title}
                </span>
              )}
            </div>
            
            <div className="flex items-center space-x-2">
              <div className="text-sm text-gray-500">
                Model: {modelConfig.model_name.split('.').pop()?.split('-')[0] || 'Claude'}
              </div>
              <button
                onClick={() => setRightSidebarOpen(!rightSidebarOpen)}
                className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
                title="Toggle settings"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
              </button>
            </div>
          </div>
        </header>

        {/* Chat Interface - Takes remaining space */}
        <div className="flex-1 min-h-0">
          <FixedScrollChatInterface
            session={currentSession}
            onUpdateSession={updateSession}
          />
        </div>
      </div>
      
      {/* Right Sidebar - Settings & Configuration (20% width) */}
      <div className={`${rightSidebarOpen ? 'w-80' : 'w-0'} transition-all duration-300 flex-shrink-0 border-l border-gray-200 bg-white overflow-hidden`}>
        <RightSidebar
          modelConfig={modelConfig}
          onModelConfigChange={setModelConfig}
          dataConnectors={dataConnectors}
          onDataConnectorsChange={setDataConnectors}
          selectedCluster={selectedCluster}
          onClusterChange={setSelectedCluster}
        />
      </div>
    </div>
  );
}

export default App;
