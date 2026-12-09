import pathlib, re
import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

VAULT = pathlib.Path("/home/user/Documents/Obsidian Vault")
DSN = "postgresql://user:password@localhost:5432/vectordb"

model = SentenceTransformer("intfloat/multilingual-e5-base")  # размерность 1024

def chunk_md(text, max_chars=1500):
    """Режем по заголовкам, длинные куски делим по переносам строк."""
    chunks = []
    for part in re.split(r"\n(?=#{1,3} )", text):
        part = part.strip()
        while len(part) > max_chars:
            cut = part.rfind("\n", 0, max_chars)
            if cut < max_chars // 2:
                cut = max_chars
            chunks.append(part[:cut].strip())
            part = part[cut:].strip()
        if part:
            chunks.append(part)
    return chunks

with psycopg.connect(DSN, autocommit=True) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    conn.execute("DROP TABLE IF EXISTS chunks")
    conn.execute("""
        CREATE TABLE chunks (
            id serial PRIMARY KEY,
            source text,
            content text,
            embedding vector(768)
        )""")

    for f in VAULT.rglob("*.md"):
        chunks = chunk_md(f.read_text(encoding="utf-8"))
        if not chunks:
            continue
        embs = model.encode(chunks, normalize_embeddings=True)
        for c, e in zip(chunks, embs):
            conn.execute(
                "INSERT INTO chunks (source, content, embedding) VALUES (%s, %s, %s)",
                (str(f.relative_to(VAULT)), c, e),
            )
        print(f"{f.name}: {len(chunks)} чанков")