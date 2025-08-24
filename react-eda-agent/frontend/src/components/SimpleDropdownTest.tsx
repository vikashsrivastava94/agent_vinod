import React, { useState } from 'react';
import { Plus, Database, Code } from 'lucide-react';

const SimpleDropdownTest: React.FC = () => {
  const [showMenu, setShowMenu] = useState(false);

  return (
    <div className="fixed top-4 right-4 z-50 bg-white p-4 border rounded-lg shadow-lg">
      <h4 className="text-sm font-medium mb-2">Dropdown Test</h4>
      
      <div className="relative">
        <button
          onClick={(e) => {
            e.preventDefault();
            e.stopPropagation();
            console.log('Test dropdown button clicked, showMenu:', showMenu);
            setShowMenu(!showMenu);
          }}
          className="w-10 h-10 bg-blue-500 hover:bg-blue-600 rounded-lg flex items-center justify-center text-white"
        >
          <Plus className="w-5 h-5" />
        </button>

        {showMenu && (
          <>
            <div 
              className="fixed inset-0 z-40" 
              onClick={() => setShowMenu(false)}
            />
            <div className="absolute top-full left-0 mt-2 bg-white border border-gray-200 rounded-lg shadow-lg py-2 z-50 min-w-48">
              <div className="px-4 py-2 text-xs font-medium text-gray-500 border-b border-gray-100">
                Test Menu
              </div>
              <div className="py-1">
                <button
                  className="w-full px-4 py-2 text-left text-sm hover:bg-gray-50 flex items-center space-x-2"
                  onClick={() => {
                    console.log('Test Upload Files clicked');
                    setShowMenu(false);
                  }}
                >
                  <Database className="w-4 h-4" />
                  <span>Upload Files</span>
                </button>
                <button
                  className="w-full px-4 py-2 text-left text-sm hover:bg-gray-50 flex items-center space-x-2"
                  onClick={() => {
                    console.log('Test Custom Code clicked');
                    setShowMenu(false);
                  }}
                >
                  <Code className="w-4 h-4" />
                  <span>Custom Code</span>
                </button>
              </div>
            </div>
          </>
        )}
      </div>

      <div className="mt-2 text-xs text-gray-600">
        State: {showMenu ? 'Open' : 'Closed'}
      </div>
    </div>
  );
};

export default SimpleDropdownTest;
