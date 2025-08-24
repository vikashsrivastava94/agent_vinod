import React, { useState } from 'react';
import { Plus, MessageSquare, Trash2, Calendar, Hash, Folder, FolderPlus, ChevronDown, ChevronRight, MoreHorizontal } from 'lucide-react';
import { SessionSummary, Folder as FolderType } from '../types';

interface LeftSidebarProps {
  sessions: Array<SessionSummary & { folder_id?: string }>;
  folders: FolderType[];
  currentSessionId?: string;
  onCreateSession: (folderId?: string) => void;
  onSelectSession: (sessionId: string) => void;
  onDeleteSession: (sessionId: string) => void;
  onCreateFolder: (name: string) => void;
  onMoveSession: (sessionId: string, folderId: string | null) => void;
  isLoading: boolean;
}

const LeftSidebar: React.FC<LeftSidebarProps> = ({
  sessions,
  folders,
  currentSessionId,
  onCreateSession,
  onSelectSession,
  onDeleteSession,
  onCreateFolder,
  onMoveSession,
  isLoading
}) => {
  const [hoveredSession, setHoveredSession] = useState<string | null>(null);
  const [expandedFolders, setExpandedFolders] = useState<Set<string>>(new Set());
  const [showNewFolderInput, setShowNewFolderInput] = useState(false);
  const [newFolderName, setNewFolderName] = useState('');
  const [draggedSession, setDraggedSession] = useState<string | null>(null);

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

  const truncateTitle = (title: string, maxLength: number = 25) => {
    return title.length > maxLength ? `${title.substring(0, maxLength)}...` : title;
  };

  const toggleFolder = (folderId: string) => {
    const newExpanded = new Set(expandedFolders);
    if (newExpanded.has(folderId)) {
      newExpanded.delete(folderId);
    } else {
      newExpanded.add(folderId);
    }
    setExpandedFolders(newExpanded);
  };

  const handleCreateFolder = () => {
    if (newFolderName.trim()) {
      onCreateFolder(newFolderName.trim());
      setNewFolderName('');
      setShowNewFolderInput(false);
    }
  };

  const handleDragStart = (sessionId: string) => {
    setDraggedSession(sessionId);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  const handleDrop = (e: React.DragEvent, folderId: string | null) => {
    e.preventDefault();
    if (draggedSession) {
      onMoveSession(draggedSession, folderId);
      setDraggedSession(null);
    }
  };

  const getSessionsByFolder = (folderId?: string) => {
    return sessions.filter(session => session.folder_id === folderId);
  };

  const unorganizedSessions = getSessionsByFolder();

  return (
    <div className="h-full flex flex-col bg-white">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 flex-shrink-0">
        <div className="flex space-x-2">
          <button
            onClick={() => onCreateSession()}
            disabled={isLoading}
            className="flex-1 flex items-center justify-center space-x-2 bg-primary-600 hover:bg-primary-700 disabled:bg-primary-400 text-white px-3 py-2 rounded-lg transition-colors font-medium text-sm"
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
          
          <button
            onClick={() => setShowNewFolderInput(true)}
            className="p-2 bg-gray-100 hover:bg-gray-200 text-gray-600 rounded-lg transition-colors"
            title="Create Folder"
          >
            <FolderPlus className="w-4 h-4" />
          </button>
        </div>

        {/* New Folder Input */}
        {showNewFolderInput && (
          <div className="mt-3">
            <input
              type="text"
              value={newFolderName}
              onChange={(e) => setNewFolderName(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleCreateFolder()}
              onBlur={() => setShowNewFolderInput(false)}
              placeholder="Folder name..."
              className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              autoFocus
            />
          </div>
        )}
      </div>

      {/* Sessions List - Scrollable */}
      <div className="flex-1 overflow-y-auto custom-scrollbar">
        <div className="p-2">
          {/* Folders */}
          {folders.map((folder) => (
            <div key={folder.id} className="mb-2">
              {/* Folder Header */}
              <div
                className="flex items-center justify-between p-2 rounded-lg hover:bg-gray-50 cursor-pointer group"
                onClick={() => toggleFolder(folder.id)}
                onDragOver={handleDragOver}
                onDrop={(e) => handleDrop(e, folder.id)}
              >
                <div className="flex items-center space-x-2">
                  {expandedFolders.has(folder.id) ? (
                    <ChevronDown className="w-4 h-4 text-gray-400" />
                  ) : (
                    <ChevronRight className="w-4 h-4 text-gray-400" />
                  )}
                  <Folder className="w-4 h-4 text-blue-500" />
                  <span className="text-sm font-medium text-gray-700">{folder.name}</span>
                  <span className="text-xs text-gray-400">({getSessionsByFolder(folder.id).length})</span>
                </div>
                
                <div className="flex items-center space-x-1">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onCreateSession(folder.id);
                    }}
                    className="opacity-0 group-hover:opacity-100 p-1 hover:bg-gray-200 rounded transition-all"
                    title="New chat in folder"
                  >
                    <Plus className="w-3 h-3 text-gray-500" />
                  </button>
                  <button className="opacity-0 group-hover:opacity-100 p-1 hover:bg-gray-200 rounded transition-all">
                    <MoreHorizontal className="w-3 h-3 text-gray-500" />
                  </button>
                </div>
              </div>

              {/* Folder Sessions */}
              {expandedFolders.has(folder.id) && (
                <div className="ml-6 space-y-1">
                  {getSessionsByFolder(folder.id).map((session) => (
                    <SessionItem
                      key={session.session_id}
                      session={session}
                      isActive={session.session_id === currentSessionId}
                      isHovered={hoveredSession === session.session_id}
                      onSelect={onSelectSession}
                      onDelete={onDeleteSession}
                      onHover={setHoveredSession}
                      onDragStart={handleDragStart}
                      formatDate={formatDate}
                      truncateTitle={truncateTitle}
                    />
                  ))}
                </div>
              )}
            </div>
          ))}

          {/* Unorganized Sessions */}
          {unorganizedSessions.length > 0 && (
            <div>
              <div className="px-2 py-1 text-xs font-medium text-gray-500 uppercase tracking-wide">
                Recent Chats
              </div>
              <div className="space-y-1">
                {unorganizedSessions.map((session) => (
                  <SessionItem
                    key={session.session_id}
                    session={session}
                    isActive={session.session_id === currentSessionId}
                    isHovered={hoveredSession === session.session_id}
                    onSelect={onSelectSession}
                    onDelete={onDeleteSession}
                    onHover={setHoveredSession}
                    onDragStart={handleDragStart}
                    formatDate={formatDate}
                    truncateTitle={truncateTitle}
                  />
                ))}
              </div>
            </div>
          )}

          {/* Empty State */}
          {sessions.length === 0 && (
            <div className="text-center py-8 px-4">
              <MessageSquare className="w-8 h-8 text-gray-400 mx-auto mb-2" />
              <p className="text-sm text-gray-500">No chat sessions yet</p>
              <p className="text-xs text-gray-400 mt-1">Create your first session to get started</p>
            </div>
          )}
        </div>
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-gray-200 flex-shrink-0">
        <div className="text-xs text-gray-500 text-center">
          <p>🔍 EDA Agent Pro</p>
          <p className="mt-1">Intelligent Data Analysis</p>
        </div>
      </div>
    </div>
  );
};

// Session Item Component
interface SessionItemProps {
  session: SessionSummary & { folder_id?: string };
  isActive: boolean;
  isHovered: boolean;
  onSelect: (sessionId: string) => void;
  onDelete: (sessionId: string) => void;
  onHover: (sessionId: string | null) => void;
  onDragStart: (sessionId: string) => void;
  formatDate: (date: string) => string;
  truncateTitle: (title: string, maxLength?: number) => string;
}

const SessionItem: React.FC<SessionItemProps> = ({
  session,
  isActive,
  isHovered,
  onSelect,
  onDelete,
  onHover,
  onDragStart,
  formatDate,
  truncateTitle
}) => {
  return (
    <div
      className={`group relative p-3 rounded-lg cursor-pointer transition-all duration-200 ${
        isActive
          ? 'bg-primary-50 border border-primary-200'
          : 'hover:bg-gray-50 border border-transparent'
      }`}
      onClick={() => onSelect(session.session_id)}
      onMouseEnter={() => onHover(session.session_id)}
      onMouseLeave={() => onHover(null)}
      draggable
      onDragStart={() => onDragStart(session.session_id)}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1 min-w-0">
          <div className="flex items-center space-x-2 mb-1">
            <MessageSquare className={`w-4 h-4 flex-shrink-0 ${
              isActive ? 'text-primary-600' : 'text-gray-400'
            }`} />
            <h3 className={`text-sm font-medium truncate ${
              isActive ? 'text-primary-900' : 'text-gray-900'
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
        {(isHovered || isActive) && (
          <button
            onClick={(e) => {
              e.stopPropagation();
              onDelete(session.session_id);
            }}
            className="ml-2 p-1 text-gray-400 hover:text-red-500 transition-colors"
            title="Delete session"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        )}
      </div>
    </div>
  );
};

export default LeftSidebar;
