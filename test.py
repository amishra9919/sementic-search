import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

modal = SentenceTransformer('all-MiniLM-L6-v2')
query = 'Dogs are popular'
query_embedding = modal.encode(query)

with psycopg.connect('host=localhost port=5432 dbname=sementic_search user=arpit') as conn:
    register_vector(conn)
    with conn.cursor() as cursor:
        cursor.execute("""SELECT id, content, embedding<=>%s AS score FROM dummy
            WHERE embedding IS NOT NULL
            ORDER BY score;""", (query_embedding, ))
        row = cursor.fetchall()
        print(row)
