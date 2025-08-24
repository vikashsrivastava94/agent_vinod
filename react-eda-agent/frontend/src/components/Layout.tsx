import React, { useState, useEffect } from 'react';
import { Toaster } from 'react-hot-toast';
import LeftSidebar from './LeftSidebar';
import EnhancedChatInterface from './EnhancedChatInterface';
import RightSidebar from './RightSidebar';
import { ChatSession, ModelConfig, DataConnector, Folder } from '../types';
import { apiService } from '../services/api';

const Layout: React.FC = () => {
  // State management
  const [currentSession, setCurrentSession] = useState<ChatSession | null>(null);
  const [sessions, setSessions] = useState<Array<{ session_id: string; title: string; created_at: string; message_count: number; folder_id?: string }>>([]);
  const [folders, setFolders] = useState<Folder[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [leftSidebarOpen, setLeftSidebarOpen] = useState(true);
  const [rightSidebarOpen, setRightSidebarOpen] = useState(true);
  
  // Configuration states
  const [modelConfig, setModelConfig] = useState<ModelConfig>({
    model_name: 'anthropic.claude-3-5-sonnet-20240620-v1:0',
    temperature: 0.7,
    max_tokens: 4000,
    top_p: 0.9
  });
  
  const [dataConnectors, setDataConnectors] = useState<DataConnector[]>([]);
  const [selectedCluster, setSelectedCluster] = useState<string>('');

  // Load initial data
  useEffect(() => {
    loadSessions();
    loadFolders();
    loadDataConnectors();
  }, []);

  const loadSessions = async () => {
    try {
      const response = await apiService.listSessions();
      setSessions(response.sessions);
    } catch (error) {
      console.error('Failed to load sessions:', error);
    }
  };

  const loadFolders = async () => {
    // Mock folders for now - implement API later
    setFolders([
      { id: '1', name: 'Sales Analysis', created_at: new Date().toISOString(), session_count: 3 },
      { id: '2', name: 'Customer Insights', created_at: new Date().toISOString(), session_count: 2 }
    ]);
  };

  const loadDataConnectors = async () => {
    // Mock data connectors - implement API later
    setDataConnectors([
      { id: '1', name: 'Production S3', type: 's3', config: { bucket: 'prod-data' }, status: 'connected' },
      { id: '2', name: 'Analytics DB', type: 'databricks', config: { workspace: 'analytics' }, status: 'connected' }
    ]);
  };

  const createNewSession = async (folderId?: string) => {
    setIsLoading(true);
    try {
      const response = await apiService.createSession(modelConfig);
      const newSession = { ...response.session, folder_id: folderId };
      setCurrentSession(newSession);
      await loadSessions();
    } catch (error) {
      console.error('Failed to create session:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const selectSession = async (sessionId: string) => {
    try {
      const session = await apiService.getSession(sessionId);
      setCurrentSession(session);
    } catch (error) {
      console.error('Failed to load session:', error);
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

  const updateSession = (updatedSession: ChatSession) => {
    setCurrentSession(updatedSession);
    loadSessions();
  };

  const createFolder = (name: string) => {
    const newFolder: Folder = {
      id: Date.now().toString(),
      name,
      created_at: new Date().toISOString(),
      session_count: 0
    };
    setFolders(prev => [...prev, newFolder]);
  };

  const moveSessionToFolder = (sessionId: string, folderId: string | null) => {
    setSessions(prev => prev.map(session => 
      session.session_id === sessionId 
        ? { ...session, folder_id: folderId || undefined }
        : session
    ));
  };

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      <Toaster position="top-right" />
      
      {/* Left Sidebar - Chat History & Folders */}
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
            onMoveSession={moveSessionToFolder}
            isLoading={isLoading}
          />
        </div>
      </div>

      {/* Main Chat Interface - 60% width */}
      <div className="flex-1 flex flex-col min-w-0" style={{ maxWidth: leftSidebarOpen && rightSidebarOpen ? '60%' : 'auto' }}>
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-6 py-4 flex-shrink-0">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setLeftSidebarOpen(!leftSidebarOpen)}
                className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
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
                Model: {modelConfig.model_name.split('.').pop()?.replace(/-/g, ' ').toUpperCase()}
              </div>
              <button
                onClick={() => setRightSidebarOpen(!rightSidebarOpen)}
                className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
              </button>
            </div>
          </div>
        </header>

        {/* Chat Interface */}
        <div className="flex-1 min-h-0">
          <EnhancedChatInterface
            session={currentSession}
            onUpdateSession={updateSession}
            modelConfig={modelConfig}
            dataConnectors={dataConnectors}
          />
        </div>
      </div>

      {/* Right Sidebar - Settings & Data Connectors */}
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
};

export default Layout;
