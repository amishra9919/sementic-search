import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer
from database import pool
query = ' textual information. Documents can be transformed into searchable representations and indexes can improve the per'

model = SentenceTransformer('all-MiniLM-L6-v2')
query_embedding = model.encode(query)

with pool.connection() as conn:
    register_vector(conn)
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT id, document_id, chunk_index, content, embedding<=>%s as rank FROM chunks
            WHERE embedding IS NOT NULL
            ORDER BY rank;""", (query_embedding, ))

        result = cursor.fetchall()

        for i in result:
            print(i)
