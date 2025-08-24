import React from 'react';

interface ResponsiveLayoutProps {
  leftSidebar: React.ReactNode;
  rightSidebar: React.ReactNode;
  mainContent: React.ReactNode;
  header: React.ReactNode;
  leftSidebarOpen: boolean;
  rightSidebarOpen: boolean;
}

const ResponsiveLayout: React.FC<ResponsiveLayoutProps> = ({
  leftSidebar,
  rightSidebar,
  mainContent,
  header,
  leftSidebarOpen,
  rightSidebarOpen
}) => {
  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      {/* Left Sidebar */}
      <div 
        className={`
          ${leftSidebarOpen ? 'w-80' : 'w-0'} 
          transition-all duration-300 ease-in-out
          flex-shrink-0 
          border-r border-gray-200 
          bg-white 
          overflow-hidden
          z-20
        `}
        style={{ 
          transform: leftSidebarOpen ? 'translateX(0)' : 'translateX(-100%)',
          position: 'relative'
        }}
      >
        <div className="h-full overflow-hidden">
          {leftSidebar}
        </div>
      </div>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 relative">
        {/* Header */}
        <div className="flex-shrink-0 z-10">
          {header}
        </div>

        {/* Chat Interface */}
        <div className="flex-1 min-h-0 relative">
          {mainContent}
        </div>
      </div>

      {/* Right Sidebar */}
      <div 
        className={`
          ${rightSidebarOpen ? 'w-80' : 'w-0'} 
          transition-all duration-300 ease-in-out
          flex-shrink-0 
          border-l border-gray-200 
          bg-white 
          overflow-hidden
          z-20
        `}
        style={{ 
          transform: rightSidebarOpen ? 'translateX(0)' : 'translateX(100%)',
          position: 'relative'
        }}
      >
        <div className="h-full overflow-hidden">
          {rightSidebar}
        </div>
      </div>

      {/* Overlay for mobile */}
      {(leftSidebarOpen || rightSidebarOpen) && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-25 z-10 md:hidden"
          onClick={() => {
            // This would need to be passed as a prop to close sidebars
          }}
        />
      )}
    </div>
  );
};

export default ResponsiveLayout;
