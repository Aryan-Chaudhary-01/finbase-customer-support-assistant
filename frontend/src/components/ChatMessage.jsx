import SourceReferences from "./SourceReferences.jsx";

export default function ChatMessage({ message }) {
  if (message.role === "user") return <div className="message user">{message.text}</div>;
  return (
    <div className={`message assistant${message.grounded ? "" : " unanswered"}`}>
      {!message.grounded && <span className="badge">Not in knowledge base</span>}
      <p>{message.text}</p>
      <SourceReferences sources={message.sources} />
    </div>
  );
}
