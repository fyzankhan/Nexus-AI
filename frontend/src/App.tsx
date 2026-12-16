import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Layout } from "./components/layout";
import { Overview } from "./pages/overview";
import { Placeholder } from "./pages/placeholder";
import { Chat } from "./pages/chat";
import { Documents } from "./pages/documents";
import "./index.css";
export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Overview />} />
          <Route path="/chat" element={<Chat />} />
          <Route path="/documents" element={<Documents />} />
          <Route
            path="/agents"
            element={
              <Placeholder
                title="Agents"
                description="Create focused assistants for repeatable workflows here."
              />
            }
          />
          <Route
            path="/evaluation"
            element={
              <Placeholder
                title="Evaluation"
                description="Track quality, feedback, and evaluation runs here."
              />
            }
          />
          <Route
            path="/settings"
            element={
              <Placeholder
                title="Settings"
                description="Manage workspace preferences and access controls here."
              />
            }
          />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
