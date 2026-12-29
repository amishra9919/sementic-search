import psycopg
import hashlib
from chunks import chunk_text
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer
modal = SentenceTransformer("all-MiniLM-L6-v2")

DB_CONNECTION = ('host=localhost port=5432 dbname=sementic_search_2_local user=arpit password=postgres')

with open('../../data/sample_document.txt', 'r', encoding="utf-8") as file:
    text = file.read()
    content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    with psycopg.connect(DB_CONNECTION) as conn:
        register_vector(conn)
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO documents(title, source, content_hash)
                VALUES(%s, %s, %s)
                ON CONFLICT(content_hash) DO NOTHING
                RETURNING id;""", ('PostgreSQL Search Guide', 'sample_document.txt', content_hash))
            result = cursor.fetchone()
            
            if result is None:
                print("Skipping the existing document")
            
            chunks = chunk_text(text, chunk_size=50, overlap = 20)
            embeddings = modal.encode(chunks, batch_size=32)
            document_id = result[0]
            for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                cursor.execute("""
                    INSERT INTO chunks(document_id, chunk_index, content, embedding)
                    VALUES(%s, %s, %s, %s)""", (document_id, index, chunk, embedding))
            print("inserted :check:")
