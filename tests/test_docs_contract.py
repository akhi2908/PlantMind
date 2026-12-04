"""Chunk table contract: fixed embedding dimension, section column, cosine index."""
import pytest

from shared.provenance import from_pack
from shared.schema import Node, NodeType

pytestmark = pytest.mark.db


def test_chunks_take_384_dim_embeddings(conn):
    from knowledge.graph import PostgresGraph
    PostgresGraph(conn).upsert_node(Node(id="doc:X-1@A", type=NodeType.DOCUMENT, provenance=from_pack("t"),
                                         props={"doc_type": "manual", "title": "t", "uri": "a/b.md"}))
    conn.execute("INSERT INTO chunks (doc_id, seq, text, section, embedding) VALUES ('doc:X-1@A', 0, 'x', 'S', %s)",
                 ("[" + ",".join(["0.1"] * 384) + "]",))
    with pytest.raises(Exception):
        conn.execute("INSERT INTO chunks (doc_id, seq, text, embedding) VALUES ('doc:X-1@A', 1, 'y', '[1,2,3]')")
