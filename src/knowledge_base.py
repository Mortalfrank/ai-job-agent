from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DocumentChunk:
    source: str
    chunk_id: int
    text: str


def _tokenize(text: str) -> list[str]:
    english_tokens = re.findall(r"[A-Za-z0-9_+#.]+", text.lower())
    cjk_blocks = re.findall(r"[\u4e00-\u9fff]+", text)
    cjk_tokens: list[str] = []

    for block in cjk_blocks:
        cjk_tokens.extend(list(block))
        if len(block) >= 2:
            cjk_tokens.extend(block[i : i + 2] for i in range(len(block) - 1))

    return english_tokens + cjk_tokens


def embed_text(text: str, dim: int = 768) -> list[float]:
    vector = [0.0] * dim
    for token in _tokenize(text):
        digest = hashlib.md5(token.encode("utf-8")).hexdigest()
        index = int(digest[:8], 16) % dim
        sign = 1.0 if int(digest[8:10], 16) % 2 == 0 else -1.0
        vector[index] += sign

    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0:
        return vector
    return [value / norm for value in vector]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    return sum(a * b for a, b in zip(left, right))


def chunk_text(text: str, max_chars: int = 900, overlap: int = 160) -> list[str]:
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    chunks: list[str] = []
    current = ""

    for paragraph in paragraphs:
        candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
        if len(candidate) <= max_chars:
            current = candidate
            continue

        if current:
            chunks.append(current)
        current = paragraph

        while len(current) > max_chars:
            chunks.append(current[:max_chars])
            current = current[max_chars - overlap :]

    if current:
        chunks.append(current)
    return chunks


class KnowledgeBase:
    def __init__(self, chunks: list[DocumentChunk]):
        self.chunks = chunks
        self.vectors = [embed_text(chunk.text) for chunk in chunks]

    @classmethod
    def from_directory(cls, data_dir: str | Path) -> "KnowledgeBase":
        root = Path(data_dir)
        chunks: list[DocumentChunk] = []
        for path in sorted(root.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for index, chunk in enumerate(chunk_text(text)):
                chunks.append(DocumentChunk(source=path.name, chunk_id=index + 1, text=chunk))
        return cls(chunks)

    def search(self, query: str, top_k: int = 5) -> list[tuple[DocumentChunk, float]]:
        query_vector = embed_text(query)
        scored = [
            (chunk, cosine_similarity(query_vector, vector))
            for chunk, vector in zip(self.chunks, self.vectors)
        ]
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]


def format_evidence(results: list[tuple[DocumentChunk, float]]) -> str:
    lines: list[str] = []
    for chunk, score in results:
        lines.append(f"[{chunk.source}#{chunk.chunk_id} | score={score:.3f}]\n{chunk.text}")
    return "\n\n---\n\n".join(lines)

