import { useEffect, useRef } from "react";
import ChatMessage from "./ChatMessage.jsx";
import LoadingIndicator from "./LoadingIndicator.jsx";

export default function ChatWindow({ messages, loading }) {
  const last = useRef(null);
  // Show the start of the newest answer, not the bottom of its source list.
  useEffect(() => {
    last.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [messages, loading]);
  return (
    <div className="messages" aria-live="polite">
      {messages.map((message, index) => (
        <div className="row" key={index} ref={index === messages.length - 1 ? last : null}>
          <ChatMessage message={message} />
        </div>
      ))}
      {loading && <LoadingIndicator />}
    </div>
  );
}
