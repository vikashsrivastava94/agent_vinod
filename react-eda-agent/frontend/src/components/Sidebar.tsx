import React, { useState } from 'react';
import { Plus, MessageSquare, Trash2, Calendar, Hash } from 'lucide-react';
import { SessionSummary } from '../types';

interface SidebarProps {
  sessions: SessionSummary[];
  currentSessionId?: string;
  onCreateSession: () => void;
  onSelectSession: (sessionId: string) => void;
  onDeleteSession: (sessionId: string) => void;
  isLoading: boolean;
}

const Sidebar: React.FC<SidebarProps> = ({
  sessions,
  currentSessionId,
  onCreateSession,
  onSelectSession,
  onDeleteSession,
  isLoading
}) => {
  const [hoveredSession, setHoveredSession] = useState<string | null>(null);

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now.getTime() - date.getTime());
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 1) return 'Today';
    if (diffDays === 2) return 'Yesterday';
    if (diffDays <= 7) return `${diffDays} days ago`;
    return date.toLocaleDateString();
  };

  const truncateTitle = (title: string, maxLength: number = 30) => {
    return title.length > maxLength ? `${title.substring(0, maxLength)}...` : title;
  };

  return (
    <div className="h-full flex flex-col bg-white">
      {/* Header - Fixed at top */}
      <div className="p-4 border-b border-gray-200 flex-shrink-0">
        <button
          onClick={onCreateSession}
          disabled={isLoading}
          className="w-full flex items-center justify-center space-x-2 bg-primary-600 hover:bg-primary-700 disabled:bg-primary-400 text-white px-4 py-3 rounded-lg transition-colors font-medium"
        >
          {isLoading ? (
            <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
          ) : (
            <>
              <Plus className="w-4 h-4" />
              <span>New Chat</span>
            </>
          )}
        </button>
      </div>

      {/* Sessions List - Scrollable */}
      <div className="flex-1 overflow-y-auto custom-scrollbar">
        <div className="p-2">
          {sessions.length === 0 ? (
            <div className="text-center py-8 px-4">
              <MessageSquare className="w-8 h-8 text-gray-400 mx-auto mb-2" />
              <p className="text-sm text-gray-500">No chat sessions yet</p>
              <p className="text-xs text-gray-400 mt-1">Create your first session to get started</p>
            </div>
          ) : (
            <div className="space-y-1">
              {sessions.map((session) => (
                <div
                  key={session.session_id}
                  className={`group relative p-3 rounded-lg cursor-pointer transition-all duration-200 ${
                    session.session_id === currentSessionId
                      ? 'bg-primary-50 border border-primary-200'
                      : 'hover:bg-gray-50 border border-transparent'
                  }`}
                  onClick={() => onSelectSession(session.session_id)}
                  onMouseEnter={() => setHoveredSession(session.session_id)}
                  onMouseLeave={() => setHoveredSession(null)}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center space-x-2 mb-1">
                        <MessageSquare className={`w-4 h-4 flex-shrink-0 ${
                          session.session_id === currentSessionId ? 'text-primary-600' : 'text-gray-400'
                        }`} />
                        <h3 className={`text-sm font-medium truncate ${
                          session.session_id === currentSessionId ? 'text-primary-900' : 'text-gray-900'
                        }`}>
                          {truncateTitle(session.title)}
                        </h3>
                      </div>
                      
                      <div className="flex items-center space-x-3 text-xs text-gray-500">
                        <div className="flex items-center space-x-1">
                          <Calendar className="w-3 h-3" />
                          <span>{formatDate(session.created_at)}</span>
                        </div>
                        <div className="flex items-center space-x-1">
                          <Hash className="w-3 h-3" />
                          <span>{session.message_count} messages</span>
                        </div>
                      </div>
                    </div>

                    {/* Delete Button */}
                    {(hoveredSession === session.session_id || session.session_id === currentSessionId) && (
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onDeleteSession(session.session_id);
                        }}
                        className="ml-2 p-1 text-gray-400 hover:text-red-500 transition-colors"
                        title="Delete session"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Footer - Fixed at bottom */}
      <div className="p-4 border-t border-gray-200 flex-shrink-0">
        <div className="text-xs text-gray-500 text-center">
          <p>🔍 EDA Agent</p>
          <p className="mt-1">Intelligent Data Analysis</p>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;
