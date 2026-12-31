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
            SELECT c.id, c.document_id, c.content, embedding<=>%s as distance FROM chunks_2 as c
            WHERE c.embedding IS NOT NULL
            ORDER BY distance;""", (query_embedding, ))

        result = cursor.fetchall()

        for i in result:
            print(i)
