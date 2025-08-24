import React, { useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { Database, Code } from 'lucide-react';

interface PortalDropdownProps {
  isOpen: boolean;
  onClose: () => void;
  triggerRef: React.RefObject<HTMLButtonElement | null>;
  onUploadFiles: () => void;
  onCustomCode: () => void;
  onDataSource: () => void;
}

const PortalDropdown: React.FC<PortalDropdownProps> = ({
  isOpen,
  onClose,
  triggerRef,
  onUploadFiles,
  onCustomCode,
  onDataSource
}) => {
  const [position, setPosition] = useState({ top: 0, left: 0 });
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (isOpen && triggerRef.current) {
      const rect = triggerRef.current.getBoundingClientRect();
      setPosition({
        top: rect.top - 200, // Position above the button
        left: rect.left
      });
    }
  }, [isOpen, triggerRef]);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node) &&
          triggerRef.current && !triggerRef.current.contains(event.target as Node)) {
        onClose();
      }
    };

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => {
        document.removeEventListener('mousedown', handleClickOutside);
      };
    }
  }, [isOpen, onClose, triggerRef]);

  if (!isOpen) return null;

  return createPortal(
    <>
      {/* Backdrop */}
      <div 
        className="fixed inset-0 z-40" 
        onClick={onClose}
      />
      
      {/* Dropdown Menu */}
      <div
        ref={dropdownRef}
        className="fixed z-50 bg-white border border-gray-200 rounded-lg shadow-lg py-2 min-w-48"
        style={{
          top: position.top,
          left: position.left,
          boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)'
        }}
      >
        <div className="px-4 py-2 text-xs font-medium text-gray-500 border-b border-gray-100">
          Add to Analysis
        </div>
        <div className="py-1">
          <button
            className="w-full px-4 py-2 text-left text-sm hover:bg-gray-50 flex items-center space-x-2"
            onClick={() => {
              console.log('Portal Upload Files clicked');
              onUploadFiles();
              onClose();
            }}
          >
            <Database className="w-4 h-4" />
            <span>Upload Files</span>
          </button>
          <button
            className="w-full px-4 py-2 text-left text-sm hover:bg-gray-50 flex items-center space-x-2"
            onClick={() => {
              console.log('Portal Custom Code clicked');
              onCustomCode();
              onClose();
            }}
          >
            <Code className="w-4 h-4" />
            <span>Custom Code</span>
          </button>
          <button
            className="w-full px-4 py-2 text-left text-sm hover:bg-gray-50 flex items-center space-x-2"
            onClick={() => {
              console.log('Portal Data Source clicked');
              onDataSource();
              onClose();
            }}
          >
            <Database className="w-4 h-4" />
            <span>Data Source</span>
          </button>
        </div>
      </div>
    </>,
    document.body
  );
};

export default PortalDropdown;
