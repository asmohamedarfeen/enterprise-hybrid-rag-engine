import React, { useState } from 'react';
import { WorkspaceProvider } from './context/WorkspaceContext';
import { Header } from './components/Header';
import { Sidebar } from './components/Sidebar';
import { ChatView } from './components/ChatView';
import { DocumentManager } from './components/DocumentManager';
import { EvalMetricsView } from './components/EvalMetricsView';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'chat' | 'documents' | 'evals'>('chat');

  return (
    <WorkspaceProvider>
      <div className="flex flex-col h-screen w-screen overflow-hidden bg-slate-950 text-slate-100">
        <Header />
        <div className="flex flex-1 overflow-hidden">
          <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
          <main className="flex-1 flex overflow-hidden">
            {activeTab === 'chat' && <ChatView />}
            {activeTab === 'documents' && <DocumentManager />}
            {activeTab === 'evals' && <EvalMetricsView />}
          </main>
        </div>
      </div>
    </WorkspaceProvider>
  );
};

export default App;
