import { useState } from "react";

export default function ChatInput({ onSend, disabled }) {
  const [value, setValue] = useState("");

  function submit(event) {
    event.preventDefault();
    const question = value.trim();
    if (!question || disabled) return;
    setValue("");
    onSend(question);
  }

  return (
    <form className="input" onSubmit={submit}>
      <input
        value={value}
        onChange={(event) => setValue(event.target.value)}
        maxLength={500}
        placeholder="Ask your question…"
        aria-label="Your question"
      />
      <button type="submit" disabled={disabled || !value.trim()}>Send</button>
    </form>
  );
}
