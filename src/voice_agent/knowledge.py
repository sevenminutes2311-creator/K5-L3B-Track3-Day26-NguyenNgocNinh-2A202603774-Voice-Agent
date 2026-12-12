"""Knowledge base dạng Markdown + tìm kiếm từ khoá đơn giản (không cần embedding).

Định dạng file (xem knowledge/faq.md)::

    # Tiêu đề tuỳ ý (bỏ qua)

    ## Câu hỏi 1?
    Câu trả lời 1, có thể nhiều dòng.

    ## Câu hỏi 2?
    ...

Tìm kiếm chuẩn hoá tiếng Việt (bỏ dấu, chữ thường) và so khớp unigram + bigram âm tiết,
nên "do tre la gi" vẫn khớp với "Độ trễ là gì?". Đây là baseline: học viên có thể
thay bằng embedding/RAG trong bài nâng cao, miễn giữ nguyên interface ``search``.
"""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

# Âm tiết quá phổ biến, không mang nghĩa khi so khớp (đã bỏ dấu).
_STOPWORD_TEXT = (
    "la gi cua va co khong the nao nhu cho voi duoc mot cac nhung toi minh ban "
    "em anh chi a oi nhe ha vay thi ma de o tai sao bao nhieu hay lam ra"
)
STOPWORDS = frozenset(_STOPWORD_TEXT.split(" "))

QUESTION_WEIGHT = 1.0
ANSWER_WEIGHT = 0.6
# Câu hỏi nhắc tới một con số (27, 429…) mà mục không hề có số đó thì nhiều khả năng là
# hỏi chuyện khác ("lab day 27" ≠ mục về Day 26): nhân điểm với hệ số phạt này.
NUMBER_MISMATCH_PENALTY = 0.5
# LLM hay tự gắn tên domain vào query ("tiêu chí chấm điểm Lab Day 26"), làm mọi câu khớp
# mục có chữ "lab Day 26" trong heading (thấy khi hỏi bằng giọng). Bỏ cụm này khỏi query.
QUERY_NOISE_PHRASES = ("lab day 26",)


@dataclass(frozen=True)
class Entry:
    question: str
    answer: str


@dataclass(frozen=True)
class Hit:
    entry: Entry
    score: float

    def as_dict(self) -> dict[str, object]:
        return {
            "question": self.entry.question,
            "answer": self.entry.answer,
            "score": round(self.score, 3),
        }


class KnowledgeBaseError(ValueError):
    pass


def normalize(text: str) -> str:
    """Chữ thường, bỏ dấu tiếng Việt, chỉ giữ chữ/số/khoảng trắng."""
    text = text.lower().replace("đ", "d")
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def ngrams(text: str) -> set[str]:
    tokens = [t for t in normalize(text).split() if t not in STOPWORDS]
    grams = set(tokens)
    grams.update(f"{a} {b}" for a, b in zip(tokens, tokens[1:], strict=False))
    return grams


def clean_query(query: str) -> str:
    """Bỏ các cụm tên domain mà LLM tự gắn vào query (xem ``QUERY_NOISE_PHRASES``)."""
    text = f" {normalize(query)} "
    for phrase in QUERY_NOISE_PHRASES:
        text = text.replace(f" {phrase} ", " ")
    return text.strip()


def numbers(text: str) -> set[str]:
    """Các token toàn chữ số trong câu (đã chuẩn hoá), ví dụ "lỗi 429" -> {"429"}."""
    return {t for t in normalize(text).split() if t.isdigit()}


def parse_markdown(text: str) -> list[Entry]:
    entries: list[Entry] = []
    question: str | None = None
    body: list[str] = []

    def flush() -> None:
        if question is None:
            return
        answer = "\n".join(body).strip()
        if not answer:
            raise KnowledgeBaseError(f"Câu hỏi không có câu trả lời: {question!r}")
        entries.append(Entry(question=question, answer=answer))

    for line in text.splitlines():
        if line.startswith("## "):
            flush()
            question = line[3:].strip()
            body = []
            if not question:
                raise KnowledgeBaseError("Có heading '## ' rỗng")
        elif line.startswith("# ") or question is None:
            continue
        else:
            body.append(line)
    flush()
    return entries


class KnowledgeBase:
    def __init__(self, entries: list[Entry]):
        if not entries:
            raise KnowledgeBaseError("Knowledge base rỗng: cần ít nhất một mục '## Câu hỏi'")
        self.entries = entries
        self._index = [(e, ngrams(e.question), ngrams(e.answer)) for e in entries]
        self._numbers = [numbers(e.question) | numbers(e.answer) for e in entries]
        # IDF: n-gram xuất hiện ở ít mục thì quan trọng hơn. N-gram không có trong tài liệu
        # nhận trọng số cao nhất, nên câu hỏi ngoài phạm vi sẽ có điểm thấp.
        df: dict[str, int] = {}
        for _, q_grams, a_grams in self._index:
            for gram in q_grams | a_grams:
                df[gram] = df.get(gram, 0) + 1
        n = len(entries)
        self._idf = {g: math.log(1 + n / c) for g, c in df.items()}
        self._max_idf = math.log(1 + n)

    @classmethod
    def from_file(cls, path: Path) -> KnowledgeBase:
        return cls(parse_markdown(Path(path).read_text(encoding="utf-8")))

    def __len__(self) -> int:
        return len(self.entries)

    def search(self, query: str, top_k: int = 3, min_score: float = 0.0) -> list[Hit]:
        """Trả về tối đa ``top_k`` mục có điểm >= ``min_score``, điểm giảm dần.

        Điểm nằm trong [0, 1]: tổng trọng số IDF của n-gram câu hỏi khớp với mục
        (khớp ở heading tính nặng hơn khớp ở câu trả lời), chia cho tổng trọng số của
        mọi n-gram trong câu hỏi. Hoà điểm thì ưu tiên mục có heading cụ thể hơn.
        """
        query = clean_query(query)
        query_grams = ngrams(query)
        if not query_grams:
            return []
        weights = {g: self._idf.get(g, self._max_idf) for g in query_grams}
        denominator = sum(weights.values())
        query_numbers = numbers(query)
        ranked: list[tuple[float, float, Hit]] = []
        for (entry, q_grams, a_grams), entry_numbers in zip(
            self._index, self._numbers, strict=True
        ):
            total = 0.0
            for gram, weight in weights.items():
                if gram in q_grams:
                    total += QUESTION_WEIGHT * weight
                elif gram in a_grams:
                    total += ANSWER_WEIGHT * weight
            score = total / denominator
            if query_numbers - entry_numbers:
                score *= NUMBER_MISMATCH_PENALTY
            if score > 0 and score >= min_score:
                coverage = len(q_grams & query_grams) / len(q_grams) if q_grams else 0.0
                ranked.append((score, coverage, Hit(entry, score)))
        ranked.sort(key=lambda t: (t[0], t[1]), reverse=True)
        return [hit for _, _, hit in ranked[:top_k]]
