import sys
import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer


model = SentenceTransformer("intfloat/multilingual-e5-base")  


def emb(input_text):
    return model.encode("query: " + input_text, normalize_embeddings=True)

def search(query, k = 5):
    embeding = emb(query)
    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1-(embedding <=> %s) AS score, source, content FROM chunks ORDER BY embedding <=> %s LIMIT %s;", (embeding, embeding, k))
            result = cursor.fetchall()

    return result


if __name__ == "__main__":
    input_text = sys.argv[1]
    rows = search(input_text, 3)
    for score, source, content in rows:
        print(f"[{score:.3f}] {source}")
        print(content[:300].replace("\n", " "))
        print()