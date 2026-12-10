import sys
import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer


model = SentenceTransformer("intfloat/multilingual-e5-base")  


input_text = sys.argv[1]




def emb(input_text):
    return model.encode("query: " + input_text, normalize_embeddings=True)


with psycopg.connect(DSN) as conn:
    register_vector(conn)
    with conn.cursor() as cursor:
        cursor.execute("SELECT source, content, 1-(embedding <=> %s) AS score FROM chunks ORDER BY embedding <=> %s LIMIT 5;", (emb(input_text),), (emb(input_text),))
        a = cursor.fetchall()
        print(a)
