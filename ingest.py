import pathlib, re
import psycopg
from pgvector.psycopg import register_vector
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from pathlib import Path

load_dotenv(Path(__file__).parent / ".env")


VAULT = pathlib.Path("/home/user/Documents/Obsidian Vault")
DSN = os.environ["DATABASE_URL"]
THRESHOLD = 65


def clean_text(text):
    return re.sub(r'[\W_]+', ' ', re.sub(r'(?s)\[\[.*?\]\]', ' ', text)).strip()

def chunk_garbage(chunk, N):  
    return len(clean_text(chunk)) < N


def chunk_md(text, max_chars=1000):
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

if __name__ == '__main__':
    model = SentenceTransformer("intfloat/multilingual-e5-small")  
    with psycopg.connect(DSN) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(conn)
        conn.execute("DROP TABLE IF EXISTS chunks")
        conn.execute("""
            CREATE TABLE chunks (
                id serial PRIMARY KEY,
                source text,
                content text,
                embedding vector(384)
            )""")

        for f in VAULT.rglob("*.md"):
            chunks = chunk_md(f.read_text(encoding="utf-8"))
            clean_chunks = []
            for c in chunks:
                if not chunk_garbage(c, THRESHOLD):
                    clean_chunks.append(c)
            if not clean_chunks:
                continue
            embs = model.encode(["passage: " + c for c in clean_chunks], normalize_embeddings=True)
            for c, e in zip(clean_chunks, embs):
                conn.execute(
                    "INSERT INTO chunks (source, content, embedding) VALUES (%s, %s, %s)",
                    (str(f.relative_to(VAULT)), c, e),
                )
            print(f"{f.name}: {len(clean_chunks)} чанков")