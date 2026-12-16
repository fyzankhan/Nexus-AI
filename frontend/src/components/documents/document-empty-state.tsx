import { FileText } from "lucide-react";
export function DocumentEmptyState() { return <div className="flex flex-col items-center justify-center p-14 text-center"><FileText size={28} className="text-muted-foreground" /><h3 className="mt-4 font-medium">No documents yet</h3><p className="mt-1 text-sm text-muted-foreground">Upload a document to start building your knowledge base.</p></div>; }
