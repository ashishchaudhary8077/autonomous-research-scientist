import React from 'react';

const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  return (
    <div className="min-h-screen bg-background-950 text-gray-200 font-sans">
      <header className="px-8 py-6 border-b border-gray-900 bg-background-900/50 backdrop-blur-md">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <h1 className="text-2xl font-black tracking-tighter text-white">
            AUTONOMOUS<span className="text-accent-primary">.SCIENTIST</span>
          </h1>
          <div className="text-xs font-mono text-gray-500">SYSTEM READY</div>
        </div>
      </header>
      <main className="max-w-7xl mx-auto p-8">
        {children}
      </main>
    </div>
  );
};

export default Layout;
