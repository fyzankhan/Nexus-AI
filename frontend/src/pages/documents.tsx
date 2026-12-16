import type { ChangeEvent } from "react";
import { useEffect, useRef, useState } from "react";
import { AlertCircle, FileText, Loader2, Upload, X } from "lucide-react";
import { Button } from "../components/ui/button";
import { Card } from "../components/ui/card";
import { DocumentEmptyState } from "../components/documents/document-empty-state";
import { DocumentsTable } from "../components/documents/documents-table";
import { documentsApi, type DocumentRecord } from "../lib/documents";

export function Documents() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  useEffect(() => { void load(); }, []);
  async function load() { try { setDocuments(await documentsApi.list()); } catch (err) { setError(err instanceof Error ? err.message : "Unable to load documents"); } finally { setLoading(false); } }
  async function upload(event: ChangeEvent<HTMLInputElement>) { const file = event.target.files?.[0]; if (!file) return; setUploading(true); setError(null); try { const document = await documentsApi.upload(file); setDocuments((items) => [document, ...items]); } catch (err) { setError(err instanceof Error ? err.message : "Upload failed"); } finally { setUploading(false); event.target.value = ""; } }
  async function remove(document: DocumentRecord) { if (!window.confirm(`Delete ${document.filename}?`)) return; try { await documentsApi.remove(document.id); setDocuments((items) => items.filter((item) => item.id !== document.id)); } catch (err) { setError(err instanceof Error ? err.message : "Delete failed"); } }
  async function retry(document: DocumentRecord) { setDocuments((items) => items.map((item) => item.id === document.id ? { ...item, status: "processing", error: null } : item)); try { const updated = await documentsApi.retry(document.id); setDocuments((items) => items.map((item) => item.id === document.id ? updated : item)); } catch (err) { setError(err instanceof Error ? err.message : "Retry failed"); await load(); } }
  return <div className="space-y-8"><section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end"><div><p className="text-sm text-muted-foreground">Knowledge workspace</p><h1 className="mt-1 text-2xl font-semibold tracking-tight md:text-3xl">Documents</h1><p className="mt-2 text-sm text-muted-foreground">Upload source material for your enterprise knowledge base.</p></div><><input ref={inputRef} type="file" accept=".pdf,.docx,.txt" className="hidden" onChange={upload} /><Button onClick={() => inputRef.current?.click()} disabled={uploading}><Upload size={16} className="mr-2" /> {uploading ? "Processing..." : "Upload document"}</Button></></section>{error && <div className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300"><AlertCircle size={17} className="mt-0.5 shrink-0" /><span className="flex-1">{error}</span><button onClick={() => setError(null)} aria-label="Dismiss error"><X size={16} /></button></div>}<Card className="overflow-hidden"><div className="border-b border-border px-5 py-4"><h2 className="font-semibold">All documents</h2><p className="mt-1 text-xs text-muted-foreground">PDF, DOCX, and TXT files are extracted, chunked, embedded, and indexed automatically.</p></div>{loading ? <div className="flex items-center justify-center p-12 text-sm text-muted-foreground"><Loader2 className="mr-2 animate-spin" size={18} /> Loading documents...</div> : documents.length === 0 ? <DocumentEmptyState /> : <DocumentsTable documents={documents} onRetry={(document) => void retry(document)} onDelete={(document) => void remove(document)} />}</Card></div>;
}
