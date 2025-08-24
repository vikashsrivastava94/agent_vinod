import React, { useState } from 'react';
import { Settings, Database, Cloud, Server, Cpu, ChevronDown, ChevronRight, Plus, Check, X, Edit3 } from 'lucide-react';
import { ModelConfig, DataConnector } from '../types';

interface RightSidebarProps {
  modelConfig: ModelConfig;
  onModelConfigChange: (config: ModelConfig) => void;
  dataConnectors: DataConnector[];
  onDataConnectorsChange: (connectors: DataConnector[]) => void;
  selectedCluster: string;
  onClusterChange: (cluster: string) => void;
}

const RightSidebar: React.FC<RightSidebarProps> = ({
  modelConfig,
  onModelConfigChange,
  dataConnectors,
  onDataConnectorsChange,
  selectedCluster,
  onClusterChange
}) => {
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['model', 'connectors']));
  const [showNewConnector, setShowNewConnector] = useState(false);
  const [newConnector, setNewConnector] = useState({
    name: '',
    type: 's3' as 's3' | 'databricks' | 'sql',
    config: {}
  });

  const availableModels = [
    { id: 'anthropic.claude-3-5-sonnet-20240620-v1:0', name: 'Claude 3.5 Sonnet', provider: 'Anthropic' },
    { id: 'anthropic.claude-4-sonnet-20250514-v1:0', name: 'Claude 4 Sonnet', provider: 'Anthropic' },
    { id: 'anthropic.claude-4-opus-20250514-v1:0', name: 'Claude 4 Opus', provider: 'Anthropic' },
    { id: 'gpt-4o', name: 'GPT-4o', provider: 'OpenAI' },
    { id: 'gpt-o3-mini', name: 'GPT-o3 Mini', provider: 'OpenAI' }
  ];

  const availableClusters = [
    { id: 'analytics-cluster-1', name: 'Analytics Cluster 1', status: 'running' },
    { id: 'ml-cluster-2', name: 'ML Cluster 2', status: 'running' },
    { id: 'dev-cluster-3', name: 'Dev Cluster 3', status: 'stopped' }
  ];

  const toggleSection = (section: string) => {
    const newExpanded = new Set(expandedSections);
    if (newExpanded.has(section)) {
      newExpanded.delete(section);
    } else {
      newExpanded.add(section);
    }
    setExpandedSections(newExpanded);
  };

  const handleModelChange = (modelId: string) => {
    onModelConfigChange({
      ...modelConfig,
      model_name: modelId
    });
  };

  const handleParameterChange = (param: keyof ModelConfig, value: number) => {
    onModelConfigChange({
      ...modelConfig,
      [param]: value
    });
  };

  const addDataConnector = () => {
    if (newConnector.name.trim()) {
      const connector: DataConnector = {
        id: Date.now().toString(),
        name: newConnector.name,
        type: newConnector.type,
        config: newConnector.config,
        status: 'connected'
      };
      
      onDataConnectorsChange([...dataConnectors, connector]);
      setNewConnector({ name: '', type: 's3', config: {} });
      setShowNewConnector(false);
    }
  };

  const removeDataConnector = (id: string) => {
    onDataConnectorsChange(dataConnectors.filter(c => c.id !== id));
  };

  const getConnectorIcon = (type: string) => {
    switch (type) {
      case 's3': return <Cloud className="w-4 h-4 text-orange-500" />;
      case 'databricks': return <Database className="w-4 h-4 text-red-500" />;
      case 'sql': return <Server className="w-4 h-4 text-blue-500" />;
      default: return <Database className="w-4 h-4 text-gray-500" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'connected': return 'text-green-500';
      case 'disconnected': return 'text-red-500';
      case 'connecting': return 'text-yellow-500';
      default: return 'text-gray-500';
    }
  };

  return (
    <div className="h-full flex flex-col bg-white">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 flex-shrink-0">
        <div className="flex items-center space-x-2">
          <Settings className="w-5 h-5 text-gray-600" />
          <h2 className="text-lg font-semibold text-gray-900">Settings</h2>
        </div>
      </div>

      {/* Settings Content - Scrollable */}
      <div className="flex-1 overflow-y-auto custom-scrollbar">
        
        {/* Model Configuration */}
        <div className="border-b border-gray-200">
          <button
            onClick={() => toggleSection('model')}
            className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
          >
            <div className="flex items-center space-x-2">
              <Cpu className="w-4 h-4 text-purple-500" />
              <span className="font-medium text-gray-900">Model Configuration</span>
            </div>
            {expandedSections.has('model') ? (
              <ChevronDown className="w-4 h-4 text-gray-500" />
            ) : (
              <ChevronRight className="w-4 h-4 text-gray-500" />
            )}
          </button>

          {expandedSections.has('model') && (
            <div className="px-4 pb-4 space-y-4">
              {/* Model Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  AI Model
                </label>
                <select
                  value={modelConfig.model_name}
                  onChange={(e) => handleModelChange(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent text-sm"
                >
                  {availableModels.map(model => (
                    <option key={model.id} value={model.id}>
                      {model.name} ({model.provider})
                    </option>
                  ))}
                </select>
              </div>

              {/* Temperature */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Temperature: {modelConfig.temperature}
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={modelConfig.temperature}
                  onChange={(e) => handleParameterChange('temperature', parseFloat(e.target.value))}
                  className="w-full"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>Focused</span>
                  <span>Creative</span>
                </div>
              </div>

              {/* Max Tokens */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Max Tokens
                </label>
                <input
                  type="number"
                  min="100"
                  max="8000"
                  value={modelConfig.max_tokens}
                  onChange={(e) => handleParameterChange('max_tokens', parseInt(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent text-sm"
                />
              </div>

              {/* Top P */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Top P: {modelConfig.top_p}
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={modelConfig.top_p}
                  onChange={(e) => handleParameterChange('top_p', parseFloat(e.target.value))}
                  className="w-full"
                />
              </div>
            </div>
          )}
        </div>

        {/* Data Connectors */}
        <div className="border-b border-gray-200">
          <button
            onClick={() => toggleSection('connectors')}
            className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
          >
            <div className="flex items-center space-x-2">
              <Database className="w-4 h-4 text-blue-500" />
              <span className="font-medium text-gray-900">Data Connectors</span>
            </div>
            {expandedSections.has('connectors') ? (
              <ChevronDown className="w-4 h-4 text-gray-500" />
            ) : (
              <ChevronRight className="w-4 h-4 text-gray-500" />
            )}
          </button>

          {expandedSections.has('connectors') && (
            <div className="px-4 pb-4 space-y-3">
              {/* Existing Connectors */}
              {dataConnectors.map(connector => (
                <div key={connector.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex items-center space-x-3">
                    {getConnectorIcon(connector.type)}
                    <div>
                      <div className="text-sm font-medium text-gray-900">{connector.name}</div>
                      <div className="text-xs text-gray-500 capitalize">{connector.type}</div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className={`w-2 h-2 rounded-full ${connector.status === 'connected' ? 'bg-green-400' : 'bg-red-400'}`}></div>
                    <span className={`text-xs ${getStatusColor(connector.status)}`}>
                      {connector.status}
                    </span>
                    <button
                      onClick={() => removeDataConnector(connector.id)}
                      className="p-1 text-gray-400 hover:text-red-500 transition-colors"
                    >
                      <X className="w-3 h-3" />
                    </button>
                  </div>
                </div>
              ))}

              {/* Add New Connector */}
              {showNewConnector ? (
                <div className="p-3 border border-gray-300 rounded-lg space-y-3">
                  <input
                    type="text"
                    placeholder="Connector name..."
                    value={newConnector.name}
                    onChange={(e) => setNewConnector({ ...newConnector, name: e.target.value })}
                    className="w-full px-3 py-2 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  />
                  <select
                    value={newConnector.type}
                    onChange={(e) => setNewConnector({ ...newConnector, type: e.target.value as any })}
                    className="w-full px-3 py-2 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  >
                    <option value="s3">Amazon S3</option>
                    <option value="databricks">Databricks</option>
                    <option value="sql">SQL Database</option>
                  </select>
                  <div className="flex space-x-2">
                    <button
                      onClick={addDataConnector}
                      className="flex-1 flex items-center justify-center space-x-1 px-3 py-2 bg-primary-600 text-white text-sm rounded hover:bg-primary-700 transition-colors"
                    >
                      <Check className="w-3 h-3" />
                      <span>Add</span>
                    </button>
                    <button
                      onClick={() => setShowNewConnector(false)}
                      className="flex-1 flex items-center justify-center space-x-1 px-3 py-2 bg-gray-200 text-gray-700 text-sm rounded hover:bg-gray-300 transition-colors"
                    >
                      <X className="w-3 h-3" />
                      <span>Cancel</span>
                    </button>
                  </div>
                </div>
              ) : (
                <button
                  onClick={() => setShowNewConnector(true)}
                  className="w-full flex items-center justify-center space-x-2 p-3 border-2 border-dashed border-gray-300 rounded-lg text-gray-500 hover:border-primary-300 hover:text-primary-600 transition-colors"
                >
                  <Plus className="w-4 h-4" />
                  <span className="text-sm">Add Data Connector</span>
                </button>
              )}
            </div>
          )}
        </div>

        {/* Databricks Clusters */}
        <div className="border-b border-gray-200">
          <button
            onClick={() => toggleSection('clusters')}
            className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
          >
            <div className="flex items-center space-x-2">
              <Cpu className="w-4 h-4 text-red-500" />
              <span className="font-medium text-gray-900">Databricks Clusters</span>
            </div>
            {expandedSections.has('clusters') ? (
              <ChevronDown className="w-4 h-4 text-gray-500" />
            ) : (
              <ChevronRight className="w-4 h-4 text-gray-500" />
            )}
          </button>

          {expandedSections.has('clusters') && (
            <div className="px-4 pb-4 space-y-2">
              {availableClusters.map(cluster => (
                <label key={cluster.id} className="flex items-center space-x-3 p-2 rounded hover:bg-gray-50 cursor-pointer">
                  <input
                    type="radio"
                    name="cluster"
                    value={cluster.id}
                    checked={selectedCluster === cluster.id}
                    onChange={(e) => onClusterChange(e.target.value)}
                    className="text-primary-600 focus:ring-primary-500"
                  />
                  <div className="flex-1">
                    <div className="text-sm font-medium text-gray-900">{cluster.name}</div>
                    <div className="flex items-center space-x-2">
                      <div className={`w-2 h-2 rounded-full ${cluster.status === 'running' ? 'bg-green-400' : 'bg-gray-400'}`}></div>
                      <span className="text-xs text-gray-500 capitalize">{cluster.status}</span>
                    </div>
                  </div>
                </label>
              ))}
            </div>
          )}
        </div>

        {/* Analysis Settings */}
        <div>
          <button
            onClick={() => toggleSection('analysis')}
            className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
          >
            <div className="flex items-center space-x-2">
              <Settings className="w-4 h-4 text-green-500" />
              <span className="font-medium text-gray-900">Analysis Settings</span>
            </div>
            {expandedSections.has('analysis') ? (
              <ChevronDown className="w-4 h-4 text-gray-500" />
            ) : (
              <ChevronRight className="w-4 h-4 text-gray-500" />
            )}
          </button>

          {expandedSections.has('analysis') && (
            <div className="px-4 pb-4 space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-700">Auto-generate plots</span>
                <input type="checkbox" defaultChecked className="text-primary-600 focus:ring-primary-500" />
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-700">Include statistical tests</span>
                <input type="checkbox" defaultChecked className="text-primary-600 focus:ring-primary-500" />
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-700">Create Databricks notebook</span>
                <input type="checkbox" defaultChecked className="text-primary-600 focus:ring-primary-500" />
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default RightSidebar;
