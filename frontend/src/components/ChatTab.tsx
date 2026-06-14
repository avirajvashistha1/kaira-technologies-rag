import { useEffect, useRef, useState } from 'react';
import type { Message, SourceDocument } from '../types';

type SpeechRecognitionResultLike = {
  transcript: string;
};

type SpeechRecognitionEventLike = {
  results: ArrayLike<ArrayLike<SpeechRecognitionResultLike>>;
};

type SpeechRecognitionLike = {
  lang: string;
  interimResults: boolean;
  continuous: boolean;
  start: () => void;
  stop: () => void;
  onresult: ((event: SpeechRecognitionEventLike) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
};

function ChatTab() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'system',
      content:
        'Welcome to the Kaira RAG Chat. Enter a question and the system will use Postgres and ChromaDB to find relevant context before asking the LLM.',
    },
  ]);
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(false);
  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);

  useEffect(() => {
    const SpeechRecognitionImpl =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    setSpeechSupported(Boolean(SpeechRecognitionImpl));
  }, []);

  const toggleRecording = () => {
    const SpeechRecognitionImpl =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognitionImpl) return;

    if (isRecording) {
      recognitionRef.current?.stop();
      return;
    }

    const recognition: SpeechRecognitionLike = new SpeechRecognitionImpl();
    recognition.lang = 'en-US';
    recognition.interimResults = false;
    recognition.continuous = false;

    recognition.onresult = (event) => {
      const transcript = event.results[0]?.[0]?.transcript ?? '';
      if (transcript) {
        setQuery((prev) => (prev.trim() ? `${prev.trim()} ${transcript}` : transcript));
      }
    };
    recognition.onerror = () => setIsRecording(false);
    recognition.onend = () => setIsRecording(false);

    recognitionRef.current = recognition;
    recognition.start();
    setIsRecording(true);
  };

  const sendQuery = async () => {
    const trimmed = query.trim();
    if (!trimmed) return;

    setMessages((prev) => [...prev, { role: 'user', content: trimmed }]);
    setQuery('');
    setLoading(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query: trimmed }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Chat request failed');
      }

      const data = await response.json();
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: data.response, sources: data.sources ?? [] },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content:
            error instanceof Error ? `Error: ${error.message}` : 'Error: Unexpected failure',
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const lastAssistantIndex = messages.reduce(
    (lastIndex, message, index) => (message.role === 'assistant' ? index : lastIndex),
    -1,
  );

  return (
    <div className="space-y-4">
      <div className="rounded-3xl border border-neutral-800 bg-neutral-950/80 p-4">
        {messages.map((message, index) => (
          <div key={index} className="mb-4">
            <div className="flex items-center gap-3">
              <span className="inline-flex h-8 w-8 items-center justify-center rounded-full bg-neutral-800 text-xs uppercase tracking-[0.24em] text-neutral-300">
                {message.role.slice(0, 1)}
              </span>
              <span className="text-sm font-semibold text-neutral-300">
                {message.role === 'assistant' ? 'Assistant' : message.role === 'user' ? 'You' : 'System'}
              </span>
            </div>
            <div className="mt-2 rounded-3xl border border-neutral-800 bg-neutral-900 p-4 text-neutral-200 shadow-sm">
              <p className="whitespace-pre-wrap">{message.content}</p>
            </div>

            {message.role === 'assistant' && index === lastAssistantIndex && (message.sources?.length ?? 0) > 0 && (
              <ReferencedDocuments sources={message.sources!} />
            )}
          </div>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-[1fr_auto]">
        <div className="relative">
          <textarea
            rows={4}
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                sendQuery();
              }
            }}
            placeholder="Type your question here... (Enter to send, Shift+Enter for a new line)"
            className="min-h-[120px] w-full rounded-3xl border border-neutral-800 bg-neutral-950 p-4 pr-14 text-neutral-100 outline-none transition focus:border-rose-500 focus:ring-2 focus:ring-rose-500/20"
            disabled={loading}
          />
          {speechSupported && (
            <button
              type="button"
              onClick={toggleRecording}
              disabled={loading}
              title={isRecording ? 'Stop recording' : 'Speak your question'}
              aria-label={isRecording ? 'Stop recording' : 'Speak your question'}
              className={`absolute bottom-3 right-3 inline-flex h-10 w-10 items-center justify-center rounded-full transition disabled:cursor-not-allowed disabled:opacity-40 ${
                isRecording
                  ? 'animate-pulse bg-rose-600 text-white'
                  : 'bg-neutral-800 text-neutral-300 hover:bg-neutral-700'
              }`}
            >
              <svg viewBox="0 0 24 24" fill="currentColor" className="h-5 w-5">
                <path d="M12 14a3 3 0 0 0 3-3V6a3 3 0 0 0-6 0v5a3 3 0 0 0 3 3z" />
                <path d="M19 11a1 1 0 1 0-2 0 5 5 0 0 1-10 0 1 1 0 1 0-2 0 7 7 0 0 0 6 6.92V20H9a1 1 0 1 0 0 2h6a1 1 0 1 0 0-2h-2v-2.08A7 7 0 0 0 19 11z" />
              </svg>
            </button>
          )}
        </div>
        <button
          onClick={sendQuery}
          disabled={loading || !query.trim()}
          className="inline-flex h-16 items-center justify-center rounded-3xl bg-rose-600 px-6 text-base font-semibold text-white transition hover:bg-rose-500 disabled:cursor-not-allowed disabled:bg-neutral-700"
        >
          {loading ? 'Thinking…' : 'Send'}
        </button>
      </div>

    </div>
  );
}

function ReferencedDocuments({ sources }: { sources: SourceDocument[] }) {
  return (
    <section className="mt-3 rounded-3xl border border-neutral-800 bg-neutral-950/90 p-4">
      <h2 className="mb-3 text-lg font-semibold text-white">Referenced Documents</h2>
      <div className="space-y-3">
        {sources.map((source) => (
          <div key={source.id} className="rounded-3xl border border-neutral-800 bg-neutral-900 p-4">
            <p className="text-sm text-neutral-300">
              <span className="font-semibold text-neutral-100">Source:</span> {source.metadata.title || 'Untitled'}
            </p>
            <p className="mt-2 text-neutral-400 whitespace-pre-wrap">{source.document}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

export default ChatTab;
