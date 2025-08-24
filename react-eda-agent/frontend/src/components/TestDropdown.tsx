import React, { useState } from 'react';
import { Plus, Database, Code } from 'lucide-react';

const TestDropdown: React.FC = () => {
  const [showMenu, setShowMenu] = useState(false);

  return (
    <div className="p-4 bg-white border rounded-lg">
      <h3 className="text-lg font-medium mb-4">Dropdown Test</h3>
      
      <div className="relative">
        <button
          onClick={() => {
            console.log('Test button clicked, showMenu:', showMenu);
            setShowMenu(!showMenu);
          }}
          className="w-10 h-10 bg-blue-500 hover:bg-blue-600 rounded-lg flex items-center justify-center text-white"
        >
          <Plus className="w-5 h-5" />
        </button>

        {showMenu && (
          <div className="absolute top-full left-0 mt-2 bg-white border border-gray-200 rounded-lg shadow-lg py-2 z-50 min-w-48">
            <div className="px-4 py-2 text-xs font-medium text-gray-500 border-b border-gray-100">
              Test Menu
            </div>
            <div className="py-1">
              <button
                className="w-full px-4 py-2 text-left text-sm hover:bg-gray-50 flex items-center space-x-2"
                onClick={() => {
                  console.log('Upload Files clicked');
                  setShowMenu(false);
                }}
              >
                <Database className="w-4 h-4" />
                <span>Upload Files</span>
              </button>
              <button
                className="w-full px-4 py-2 text-left text-sm hover:bg-gray-50 flex items-center space-x-2"
                onClick={() => {
                  console.log('Custom Code clicked');
                  setShowMenu(false);
                }}
              >
                <Code className="w-4 h-4" />
                <span>Custom Code</span>
              </button>
            </div>
          </div>
        )}
      </div>

      <div className="mt-4 text-sm text-gray-600">
        Menu state: {showMenu ? 'Open' : 'Closed'}
      </div>
    </div>
  );
};

export default TestDropdown;
