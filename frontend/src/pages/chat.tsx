import { useEffect, useRef, useState } from "react";
import { Loader2 } from "lucide-react";
import { api, type ChatMessage, type Conversation } from "../lib/api";
import { ChatComposer } from "../components/chat/chat-composer";
import { ChatHeader, type ChatMode } from "../components/chat/chat-header";
import { ConversationSidebar } from "../components/chat/conversation-sidebar";
import { MessageBubble } from "../components/chat/message-bubble";
import {
  RetrievalSettings,
  type SearchMode,
} from "../components/chat/retrieval-settings";

export function Chat() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selected, setSelected] = useState<Conversation | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [initializing, setInitializing] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [mode, setMode] = useState<ChatMode>("general");
  const [topK, setTopK] = useState(5);
  const [searchMode, setSearchMode] = useState<SearchMode>("hybrid");
  const [semanticRanking, setSemanticRanking] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    void loadConversations();
  }, []);
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function loadConversations() {
    try {
      const items = await api.listConversations();
      setConversations(items);
      if (items[0]) await selectConversation(items[0]);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to load conversations",
      );
    } finally {
      setInitializing(false);
    }
  }

  async function selectConversation(conversation: Conversation) {
    setSelected(conversation);
    setError(null);
    try {
      setMessages((await api.getConversation(conversation.id)).messages);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to load conversation",
      );
    }
  }

  async function newChat() {
    try {
      const conversation = await api.createConversation();
      setConversations((items) => [conversation, ...items]);
      await selectConversation(conversation);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to create conversation",
      );
    }
  }

  async function removeConversation(id: string) {
    try {
      await api.deleteConversation(id);
      const remaining = conversations.filter(
        (conversation) => conversation.id !== id,
      );
      setConversations(remaining);
      if (selected?.id === id) {
        setSelected(null);
        setMessages([]);
        if (remaining[0]) await selectConversation(remaining[0]);
      }
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to delete conversation",
      );
    }
  }

  function updateAssistant(id: string, update: Partial<ChatMessage>) {
    setMessages((items) =>
      items.map((message) =>
        message.id === id ? { ...message, ...update } : message,
      ),
    );
  }

  async function sendMessage() {
    const content = input.trim();
    if (!content || !selected || loading) return;
    const assistantId = `local-assistant-${Date.now()}`;
    const userMessage: ChatMessage = {
      id: `local-user-${Date.now()}`,
      role: "user",
      content,
      mode,
      created_at: new Date().toISOString(),
    };
    setMessages((items) => [
      ...items,
      userMessage,
      {
        id: assistantId,
        role: "assistant",
        content: "",
        mode,
        citations: [],
        created_at: new Date().toISOString(),
      },
    ]);
    setInput("");
    setLoading(true);
    setError(null);
    try {
      await api.streamMessage(
        selected.id,
        content,
        {
          mode,
          top_k: mode === "knowledge" ? topK : undefined,
          search_mode: mode === "knowledge" ? searchMode : undefined,
          semantic_ranking: mode === "knowledge" ? semanticRanking : false,
        },
        (delta) =>
          setMessages((items) =>
            items.map((message) =>
              message.id === assistantId
                ? { ...message, content: message.content + delta }
                : message,
            ),
          ),
        (citations) => updateAssistant(assistantId, { citations }),
        (payload) =>
          updateAssistant(assistantId, {
            id: payload.message_id,
            citations: payload.citations,
            latency_ms: payload.latency_ms,
            retrieval_latency_ms: payload.retrieval_latency_ms,
            generation_latency_ms: payload.generation_latency_ms,
            total_tokens: payload.total_tokens,
            grounded: payload.grounded,
          }),
      );
      setConversations((items) =>
        items.map((conversation) =>
          conversation.id === selected.id
            ? {
                ...conversation,
                title:
                  conversation.title === "New conversation"
                    ? content.slice(0, 45)
                    : conversation.title,
                updated_at: new Date().toISOString(),
              }
            : conversation,
        ),
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to send message");
      setMessages((items) =>
        items.filter((message) => message.id !== assistantId),
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex h-[calc(100vh-9rem)] min-h-[560px] overflow-hidden rounded-xl border border-border bg-card shadow-soft">
      <ConversationSidebar
        conversations={conversations}
        selectedId={selected?.id}
        onNew={() => void newChat()}
        onSelect={(conversation) => void selectConversation(conversation)}
        onDelete={(id) => void removeConversation(id)}
      />
      <section className="flex min-w-0 flex-1 flex-col">
        <ChatHeader
          title={selected?.title ?? "New conversation"}
          mode={mode}
          onModeChange={setMode}
          onNew={() => void newChat()}
        />
        {mode === "knowledge" && (
          <RetrievalSettings
            topK={topK}
            searchMode={searchMode}
            semanticRanking={semanticRanking}
            onTopKChange={setTopK}
            onSearchModeChange={setSearchMode}
            onSemanticChange={setSemanticRanking}
          />
        )}
        {initializing ? (
          <div className="flex flex-1 items-center justify-center text-sm text-muted-foreground">
            <Loader2 className="mr-2 animate-spin" size={18} /> Loading
            conversations...
          </div>
        ) : (
          <>
            <div className="flex-1 overflow-y-auto p-4 md:p-8">
              {!messages.length && <EmptyState mode={mode} />}
              <div className="mx-auto max-w-3xl space-y-6">
                {messages.map((message) => (
                  <MessageBubble
                    key={message.id}
                    message={message}
                    loading={loading && message.content === ""}
                  />
                ))}
                <div ref={bottomRef} />
              </div>
            </div>
            <ChatComposer
              value={input}
              mode={mode}
              selected={Boolean(selected)}
              loading={loading}
              error={error}
              onChange={setInput}
              onSubmit={sendMessage}
            />
          </>
        )}
      </section>
    </div>
  );
}

function EmptyState({ mode }: { mode: ChatMode }) {
  return (
    <div className="mx-auto flex h-full max-w-lg flex-col items-center justify-center text-center">
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-primary/10 text-primary">
        <span className="text-xl">✦</span>
      </div>
      <h2 className="mt-5 text-xl font-semibold">
        {mode === "knowledge" ? "Ask your knowledge base" : "How can I help?"}
      </h2>
      <p className="mt-2 text-sm leading-6 text-muted-foreground">
        {mode === "knowledge"
          ? "Answers are grounded in your uploaded enterprise documents."
          : "Ask questions and get answers from your enterprise assistant."}
      </p>
    </div>
  );
}
