"""Split document text into chunks, embed them, and store them in `chunks` (shared contract #5, chunk part).

- Markdown is split at headings; each chunk keeps its heading path (`section`) for citations. Long sections are
  split at paragraph boundaries (tables stay whole where they fit).
- Each chunk is linked to its document (`doc_id`) and to every node it covers: the document's `describes` targets
  plus any node whose local id (equipment number, tag name) appears in the chunk text.
- Embeddings: `BAAI/bge-small-en-v1.5` through fastembed (local, 384 dimensions, cosine). Tests pass their own
  embedder of the same dimension.
"""
from __future__ import annotations

import hashlib
import math
import os
import re
from dataclasses import dataclass, field
from typing import Protocol, Sequence

import psycopg

from shared.env import ROOT

DIM = 384
MODEL = "BAAI/bge-small-en-v1.5"
MAX_CHARS = 1500


# ---------------------------------------------------------------- splitting

@dataclass
class Chunk:
    seq: int
    section: str
    text: str
    node_ids: list[str] = field(default_factory=list)


_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def _blocks(lines: list[str]) -> list[str]:
    """Paragraphs and tables, separated by blank lines."""
    out, cur = [], []
    for ln in lines:
        if ln.strip():
            cur.append(ln)
        elif cur:
            out.append("\n".join(cur))
            cur = []
    if cur:
        out.append("\n".join(cur))
    return out


def _pack(blocks: list[str], max_chars: int) -> list[str]:
    out, cur = [], ""
    for b in blocks:
        if cur and len(cur) + len(b) + 2 > max_chars:
            out.append(cur)
            cur = ""
        while len(b) > max_chars:                     # one oversized block: split at line breaks
            cut = b.rfind("\n", 0, max_chars)
            cut = cut if cut > 0 else max_chars
            out.append(b[:cut])
            b = b[cut:].lstrip("\n")
        cur = f"{cur}\n\n{b}" if cur else b
    if cur:
        out.append(cur)
    return out


def split_markdown(text: str, max_chars: int = MAX_CHARS) -> list[tuple[str, str]]:
    """[(section path, text)]. The level-1 title is not part of section paths."""
    path: list[tuple[int, str]] = []
    sections: list[tuple[str, list[str]]] = [("", [])]
    for ln in text.splitlines():
        m = _HEADING.match(ln)
        if m:
            level, title = len(m[1]), m[2].strip()
            path = [(lv, t) for lv, t in path if lv < level]
            if level > 1:
                path.append((level, title))
            sections.append((" > ".join(t for _, t in path), []))
        else:
            sections[-1][1].append(ln)
    out = []
    for name, lines in sections:
        for piece in _pack(_blocks(lines), max_chars):
            out.append((name, piece))
    return out


def find_mentions(text: str, mentions: dict[str, str]) -> list[str]:
    """Node ids whose token (e.g. 'P-101', 'TI-100', 'FIC-100.PV') appears in the text as a whole token."""
    found = []
    for token, node_id in mentions.items():
        if re.search(rf"(?<![A-Za-z0-9-]){re.escape(token)}(?![A-Za-z0-9-]|\.[A-Za-z])", text):
            found.append(node_id)
    return sorted(set(found))


def make_chunks(text: str, describes: Sequence[str], mentions: dict[str, str],
                max_chars: int = MAX_CHARS) -> list[Chunk]:
    return [Chunk(i, sec, body, sorted(set(describes) | set(find_mentions(body, mentions))))
            for i, (sec, body) in enumerate(split_markdown(text, max_chars))]


# ---------------------------------------------------------------- embedding

class Embedder(Protocol):
    dim: int

    def embed_passages(self, texts: Sequence[str]) -> list[list[float]]: ...
    def embed_query(self, text: str) -> list[float]: ...


class FastEmbedder:
    """The production embedder. The model is downloaded on first use to `PLANTMIND_MODEL_CACHE` (default var/models)."""
    dim = DIM

    def __init__(self, model: str = MODEL):
        from fastembed import TextEmbedding
        cache = os.environ.get("PLANTMIND_MODEL_CACHE", str(ROOT / "var" / "models"))
        self._m = TextEmbedding(model, cache_dir=cache)

    def embed_passages(self, texts: Sequence[str]) -> list[list[float]]:
        return [v.tolist() for v in self._m.passage_embed(list(texts))]

    def embed_query(self, text: str) -> list[float]:
        return next(iter(self._m.query_embed(text))).tolist()


class HashEmbedder:
    """Deterministic bag-of-words embedder for tests: no model, no network."""
    dim = DIM

    def _vec(self, text: str) -> list[float]:
        v = [0.0] * DIM
        for w in re.findall(r"[a-z0-9]+(?:-[0-9]+)?", text.lower()):
            h = int(hashlib.md5(w.encode()).hexdigest(), 16)
            v[h % DIM] += 1.0 if (h >> 8) % 2 else -1.0
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / n for x in v]

    def embed_passages(self, texts: Sequence[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vec(text)


_default: Embedder | None = None


def default_embedder() -> Embedder:
    global _default
    if _default is None:
        _default = FastEmbedder()
    return _default


def to_vector(v: Sequence[float]) -> str:
    return "[" + ",".join(f"{x:.6f}" for x in v) + "]"


def embedding_text(title: str, chunk: Chunk) -> str:
    """What is embedded: title and section give the chunk its context."""
    head = f"{title} | {chunk.section}" if chunk.section else title
    return f"{head}\n{chunk.text}"


# ---------------------------------------------------------------- database

def replace_chunks(conn: psycopg.Connection, doc_id: str, title: str, chunks: list[Chunk],
                   embedder: Embedder | None = None) -> int:
    """Replace a document's chunks. The document node must exist (chunks reference it)."""
    embedder = embedder or default_embedder()
    if embedder.dim != DIM:
        raise ValueError(f"embedder dimension {embedder.dim} != {DIM}")
    vecs = embedder.embed_passages([embedding_text(title, c) for c in chunks]) if chunks else []
    with conn.transaction():
        conn.execute("DELETE FROM chunks WHERE doc_id = %s", (doc_id,))
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO chunks (doc_id, seq, section, text, node_ids, embedding) VALUES (%s, %s, %s, %s, %s, %s)",
                [(doc_id, c.seq, c.section, c.text, c.node_ids, to_vector(v)) for c, v in zip(chunks, vecs)])
    return len(chunks)
