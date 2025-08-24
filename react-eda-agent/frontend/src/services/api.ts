import axios from 'axios';
import {
  ChatSession,
  ChatMessage,
  ModelConfig,
  FileUpload,
  SessionSummary,
  SendMessageRequest,
  SendMessageResponse,
  ApiResponse
} from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://54.242.142.141:8000';

console.log('API_BASE_URL:', API_BASE_URL);

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.config.method?.toUpperCase()} ${response.config.url} - Status: ${response.status}`);
    return response;
  },
  (error) => {
    console.error('API Error Details:', {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      statusText: error.response?.statusText,
      data: error.response?.data,
      message: error.message
    });
    return Promise.reject(error);
  }
);

export const apiService = {
  // Health check
  async healthCheck(): Promise<{ status: string; timestamp: string }> {
    const response = await api.get('/health');
    return response.data;
  },

  // Models
  async getAvailableModels(): Promise<{ models: string[] }> {
    const response = await api.get('/models');
    return response.data;
  },

  // Sessions
  async createSession(modelConfig?: ModelConfig): Promise<{ session_id: string; session: ChatSession }> {
    console.log('Creating session with config:', modelConfig);
    console.log('API Base URL:', API_BASE_URL);
    try {
      const response = await api.post('/sessions', modelConfig);
      console.log('Session creation successful:', response.data);
      return response.data;
    } catch (error) {
      console.error('Session creation failed:', error);
      throw error;
    }
  },

  async getSession(sessionId: string): Promise<ChatSession> {
    const response = await api.get(`/sessions/${sessionId}`);
    return response.data;
  },

  async listSessions(): Promise<{ sessions: SessionSummary[] }> {
    const response = await api.get('/sessions');
    return response.data;
  },

  async deleteSession(sessionId: string): Promise<{ message: string }> {
    const response = await api.delete(`/sessions/${sessionId}`);
    return response.data;
  },

  // Messages
  async sendMessage(request: SendMessageRequest): Promise<SendMessageResponse> {
    try {
      console.log('API: Sending message request:', request);
      const response = await api.post(`/sessions/${request.session_id}/messages`, request);
      console.log('API: Received response:', response);
      console.log('API: Response data:', response.data);
      
      if (!response.data) {
        throw new Error('No data in response');
      }
      
      if (!response.data.message) {
        throw new Error('No message in response data');
      }
      
      return response.data;
    } catch (error: any) {
      console.error('API: Error in sendMessage:', error);
      console.error('API: Error response:', error.response?.data);
      throw error;
    }
  },

  // Files
  async uploadFile(file: File): Promise<FileUpload> {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  async listFiles(): Promise<{ files: Array<{ filename: string; path: string; size: number; modified: string }> }> {
    const response = await api.get('/files');
    return response.data;
  },
};

export default apiService;
