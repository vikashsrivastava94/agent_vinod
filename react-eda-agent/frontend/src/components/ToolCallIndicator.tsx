import React from 'react';
import { Loader2, Brain, Database, BarChart3, FileSearch, Lightbulb } from 'lucide-react';

interface ToolCallIndicatorProps {
  toolName: string;
}

const ToolCallIndicator: React.FC<ToolCallIndicatorProps> = ({ toolName }) => {
  const getToolIcon = (tool: string) => {
    const lowerTool = tool.toLowerCase();
    
    if (lowerTool.includes('load') || lowerTool.includes('data')) {
      return <Database className="w-4 h-4 text-blue-500" />;
    }
    if (lowerTool.includes('analyz') || lowerTool.includes('structure')) {
      return <FileSearch className="w-4 h-4 text-green-500" />;
    }
    if (lowerTool.includes('visual') || lowerTool.includes('plot') || lowerTool.includes('chart')) {
      return <BarChart3 className="w-4 h-4 text-purple-500" />;
    }
    if (lowerTool.includes('insight') || lowerTool.includes('generat')) {
      return <Lightbulb className="w-4 h-4 text-yellow-500" />;
    }
    
    return <Brain className="w-4 h-4 text-primary-500" />;
  };

  const getToolColor = (tool: string) => {
    const lowerTool = tool.toLowerCase();
    
    if (lowerTool.includes('load') || lowerTool.includes('data')) {
      return 'border-blue-200 bg-blue-50';
    }
    if (lowerTool.includes('analyz') || lowerTool.includes('structure')) {
      return 'border-green-200 bg-green-50';
    }
    if (lowerTool.includes('visual') || lowerTool.includes('plot') || lowerTool.includes('chart')) {
      return 'border-purple-200 bg-purple-50';
    }
    if (lowerTool.includes('insight') || lowerTool.includes('generat')) {
      return 'border-yellow-200 bg-yellow-50';
    }
    
    return 'border-primary-200 bg-primary-50';
  };

  return (
    <div className={`flex items-center space-x-3 p-4 rounded-lg border ${getToolColor(toolName)} animate-pulse`}>
      <div className="flex items-center space-x-2">
        {getToolIcon(toolName)}
        <Loader2 className="w-4 h-4 animate-spin text-gray-500" />
      </div>
      
      <div className="flex-1">
        <div className="flex items-center space-x-2">
          <span className="text-sm font-medium text-gray-700">
            🤖 Agent is working
          </span>
          <div className="flex space-x-1">
            <div className="w-1 h-1 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
            <div className="w-1 h-1 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
            <div className="w-1 h-1 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
          </div>
        </div>
        <p className="text-xs text-gray-600 mt-1">{toolName}</p>
      </div>
      
      <div className="text-xs text-gray-500">
        <div className="flex items-center space-x-1">
          <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
          <span>Active</span>
        </div>
      </div>
    </div>
  );
};

export default ToolCallIndicator;
