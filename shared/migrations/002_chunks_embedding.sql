-- Shared contract #5 (chunks), owned by the docgen track. Embedding model: BAAI/bge-small-en-v1.5 via fastembed
-- (local, free), 384 dimensions, cosine distance. Changing the model means a new migration and a re-embed.
ALTER TABLE chunks ALTER COLUMN embedding TYPE vector(384);
-- Heading path of the section the chunk came from, e.g. 'Maintenance > Intervals', for citations.
ALTER TABLE chunks ADD COLUMN section text NOT NULL DEFAULT '';
CREATE INDEX chunks_embedding ON chunks USING hnsw (embedding vector_cosine_ops);
