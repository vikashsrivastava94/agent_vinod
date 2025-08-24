import React, { useState } from 'react';
import { apiService } from '../services/api';

const ApiTestComponent: React.FC = () => {
  const [result, setResult] = useState<string>('');
  const [loading, setLoading] = useState(false);

  const testApi = async () => {
    setLoading(true);
    setResult('Testing...');
    
    try {
      // Test 1: Create session
      console.log('Test 1: Creating session...');
      const sessionResponse = await apiService.createSession();
      console.log('Session created:', sessionResponse);
      
      const sessionId = sessionResponse.session_id;
      setResult(prev => prev + `\n✅ Session created: ${sessionId}`);
      
      // Test 2: Send simple message
      console.log('Test 2: Sending message...');
      const messageResponse = await apiService.sendMessage({
        session_id: sessionId,
        message: 'Hello, test message',
        stream: false
      });
      
      console.log('Message response:', messageResponse);
      setResult(prev => prev + `\n✅ Message sent successfully`);
      setResult(prev => prev + `\n📝 Response content: ${messageResponse.message.content.substring(0, 100)}...`);
      
    } catch (error: any) {
      console.error('Test failed:', error);
      setResult(prev => prev + `\n❌ Error: ${error.message}`);
      setResult(prev => prev + `\n🔍 Error details: ${JSON.stringify(error.response?.data || error, null, 2)}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed top-4 left-4 z-50 bg-white p-4 border rounded-lg shadow-lg max-w-md">
      <h4 className="text-sm font-medium mb-2">API Test Component</h4>
      
      <button
        onClick={testApi}
        disabled={loading}
        className="px-3 py-1 bg-blue-500 text-white rounded text-sm disabled:bg-gray-400"
      >
        {loading ? 'Testing...' : 'Test API'}
      </button>
      
      <div className="mt-2 text-xs bg-gray-100 p-2 rounded max-h-40 overflow-y-auto">
        <pre>{result || 'Click "Test API" to run tests'}</pre>
      </div>
    </div>
  );
};

export default ApiTestComponent;
