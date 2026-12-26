import { API_URL } from "../services/api.js";

export default function SourceReferences({ sources }) {
  if (!sources?.length) return null;
  return (
    <div className="sources">
      <h3>Sources</h3>
      {sources.map((source, index) => (
        <details key={`${source.document}-${source.section}-${index}`}>
          <summary>
            <span className="number">{index + 1}</span>
            <span>
              <strong>{source.title}</strong>, {source.section}
              <small>{source.document}, page {source.page}</small>
            </span>
          </summary>
          <blockquote>{source.excerpt}</blockquote>
          <a href={`${API_URL}/documents/${source.document}#page=${source.page}`} target="_blank" rel="noreferrer">
            Open PDF at page {source.page}
          </a>
        </details>
      ))}
    </div>
  );
}
