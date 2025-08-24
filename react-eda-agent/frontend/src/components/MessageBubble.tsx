import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { User, Bot, Copy, Check, BarChart3, Table, TrendingUp, AlertCircle, Play, Download } from 'lucide-react';
import Plot from 'react-plotly.js';
import { ChatMessage } from '../types';

interface MessageBubbleProps {
  message: ChatMessage;
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  const [copiedCode, setCopiedCode] = useState<string | null>(null);
  const [expandedTables, setExpandedTables] = useState<Set<number>>(new Set());

  const copyToClipboard = async (text: string, id: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedCode(id);
      setTimeout(() => setCopiedCode(null), 2000);
    } catch (err) {
      console.error('Failed to copy text: ', err);
    }
  };

  const toggleTable = (index: number) => {
    const newExpanded = new Set(expandedTables);
    if (newExpanded.has(index)) {
      newExpanded.delete(index);
    } else {
      newExpanded.add(index);
    }
    setExpandedTables(newExpanded);
  };

  const renderAnalysisSummary = (summary: string) => (
    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
      <div className="flex items-start space-x-2">
        <TrendingUp className="w-5 h-5 text-blue-600 mt-0.5 flex-shrink-0" />
        <div>
          <h4 className="font-semibold text-blue-900 mb-2">Analysis Summary</h4>
          <ReactMarkdown className="text-blue-800 text-sm prose prose-sm max-w-none">
            {summary}
          </ReactMarkdown>
        </div>
      </div>
    </div>
  );

  const renderMetrics = (metrics: Record<string, any>) => (
    <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mb-4">
      {Object.entries(metrics).map(([key, value]) => (
        <div key={key} className="bg-gray-50 rounded-lg p-3 border">
          <div className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-1">
            {key.replace(/_/g, ' ')}
          </div>
          <div className="text-lg font-bold text-gray-900">
            {typeof value === 'number' ? 
              (value % 1 === 0 ? value.toLocaleString() : value.toFixed(2)) : 
              String(value)
            }
          </div>
        </div>
      ))}
    </div>
  );

  const renderTable = (table: any, index: number) => {
    const isExpanded = expandedTables.has(index);
    const maxRows = 5;
    const displayData = isExpanded ? table.data : table.data?.slice(0, maxRows);
    
    return (
      <div key={index} className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
        <div className="bg-gray-50 px-4 py-3 border-b border-gray-200 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Table className="w-4 h-4 text-gray-600" />
            <h4 className="font-medium text-gray-900">
              {table.title || `Data Table ${index + 1}`}
            </h4>
            {table.data && (
              <span className="text-sm text-gray-500">
                ({table.data.length} rows × {table.columns?.length || 0} columns)
              </span>
            )}
          </div>
          <div className="flex items-center space-x-2">
            {table.data && table.data.length > maxRows && (
              <button
                onClick={() => toggleTable(index)}
                className="text-sm text-blue-600 hover:text-blue-800 font-medium"
              >
                {isExpanded ? 'Show Less' : 'Show All'}
              </button>
            )}
            <button
              onClick={() => {/* TODO: Implement download */}}
              className="p-1 text-gray-400 hover:text-gray-600 transition-colors"
              title="Download CSV"
            >
              <Download className="w-4 h-4" />
            </button>
          </div>
        </div>
        
        {table.description && (
          <div className="px-4 py-2 bg-blue-50 text-sm text-blue-800">
            {table.description}
          </div>
        )}
        
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-100">
              <tr>
                {table.columns?.map((col: string, colIndex: number) => (
                  <th key={colIndex} className="px-4 py-2 text-left font-medium text-gray-900 border-b">
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {displayData?.map((row: any[], rowIndex: number) => (
                <tr key={rowIndex} className={rowIndex % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                  {row.map((cell: any, cellIndex: number) => (
                    <td key={cellIndex} className="px-4 py-2 border-b border-gray-200">
                      {typeof cell === 'number' ? 
                        (cell % 1 === 0 ? cell.toLocaleString() : cell.toFixed(3)) : 
                        String(cell)
                      }
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        
        {!isExpanded && table.data && table.data.length > maxRows && (
          <div className="px-4 py-2 bg-gray-50 text-center text-sm text-gray-600">
            ... and {table.data.length - maxRows} more rows
          </div>
        )}
      </div>
    );
  };

  const renderPlot = (plot: any, index: number) => (
    <div key={index} className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
      <div className="bg-gray-50 px-4 py-3 border-b border-gray-200 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <BarChart3 className="w-4 h-4 text-gray-600" />
          <h4 className="font-medium text-gray-900">
            {plot.title || `Visualization ${index + 1}`}
          </h4>
        </div>
        <button
          onClick={() => {/* TODO: Implement download */}}
          className="p-1 text-gray-400 hover:text-gray-600 transition-colors"
          title="Download Plot"
        >
          <Download className="w-4 h-4" />
        </button>
      </div>
      
      {plot.description && (
        <div className="px-4 py-2 bg-blue-50 text-sm text-blue-800">
          {plot.description}
        </div>
      )}
      
      <div className="p-4 bg-white">
        {plot.plotly_json ? (
          <Plot
            data={plot.plotly_json.data}
            layout={{
              ...plot.plotly_json.layout,
              autosize: true,
              margin: { l: 50, r: 50, t: 50, b: 50 }
            }}
            config={{ responsive: true, displayModeBar: true }}
            style={{ width: '100%', height: '400px' }}
          />
        ) : plot.image_url ? (
          <img 
            src={plot.image_url} 
            alt={plot.title || 'Plot'} 
            className="max-w-full h-auto rounded"
          />
        ) : (
          <div className="flex items-center justify-center h-40 bg-gray-100 rounded">
            <div className="text-center text-gray-500">
              <BarChart3 className="w-8 h-8 mx-auto mb-2" />
              <p>Plot data not available</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );

  const renderToolCalls = (toolCalls: any[]) => (
    <div className="mb-4 space-y-2">
      {toolCalls.map((tool, index) => (
        <div key={index} className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
          <div className="flex items-center space-x-2 mb-2">
            <Play className="w-4 h-4 text-yellow-600" />
            <span className="font-medium text-yellow-900">{tool.name}</span>
            {tool.status && (
              <span className={`text-xs px-2 py-1 rounded-full ${
                tool.status === 'completed' ? 'bg-green-100 text-green-800' :
                tool.status === 'running' ? 'bg-blue-100 text-blue-800' :
                'bg-red-100 text-red-800'
              }`}>
                {tool.status}
              </span>
            )}
          </div>
          {tool.description && (
            <p className="text-sm text-yellow-800 mb-2">{tool.description}</p>
          )}
          {tool.parameters && (
            <details className="text-xs">
              <summary className="cursor-pointer text-yellow-700 hover:text-yellow-900">
                Parameters
              </summary>
              <pre className="mt-1 p-2 bg-yellow-100 rounded text-yellow-800 overflow-x-auto">
                {JSON.stringify(tool.parameters, null, 2)}
              </pre>
            </details>
          )}
        </div>
      ))}
    </div>
  );

  const renderThinking = (thinking: string) => (
    <details className="mb-4 bg-purple-50 border border-purple-200 rounded-lg">
      <summary className="cursor-pointer p-3 font-medium text-purple-900 hover:bg-purple-100">
        🤔 Agent Thinking Process
      </summary>
      <div className="px-3 pb-3">
        <ReactMarkdown className="text-purple-800 text-sm prose prose-sm max-w-none">
          {thinking}
        </ReactMarkdown>
      </div>
    </details>
  );

  return (
    <div className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} mb-4`}>
      <div className={`flex space-x-3 max-w-4xl ${message.role === 'user' ? 'flex-row-reverse space-x-reverse' : ''}`}>
        
        {/* Avatar */}
        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          message.role === 'user' 
            ? 'bg-primary-600 text-white' 
            : 'bg-gray-200 text-gray-600'
        }`}>
          {message.role === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
        </div>

        {/* Message Content */}
        <div className={`flex-1 ${message.role === 'user' ? 'text-right' : ''}`}>
          <div className={`inline-block max-w-full rounded-lg px-4 py-3 ${
            message.role === 'user'
              ? 'bg-primary-600 text-white'
              : 'bg-white border border-gray-200 text-gray-900'
          }`}>
            
            {/* Error indicator */}
            {message.metadata?.error && (
              <div className="flex items-center space-x-2 mb-2 text-red-600">
                <AlertCircle className="w-4 h-4" />
                <span className="text-sm font-medium">Error in response</span>
              </div>
            )}

            {/* Sub-agent indicator */}
            {message.metadata?.sub_agent && (
              <div className="text-xs opacity-75 mb-2">
                🤖 {message.metadata.sub_agent}
              </div>
            )}

            {/* Thinking process */}
            {message.metadata?.thinking && message.role === 'assistant' && (
              <div className="mb-3">
                {renderThinking(message.metadata.thinking)}
              </div>
            )}

            {/* Tool calls */}
            {message.metadata?.tool_calls && message.role === 'assistant' && (
              <div className="mb-3">
                {renderToolCalls(message.metadata.tool_calls)}
              </div>
            )}

            {/* Analysis summary */}
            {message.metadata?.analysis_summary && message.role === 'assistant' && (
              <div className="mb-3">
                {renderAnalysisSummary(message.metadata.analysis_summary)}
              </div>
            )}

            {/* Key metrics */}
            {message.metadata?.metrics && message.role === 'assistant' && (
              <div className="mb-3">
                {renderMetrics(message.metadata.metrics)}
              </div>
            )}

            {/* Tables */}
            {message.metadata?.tables && message.role === 'assistant' && (
              <div className="mb-3">
                {message.metadata.tables.map((table, index) => renderTable(table, index))}
              </div>
            )}

            {/* Plots */}
            {message.metadata?.plots && message.role === 'assistant' && (
              <div className="mb-3">
                {message.metadata.plots.map((plot, index) => renderPlot(plot, index))}
              </div>
            )}

            {/* Main message content */}
            <div className={message.role === 'user' ? 'text-white' : 'text-gray-900'}>
              <ReactMarkdown
                className={`prose max-w-none ${
                  message.role === 'user' 
                    ? 'prose-invert prose-sm' 
                    : 'prose-gray prose-sm'
                }`}
                components={{
                  code({ node, inline, className, children, ...props }) {
                    const match = /language-(\w+)/.exec(className || '');
                    const codeId = `code-${Math.random().toString(36).substr(2, 9)}`;
                    
                    return !inline && match ? (
                      <div className="relative group">
                        <button
                          onClick={() => copyToClipboard(String(children).replace(/\n$/, ''), codeId)}
                          className="absolute top-2 right-2 p-1 bg-gray-700 hover:bg-gray-600 text-white rounded opacity-0 group-hover:opacity-100 transition-opacity z-10"
                          title="Copy code"
                        >
                          {copiedCode === codeId ? (
                            <Check className="w-3 h-3" />
                          ) : (
                            <Copy className="w-3 h-3" />
                          )}
                        </button>
                        <SyntaxHighlighter
                          style={oneDark as any}
                          language={match[1]}
                          PreTag="div"
                          className="rounded-lg !mt-0 !mb-0"
                          {...props}
                        >
                          {String(children).replace(/\n$/, '')}
                        </SyntaxHighlighter>
                      </div>
                    ) : (
                      <code className={`${className} bg-gray-100 px-1 py-0.5 rounded text-sm`} {...props}>
                        {children}
                      </code>
                    );
                  },
                  // Highlight numbers and metrics in bold
                  p({ children }: { children: React.ReactNode }) {
                    if (typeof children === 'string') {
                      // Simple regex to bold numbers with units or percentages
                      const highlightedText = (children as string).replace(
                        /(\d+(?:\.\d+)?(?:%|k|M|B|ms|s|min|hr|GB|MB|KB)?)/g,
                        '**$1**'
                      );
                      return <p>{highlightedText}</p>;
                    }
                    return <p>{children}</p>;
                  }
                }}
              >
                {message.content}
              </ReactMarkdown>
            </div>
          </div>

          {/* Timestamp */}
          {message.timestamp && (
            <div className={`text-xs text-gray-500 mt-1 ${message.role === 'user' ? 'text-right' : ''}`}>
              {new Date(message.timestamp).toLocaleTimeString()}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default MessageBubble;
