import { useState } from 'react';
import AddDataTab from './components/AddDataTab';
import ChatTab from './components/ChatTab';
import DocumentsTab from './components/DocumentsTab';
import NewsTicker from './components/NewsTicker';
import VectorsTab from './components/VectorsTab';
import Watermark from './components/Watermark';

type Tab = 'chat' | 'documents' | 'vectors' | 'add-data';

const TABS: { id: Tab; label: string }[] = [
  { id: 'chat', label: 'Chat' },
  { id: 'documents', label: 'Postgres Data' },
  { id: 'vectors', label: 'Vector Store' },
  { id: 'add-data', label: 'Add Data' },
];

function App() {
  const [activeTab, setActiveTab] = useState<Tab>('chat');

  return (
    <div className="relative min-h-screen px-4 py-6 pb-16 text-neutral-100 sm:px-6 lg:px-8">
      <Watermark />
      <div className="relative z-10 mx-auto max-w-4xl rounded-3xl border border-neutral-800 bg-neutral-900/80 p-6 shadow-2xl shadow-neutral-950/40 backdrop-blur">
        <header className="mb-6">
          <h1 className="text-3xl font-semibold tracking-tight text-white">Kaira RAG Chat</h1>
          <p className="mt-2 max-w-2xl text-neutral-400">
            Ask a question and the backend will perform a similarity search against documents stored in ChromaDB using embeddings from OpenAI.
          </p>
        </header>

        <nav className="mb-6 flex flex-wrap gap-2 border-b border-neutral-800 pb-4">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`rounded-2xl px-4 py-2 text-sm font-semibold transition ${
                activeTab === tab.id
                  ? 'bg-rose-600 text-white'
                  : 'border border-neutral-800 text-neutral-300 hover:border-rose-500'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>

        {activeTab === 'chat' && <ChatTab />}
        {activeTab === 'documents' && <DocumentsTab />}
        {activeTab === 'vectors' && <VectorsTab />}
        {activeTab === 'add-data' && <AddDataTab />}
      </div>

      <NewsTicker />
    </div>
  );
}

export default App;
