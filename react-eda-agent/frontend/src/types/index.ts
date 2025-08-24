export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
  metadata?: {
    thinking?: string;
    tool_calls?: ToolCall[];
    sub_agent?: string;
    error?: boolean;
    analysis_summary?: string;
    metrics?: Record<string, any>;
    tables?: any[];
    plots?: any[];
  };
}

export interface ToolCall {
  name: string;
  description?: string;
  parameters?: Record<string, any>;
  result?: any;
  status?: 'running' | 'completed' | 'error';
}

export interface ChatSession {
  session_id: string;
  title: string;
  messages: ChatMessage[];
  created_at: string;
  updated_at: string;
  model_config?: ModelConfig;
  folder_id?: string;
}

export interface ModelConfig {
  model_name: string;
  temperature: number;
  max_tokens: number;
  top_p: number;
}

export interface FileUpload {
  filename: string;
  file_path: string;
  size: number;
  uploaded_at: string;
}

export interface SessionSummary {
  session_id: string;
  title: string;
  created_at: string;
  message_count: number;
  folder_id?: string;
}

export interface Folder {
  id: string;
  name: string;
  created_at: string;
  session_count: number;
}

export interface DataConnector {
  id: string;
  name: string;
  type: 's3' | 'databricks' | 'sql';
  config: Record<string, any>;
  status: 'connected' | 'disconnected' | 'connecting';
}

export interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
}

export interface SendMessageRequest {
  session_id: string;
  message: string;
  files?: string[];
  code?: string;
  data_path?: string;
  stream?: boolean;
}

export interface SendMessageResponse {
  message: ChatMessage;
  session_updated: boolean;
  error?: string;
}
