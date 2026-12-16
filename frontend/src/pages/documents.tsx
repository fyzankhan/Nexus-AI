import { ChangeEvent, useEffect, useRef, useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  FileText,
  Loader2,
  RefreshCw,
  Trash2,
  Upload,
  X,
} from "lucide-react";
import { Button } from "../components/ui/button";
import { Card } from "../components/ui/card";
import { cn } from "../lib/utils";
import { documentsApi, type DocumentRecord } from "../lib/documents";

function formatSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}
function formatDate(value: string) {
  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
  }).format(new Date(value));
}

export function Documents() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  useEffect(() => {
    void load();
  }, []);
  async function load() {
    try {
      setDocuments(await documentsApi.list());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load documents");
    } finally {
      setLoading(false);
    }
  }
  async function upload(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setError(null);
    try {
      const document = await documentsApi.upload(file);
      setDocuments((items) => [document, ...items]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
      event.target.value = "";
    }
  }
  async function remove(document: DocumentRecord) {
    if (!window.confirm(`Delete ${document.filename}?`)) return;
    try {
      await documentsApi.remove(document.id);
      setDocuments((items) => items.filter((item) => item.id !== document.id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  }
  async function retry(document: DocumentRecord) {
    setDocuments((items) =>
      items.map((item) =>
        item.id === document.id
          ? { ...item, status: "processing", error: null }
          : item,
      ),
    );
    try {
      const updated = await documentsApi.retry(document.id);
      setDocuments((items) =>
        items.map((item) => (item.id === document.id ? updated : item)),
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Retry failed");
      await load();
    }
  }
  return (
    <div className="space-y-8">
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p className="text-sm text-muted-foreground">Knowledge workspace</p>
          <h1 className="mt-1 text-2xl font-semibold tracking-tight md:text-3xl">
            Documents
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            Upload source material for your enterprise knowledge base.
          </p>
        </div>
        <>
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.docx,.txt"
            className="hidden"
            onChange={upload}
          />
          <Button
            onClick={() => inputRef.current?.click()}
            disabled={uploading}
          >
            <Upload size={16} className="mr-2" />{" "}
            {uploading ? "Processing..." : "Upload document"}
          </Button>
        </>
      </section>
      {error && (
        <div className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300">
          <AlertCircle size={17} className="mt-0.5 shrink-0" />{" "}
          <span className="flex-1">{error}</span>
          <button onClick={() => setError(null)} aria-label="Dismiss error">
            <X size={16} />
          </button>
        </div>
      )}
      <Card className="overflow-hidden">
        <div className="border-b border-border px-5 py-4">
          <h2 className="font-semibold">All documents</h2>
          <p className="mt-1 text-xs text-muted-foreground">
            PDF, DOCX, and TXT files are extracted, chunked, embedded, and
            indexed automatically.
          </p>
        </div>
        {loading ? (
          <div className="flex items-center justify-center p-12 text-sm text-muted-foreground">
            <Loader2 className="mr-2 animate-spin" size={18} /> Loading
            documents...
          </div>
        ) : documents.length === 0 ? (
          <div className="flex flex-col items-center justify-center p-14 text-center">
            <FileText size={28} className="text-muted-foreground" />
            <h3 className="mt-4 font-medium">No documents yet</h3>
            <p className="mt-1 text-sm text-muted-foreground">
              Upload a document to start building your knowledge base.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-muted/50 text-xs text-muted-foreground">
                <tr>
                  <th className="px-5 py-3 font-medium">Filename</th>
                  <th className="px-5 py-3 font-medium">Size</th>
                  <th className="px-5 py-3 font-medium">Status</th>
                  <th className="px-5 py-3 font-medium">Uploaded</th>
                  <th className="px-5 py-3 text-right font-medium">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {documents.map((document) => (
                  <tr key={document.id} className="hover:bg-muted/30">
                    <td className="max-w-xs px-5 py-4">
                      <div className="flex items-center gap-3">
                        <div className="rounded-lg bg-primary/10 p-2 text-primary">
                          <FileText size={16} />
                        </div>
                        <span
                          className="truncate font-medium"
                          title={document.filename}
                        >
                          {document.filename}
                        </span>
                      </div>
                      {document.error && (
                        <div
                          className="mt-1 max-w-sm truncate pl-11 text-xs text-rose-600"
                          title={document.error}
                        >
                          {document.error}
                        </div>
                      )}
                    </td>
                    <td className="whitespace-nowrap px-5 py-4 text-muted-foreground">
                      {formatSize(document.size_bytes)}
                    </td>
                    <td className="px-5 py-4">
                      <Status status={document.status} />
                    </td>
                    <td className="whitespace-nowrap px-5 py-4 text-muted-foreground">
                      {formatDate(document.uploaded_at)}
                    </td>
                    <td className="px-5 py-4">
                      <div className="flex justify-end gap-1">
                        {document.status === "failed" && (
                          <Button
                            variant="ghost"
                            size="icon"
                            onClick={() => void retry(document)}
                            aria-label="Retry ingestion"
                          >
                            <RefreshCw size={16} />
                          </Button>
                        )}
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => void remove(document)}
                          aria-label="Delete document"
                        >
                          <Trash2 size={16} />
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}

function Status({ status }: { status: DocumentRecord["status"] }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium",
        status === "completed"
          ? "bg-emerald-500/10 text-emerald-600"
          : status === "failed"
            ? "bg-rose-500/10 text-rose-600"
            : "bg-amber-500/10 text-amber-600",
      )}
    >
      {status === "completed" ? (
        <CheckCircle2 size={13} />
      ) : status === "failed" ? (
        <AlertCircle size={13} />
      ) : (
        <Loader2 size={13} className="animate-spin" />
      )}
      {status[0].toUpperCase() + status.slice(1)}
    </span>
  );
}
