CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    id BIGSERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    embedding vector(1536) NOT NULL,
    metadata JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS documents_metadata_player_name_idx
    ON documents ((metadata ->> 'player_name'));

CREATE INDEX IF NOT EXISTS documents_metadata_source_filename_idx
    ON documents ((metadata ->> 'source_filename'));
