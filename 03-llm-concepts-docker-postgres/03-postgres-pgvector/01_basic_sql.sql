-- 01_basic_sql.sql
-- A refresher of the SQL you'll use constantly. Run against Postgres.
-- With Docker:  docker exec -it pgvec psql -U postgres
-- then paste these statements (or run the whole file).

-- ---------------------------------------------------------------------------
-- CREATE TABLE: define a table with typed columns.
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS messages;
CREATE TABLE messages (
    id          SERIAL PRIMARY KEY,            -- auto-incrementing id
    role        TEXT NOT NULL,                 -- 'user' | 'assistant' | ...
    content     TEXT NOT NULL,
    token_count INTEGER DEFAULT 0,
    created_at  TIMESTAMPTZ DEFAULT now()
);

-- ---------------------------------------------------------------------------
-- INSERT: add rows.
-- ---------------------------------------------------------------------------
INSERT INTO messages (role, content, token_count) VALUES
    ('user',      'What is an embedding?',            5),
    ('assistant', 'A vector representation of text.',  7),
    ('user',      'How does attention work?',          6),
    ('assistant', 'It weighs relationships between tokens.', 8);

-- ---------------------------------------------------------------------------
-- SELECT with WHERE / ORDER BY / LIMIT.
-- ---------------------------------------------------------------------------
SELECT id, role, content
FROM messages
WHERE role = 'user'
ORDER BY created_at DESC
LIMIT 10;

-- Aggregations:
SELECT role, COUNT(*) AS n, AVG(token_count) AS avg_tokens
FROM messages
GROUP BY role;

-- ---------------------------------------------------------------------------
-- UPDATE and DELETE.
-- ---------------------------------------------------------------------------
UPDATE messages SET token_count = 6 WHERE content = 'What is an embedding?';
DELETE FROM messages WHERE role = 'assistant' AND token_count > 100;  -- deletes nothing here

-- ---------------------------------------------------------------------------
-- JOIN: relate two tables. Create a second table and join it.
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS conversations;
CREATE TABLE conversations (
    id    SERIAL PRIMARY KEY,
    title TEXT NOT NULL
);
INSERT INTO conversations (title) VALUES ('Intro to embeddings');

-- Add a foreign key column to messages (illustrative):
ALTER TABLE messages ADD COLUMN conversation_id INTEGER REFERENCES conversations(id);
UPDATE messages SET conversation_id = 1;

SELECT c.title, m.role, m.content
FROM messages m
JOIN conversations c ON c.id = m.conversation_id
ORDER BY m.id;
