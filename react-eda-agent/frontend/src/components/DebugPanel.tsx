import React, { useState, useEffect } from 'react';
import { apiService } from '../services/api';

const DebugPanel: React.FC = () => {
  const [healthStatus, setHealthStatus] = useState<string>('Testing...');
  const [modelsStatus, setModelsStatus] = useState<string>('Testing...');
  const [sessionsStatus, setSessionsStatus] = useState<string>('Testing...');
  const [apiUrl, setApiUrl] = useState<string>('');

  useEffect(() => {
    setApiUrl(process.env.REACT_APP_API_URL || 'http://localhost:8000');
    testAPIs();
  }, []);

  const testAPIs = async () => {
    // Test health endpoint
    try {
      const health = await apiService.healthCheck();
      setHealthStatus(`✅ OK: ${health.status}`);
    } catch (error) {
      setHealthStatus(`❌ Error: ${error}`);
    }

    // Test models endpoint
    try {
      const models = await apiService.getAvailableModels();
      setModelsStatus(`✅ OK: ${models.models.length} models`);
    } catch (error) {
      setModelsStatus(`❌ Error: ${error}`);
    }

    // Test sessions endpoint
    try {
      const sessions = await apiService.listSessions();
      setSessionsStatus(`✅ OK: ${sessions.sessions.length} sessions`);
    } catch (error) {
      setSessionsStatus(`❌ Error: ${error}`);
    }
  };

  const testCreateSession = async () => {
    try {
      const response = await apiService.createSession({
        model_name: 'anthropic.claude-3-haiku-20240307-v1:0',
        temperature: 0.7,
        max_tokens: 2000,
        top_p: 0.9
      });
      alert(`Session created successfully: ${response.session_id}`);
    } catch (error) {
      alert(`Failed to create session: ${error}`);
    }
  };

  return (
    <div className="fixed top-4 right-4 bg-white border border-gray-300 rounded-lg p-4 shadow-lg z-50 max-w-sm">
      <h3 className="font-bold text-lg mb-2">🔧 Debug Panel</h3>
      <div className="space-y-2 text-sm">
        <div><strong>API URL:</strong> {apiUrl}</div>
        <div><strong>Health:</strong> {healthStatus}</div>
        <div><strong>Models:</strong> {modelsStatus}</div>
        <div><strong>Sessions:</strong> {sessionsStatus}</div>
        <button 
          onClick={testCreateSession}
          className="mt-2 px-3 py-1 bg-blue-500 text-white rounded text-xs hover:bg-blue-600"
        >
          Test Create Session
        </button>
        <button 
          onClick={testAPIs}
          className="mt-2 ml-2 px-3 py-1 bg-green-500 text-white rounded text-xs hover:bg-green-600"
        >
          Refresh Tests
        </button>
      </div>
    </div>
  );
};

export default DebugPanel;
