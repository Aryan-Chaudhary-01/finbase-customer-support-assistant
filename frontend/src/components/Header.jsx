export default function Header({ onReset, canReset }) {
  return (
    <header className="header">
      <div className="logo" aria-hidden="true">F</div>
      <div>
        <h1>FinBase Support</h1>
        <p>Answers from FinBase policy documents, with sources</p>
      </div>
      <button className="ghost" onClick={onReset} disabled={!canReset}>New chat</button>
    </header>
  );
}
