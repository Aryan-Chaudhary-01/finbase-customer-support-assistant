"""In-memory conversation history. It only helps read a follow-up; it is never a source of facts."""
import re
from collections import OrderedDict

MAX_SESSIONS = 500

_sessions: "OrderedDict[str, str]" = OrderedDict()      # conversation id -> last standalone question

_OPENERS = re.compile(r"^\s*(and|also|then|so|but|what about|how about|what if|same for)\b", re.I)
_PRONOUNS = re.compile(r"\b(it|its|that|this|those|these|them|they|same|one)\b", re.I)
_TOPICS = re.compile(r"\b(fd|fixed deposit|sip|gold|upi|card|loan|account|kyc|atm|fraud|neft|imps|"
                     r"rtgs|emi|tds|refund|payment|interest)\b", re.I)


def is_follow_up(question: str) -> bool:
    if _OPENERS.search(question):
        return True
    if _TOPICS.search(question):
        return False
    return bool(_PRONOUNS.search(question)) or len(question.split()) <= 3


def last_question(conversation_id: str) -> str | None:
    return _sessions.get(conversation_id)


def remember(conversation_id: str, question: str) -> None:
    _sessions[conversation_id] = question[-400:]
    _sessions.move_to_end(conversation_id)
    while len(_sessions) > MAX_SESSIONS:
        _sessions.popitem(last=False)


def reset(conversation_id: str) -> None:
    _sessions.pop(conversation_id, None)
