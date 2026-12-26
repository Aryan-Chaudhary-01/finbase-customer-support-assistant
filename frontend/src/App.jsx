import { useState } from "react";
import ChatInput from "./components/ChatInput.jsx";
import ChatWindow from "./components/ChatWindow.jsx";
import ErrorMessage from "./components/ErrorMessage.jsx";
import Header from "./components/Header.jsx";
import SuggestedQuestions from "./components/SuggestedQuestions.jsx";
import { askQuestion, resetConversation } from "./services/api.js";

const newId = () => `web-${Math.random().toString(36).slice(2)}${Date.now().toString(36)}`;

export default function App() {
  const [conversationId, setConversationId] = useState(newId);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function send(question) {
    setError("");
    setLoading(true);
    setMessages((current) => [...current, { role: "user", text: question }]);
    try {
      const reply = await askQuestion(question, conversationId);
      setMessages((current) => [
        ...current,
        { role: "assistant", text: reply.answer, sources: reply.sources, grounded: reply.grounded },
      ]);
    } catch (problem) {
      setError(problem.name === "Error" ? problem.message : "Could not reach the assistant. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  function reset() {
    resetConversation(conversationId);
    setConversationId(newId());
    setMessages([]);
    setError("");
  }

  return (
    <div className="app">
      <Header onReset={reset} canReset={messages.length > 0 && !loading} />
      <main>
        {messages.length === 0 ? (
          <SuggestedQuestions onPick={send} />
        ) : (
          <ChatWindow messages={messages} loading={loading} />
        )}
      </main>
      <ErrorMessage text={error} />
      <ChatInput onSend={send} disabled={loading} />
    </div>
  );
}
