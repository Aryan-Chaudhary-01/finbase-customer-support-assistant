export default function ErrorMessage({ text }) {
  return text ? <div className="error" role="alert">{text}</div> : null;
}
