"""Chunking and mention linking (no database, no model)."""
from knowledge.chunking import DIM, HashEmbedder, find_mentions, make_chunks, split_markdown

DOC = """# Title of the document

| Number | Rev |
|---|---|
| X-1 | A |

## 1. Scope
Covers P-101 and its seal.

## 2. Maintenance
### 2.1 Intervals
| Task | Interval |
|---|---|
| Bearing inspection | 16,000 h |

### 2.2 Practice
Check TI-100 and FIC-100.PV. Not TI-1000 or TI-10.
"""


def test_split_keeps_heading_paths():
    secs = [s for s, _ in split_markdown(DOC)]
    assert secs == ["", "1. Scope", "2. Maintenance > 2.1 Intervals", "2. Maintenance > 2.2 Practice"]
    body = dict(split_markdown(DOC))
    assert "16,000 h" in body["2. Maintenance > 2.1 Intervals"]


def test_long_sections_split_at_paragraphs():
    text = "## A\n\n" + "\n\n".join(f"paragraph {i} " + "x" * 300 for i in range(10))
    parts = split_markdown(text, max_chars=1000)
    assert len(parts) >= 3 and all(len(t) <= 1000 for _, t in parts)
    assert {s for s, _ in parts} == {"A"}


def test_mentions_match_whole_tokens_only():
    m = {"TI-100": "tag:X:TI-100", "FIC-100.PV": "tag:X:FIC-100.PV", "FIC-100.SP": "tag:X:FIC-100.SP",
         "P-101": "eq:X:P-101", "TI-10": "tag:X:TI-10"}
    text = "Check TI-100 and FIC-100.PV. Not TI-1000. P-101."
    assert find_mentions(text, m) == ["eq:X:P-101", "tag:X:FIC-100.PV", "tag:X:TI-100"]


def test_chunks_link_describes_and_mentions():
    chunks = make_chunks(DOC, ["eq:X:P-101"], {"TI-100": "tag:X:TI-100"})
    assert all("eq:X:P-101" in c.node_ids for c in chunks)
    practice = next(c for c in chunks if c.section.endswith("Practice"))
    assert "tag:X:TI-100" in practice.node_ids
    assert [c.seq for c in chunks] == list(range(len(chunks)))


def test_hash_embedder_dimension_and_similarity():
    e = HashEmbedder()
    a, b, c = e.embed_passages(["bearing temperature rising", "bearing temperature rises", "catalyst bed"])
    assert len(a) == DIM
    dot = lambda x, y: sum(p * q for p, q in zip(x, y))
    assert dot(a, b) > dot(a, c)
