"""Document-aware chunking: by section, by FAQ entry, with duplicate templates collapsed."""
import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app import config
from app.services.document_loader import Line, load_pdf

SECTION = re.compile(r"^Section (\d+(?:\.\d+)?): (.+)$")
SUBSECTION = re.compile(r"^(\d+\.\d+) ([A-Z][^.]{3,80})$")
FAQ_START = re.compile(r"^Q(\d{3}): ")
FAQ_CASE = re.compile(r"\s*\([^()]*?(?:case|query|inquiry)\s*\d+\)", re.I)
FAQ_REFERENCE = re.compile(r"\[Reference[^\]]*?Clause ([A-Z\-0-9]+)\]\.?")


@dataclass
class Chunk:
    text: str
    source: str
    page: int
    section: str
    category: str
    kind: str = "policy"          # policy | faq
    faq_question: str = ""
    faq_answer: str = ""
    extra: dict = field(default_factory=dict)

    @property
    def id(self) -> str:
        raw = f"{self.source}|{self.page}|{self.section}|{self.text}"
        return hashlib.sha1(raw.encode()).hexdigest()[:16]

    def embedding_text(self) -> str:
        label = config.DOCUMENTS[self.source][1]
        if self.kind == "faq":
            return f"{label}. {self.faq_question} {self.faq_answer}"
        return f"{label}. {self.section}\n{self.text}"

    def metadata(self) -> dict:
        return {
            "source": self.source, "page": self.page, "section": self.section,
            "category": self.category, "kind": self.kind,
            "faq_question": self.faq_question, "faq_answer": self.faq_answer,
        }


def _split_blocks(lines: list[Line], is_start) -> list[list[Line]]:
    blocks: list[list[Line]] = []
    for line in lines:
        if is_start(line) or not blocks:
            blocks.append([])
        blocks[-1].append(line)
    return blocks


def _join(lines: list[Line]) -> str:
    """Re-join sentences wrapped by the PDF layout while keeping bullets and table rows apart."""
    out: list[str] = []
    previous_table = False
    for line in lines:
        starts_new = (line.is_table or previous_table or not out
                      or re.match(r"^(•|\d+\. |\d+\.\d+ |Section )", line.text)
                      or out[-1].endswith((".", ":")))
        if starts_new:
            out.append(line.text)
        else:
            out[-1] += " " + line.text
        previous_table = line.is_table
    return "\n".join(out)


def _template_key(body: str) -> str:
    """Blank out section numbers and record codes so copied templates compare equal.
    Amounts, limits and durations are left untouched."""
    key = re.sub(r"\b(Clause|Rule|Guideline|Protocol|Standard) \d+\.\d+", r"\1 #", body)
    key = re.sub(r"\b([A-Z]{2,}(?:-[A-Z]{2,})*)-\d{3,5}\b", r"\1-#", key)
    return key


def _number_list(numbers: list[str]) -> str:
    return numbers[0] if len(numbers) == 1 else f"{numbers[0]}–{numbers[-1]}"


def chunk_document(path: Path) -> list[Chunk]:
    source = path.name
    category = config.DOCUMENTS[source][0]
    lines = load_pdf(path)

    faq_at = next((i for i, l in enumerate(lines) if FAQ_START.match(l.text)), len(lines))
    policy, faqs = lines[:faq_at], lines[faq_at:]
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP,
        separators=["\n", ". ", " ", ""],
    )

    # 1. Policy sections. Title page and table of contents come before "Section 1".
    start = next((i for i, l in enumerate(policy) if SECTION.match(l.text)), 0)
    templates: dict[str, dict] = {}
    for block in _split_blocks(policy[start:], lambda l: SECTION.match(l.text) or SUBSECTION.match(l.text)):
        head = block[0].text
        match = SECTION.match(head) or SUBSECTION.match(head)
        if not match:
            continue
        number, title = match.group(1), re.sub(r"\s+\d+$", "", match.group(2))
        body = _join(block[1:])
        if len(body) < 40:            # empty parent heading or FAQ directory title
            continue
        key = _template_key(f"{title}\n{body}")
        entry = templates.setdefault(key, {"numbers": [], "title": title, "body": body,
                                           "page": block[0].page, "lines": block[1:]})
        entry["numbers"].append(number)

    chunks: list[Chunk] = []
    for entry in templates.values():
        label = "Section" if len(entry["numbers"]) == 1 else "Sections"
        section = f"{label} {_number_list(entry['numbers'])} – {entry['title']}"
        for part in splitter.split_text(entry["body"]):
            probe = part.split("\n")[0][:30]
            page = next((l.page for l in entry["lines"] if probe in l.text or l.text[:30] in probe),
                        entry["page"])
            chunks.append(Chunk(part, source, page, section, category))

    # 2. FAQs: one chunk per unique question+answer. Trailing bullets are operational metadata.
    unique: dict[str, Chunk] = {}
    notes: dict[str, int] = {}
    for block in _split_blocks(faqs, lambda l: FAQ_START.match(l.text)):
        bullet_at = next((i for i, l in enumerate(block) if l.text.startswith("•")), len(block))
        head = " ".join(l.text for l in block[:bullet_at])
        number = FAQ_START.match(head).group(1)
        head = FAQ_CASE.sub("", FAQ_START.sub("", head))
        clause = FAQ_REFERENCE.search(head)
        head = FAQ_REFERENCE.sub("", head).strip()
        question, _, answer = head.partition("? ")
        question, answer = question.strip() + "?", answer.strip()
        for line in block[bullet_at:]:
            if line.text.startswith("•"):
                notes[line.text] = notes.get(line.text, 0) + 1
        key = f"{question}|{answer}"
        if key in unique:
            unique[key].extra["repeats"] += 1
            continue
        section = f"FAQ Q{number}" + (f" ({clause.group(1)})" if clause else "")
        unique[key] = Chunk(f"Q: {question}\nA: {answer}", source, block[0].page, section,
                            category, "faq", question, answer, {"repeats": 1})
    chunks.extend(unique.values())

    # 3. Bullets repeated under most FAQs carry real rules (e.g. a 30-day dispute window).
    common = [text for text, count in notes.items() if count >= 50]
    if common and faqs:
        chunks.append(Chunk("\n".join(common), source, faqs[0].page,
                            "FAQ Directory – common notes", category))
    return chunks


def chunk_corpus() -> list[Chunk]:
    chunks = [c for name in config.DOCUMENTS for c in chunk_document(config.DATA_DIR / name)]
    return list({c.id: c for c in chunks}.values())
