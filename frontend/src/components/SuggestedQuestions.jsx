const SUGGESTIONS = [
  ["Fixed Deposits", "What is the interest rate for a 1-year fixed deposit?"],
  ["Payments & UPI", "How long does UPI auto-reversal take?"],
  ["Credit Cards", "What are the annual fees for the Luxe card?"],
  ["Savings", "What is the savings account interest rate?"],
  ["Personal Loans", "What is the foreclosure charge for a personal loan?"],
  ["KYC & Security", "What documents are accepted for KYC?"],
];

export default function SuggestedQuestions({ onPick }) {
  return (
    <section className="welcome">
      <h2>How can we help you?</h2>
      <p>Ask about FinBase products, charges and policies.</p>
      <div className="suggestions">
        {SUGGESTIONS.map(([topic, question]) => (
          <button key={topic} onClick={() => onPick(question)}>
            <strong>{topic}</strong>
            <span>{question}</span>
          </button>
        ))}
      </div>
    </section>
  );
}
