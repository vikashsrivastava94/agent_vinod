import React, { useState, useEffect } from 'react';
import { X, Settings, Cpu, Thermometer, Hash, Layers } from 'lucide-react';
import { ModelConfig } from '../types';
import { apiService } from '../services/api';

interface SettingsPanelProps {
  modelConfig: ModelConfig;
  onModelConfigChange: (config: ModelConfig) => void;
  onClose: () => void;
}

const SettingsPanel: React.FC<SettingsPanelProps> = ({
  modelConfig,
  onModelConfigChange,
  onClose
}) => {
  const [availableModels, setAvailableModels] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [localConfig, setLocalConfig] = useState<ModelConfig>(modelConfig);

  useEffect(() => {
    loadAvailableModels();
  }, []);

  useEffect(() => {
    setLocalConfig(modelConfig);
  }, [modelConfig]);

  const loadAvailableModels = async () => {
    setIsLoading(true);
    try {
      console.log('Loading available models...');
      const response = await apiService.getAvailableModels();
      console.log('Models loaded:', response);
      setAvailableModels(response.models);
    } catch (error) {
      console.error('Failed to load models:', error);
      // Set a fallback list of models
      setAvailableModels([
        'anthropic.claude-3-haiku-20240307-v1:0',
        'anthropic.claude-3-sonnet-20240229-v1:0',
        'anthropic.claude-3-5-sonnet-20240620-v1:0'
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleConfigChange = (key: keyof ModelConfig, value: any) => {
    const newConfig = { ...localConfig, [key]: value };
    setLocalConfig(newConfig);
    onModelConfigChange(newConfig);
  };

  const getModelDisplayName = (modelId: string) => {
    // Convert model IDs to friendly names
    const modelNames: Record<string, string> = {
      'anthropic.claude-3-haiku-20240307-v1:0': 'Claude 3 Haiku',
      'anthropic.claude-3-sonnet-20240229-v1:0': 'Claude 3 Sonnet',
      'anthropic.claude-3-opus-20240229-v1:0': 'Claude 3 Opus',
      'anthropic.claude-3-5-sonnet-20240620-v1:0': 'Claude 3.5 Sonnet',
      'us.anthropic.claude-3-5-haiku-20241022-v1:0': 'Claude 3.5 Haiku',
      'us.anthropic.claude-3-5-sonnet-20241022-v2:0': 'Claude 3.5 Sonnet v2',
      'amazon.titan-text-express-v1': 'Titan Text Express',
      'amazon.titan-text-lite-v1': 'Titan Text Lite',
    };
    
    return modelNames[modelId] || modelId;
  };

  const subAgents = [
    {
      name: 'data_analyst',
      description: 'Statistical analysis and data exploration',
      icon: '📊',
      tools: ['python_repl', 'read_file', 'register_file', 'get_data_dictionary']
    },
    {
      name: 'visualization_expert',
      description: 'Charts, plots, and visual representations',
      icon: '📈',
      tools: ['python_repl', 'execute_code', 'write_file']
    },
    {
      name: 'data_engineer',
      description: 'Data cleaning and preprocessing',
      icon: '🔧',
      tools: ['python_repl', 'read_file', 'write_file', 'register_file']
    },
    {
      name: 'ml_specialist',
      description: 'Machine learning and model development',
      icon: '🤖',
      tools: ['python_repl', 'execute_code', 'write_file', 'get_data_dictionary']
    }
  ];

  return (
    <div className="h-full flex flex-col bg-white">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        <div className="flex items-center space-x-2">
          <Settings className="w-5 h-5 text-gray-600" />
          <h2 className="text-lg font-semibold text-gray-900">Settings</h2>
        </div>
        <button
          onClick={onClose}
          className="p-1 rounded-lg hover:bg-gray-100 transition-colors"
        >
          <X className="w-5 h-5 text-gray-500" />
        </button>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto custom-scrollbar p-4 space-y-6">
        {/* Model Configuration */}
        <div>
          <h3 className="text-sm font-medium text-gray-900 mb-3 flex items-center space-x-2">
            <Cpu className="w-4 h-4" />
            <span>Model Configuration</span>
          </h3>
          
          <div className="space-y-4">
            {/* Model Selection */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Model
              </label>
              <select
                value={localConfig.model_name}
                onChange={(e) => handleConfigChange('model_name', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                disabled={isLoading}
              >
                {isLoading ? (
                  <option>Loading models...</option>
                ) : (
                  availableModels.map((model) => (
                    <option key={model} value={model}>
                      {getModelDisplayName(model)}
                    </option>
                  ))
                )}
              </select>
            </div>

            {/* Temperature */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center space-x-2">
                <Thermometer className="w-4 h-4" />
                <span>Temperature: {localConfig.temperature}</span>
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.1"
                value={localConfig.temperature}
                onChange={(e) => handleConfigChange('temperature', parseFloat(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
              />
              <div className="flex justify-between text-xs text-gray-500 mt-1">
                <span>Focused</span>
                <span>Creative</span>
              </div>
            </div>

            {/* Max Tokens */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center space-x-2">
                <Hash className="w-4 h-4" />
                <span>Max Tokens</span>
              </label>
              <input
                type="number"
                min="100"
                max="4000"
                step="100"
                value={localConfig.max_tokens}
                onChange={(e) => handleConfigChange('max_tokens', parseInt(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>

            {/* Top P */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Top P: {localConfig.top_p}
              </label>
              <input
                type="range"
                min="0.1"
                max="1"
                step="0.1"
                value={localConfig.top_p}
                onChange={(e) => handleConfigChange('top_p', parseFloat(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
              />
            </div>
          </div>
        </div>

        {/* Sub-Agents Information */}
        <div>
          <h3 className="text-sm font-medium text-gray-900 mb-3 flex items-center space-x-2">
            <Layers className="w-4 h-4" />
            <span>Available Sub-Agents</span>
          </h3>
          
          <div className="space-y-3">
            {subAgents.map((agent) => (
              <div key={agent.name} className="p-3 bg-gray-50 rounded-lg">
                <div className="flex items-start space-x-3">
                  <span className="text-lg">{agent.icon}</span>
                  <div className="flex-1">
                    <h4 className="text-sm font-medium text-gray-900 capitalize">
                      {agent.name.replace('_', ' ')}
                    </h4>
                    <p className="text-xs text-gray-600 mt-1">{agent.description}</p>
                    <div className="flex flex-wrap gap-1 mt-2">
                      {agent.tools.map((tool) => (
                        <span
                          key={tool}
                          className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-primary-100 text-primary-800"
                        >
                          {tool}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* System Information */}
        <div>
          <h3 className="text-sm font-medium text-gray-900 mb-3">System Information</h3>
          <div className="space-y-2 text-sm text-gray-600">
            <div className="flex justify-between">
              <span>Version:</span>
              <span>1.0.0</span>
            </div>
            <div className="flex justify-between">
              <span>Backend:</span>
              <span>FastAPI + Deep Agents</span>
            </div>
            <div className="flex justify-between">
              <span>Frontend:</span>
              <span>React + TypeScript</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SettingsPanel;
