// Empty base = same origin. Set VITE_API_URL when the frontend is hosted separately.
export const API_URL = import.meta.env.VITE_API_URL || "";

export async function askQuestion(question, conversationId) {
  const response = await fetch(`${API_URL}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, conversation_id: conversationId }),
    signal: AbortSignal.timeout(90000),
  });
  if (!response.ok) {
    throw new Error(
      response.status === 422
        ? "Please enter a question of up to 500 characters."
        : "The assistant is unavailable right now. Please try again."
    );
  }
  return response.json();
}

export function resetConversation(conversationId) {
  return fetch(`${API_URL}/api/chat/${conversationId}`, { method: "DELETE" }).catch(() => {});
}
