export type Message = {
  role: 'user' | 'assistant' | 'system';
  content: string;
  sources?: SourceDocument[];
};

export type SourceDocument = {
  id: string;
  document: string;
  metadata: Record<string, string>;
  score?: number;
};

export type DocumentSummary = {
  id: number;
  title: string;
  source: string | null;
  content: string;
  created_at: string | null;
};

export type DocumentListResponse = {
  items: DocumentSummary[];
  total: number;
};

export type VectorRecord = {
  id: string;
  document: string;
  metadata: Record<string, string>;
};

export type VectorListResponse = {
  items: VectorRecord[];
  total: number;
};

export type NewsItem = {
  title: string;
  link?: string | null;
};
