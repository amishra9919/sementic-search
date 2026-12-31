import os
import psycopg
import hashlib
from pathlib import Path
from database import pool
from chunks import chunk_text
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')

def ingest_directory(directory):
    paths = Path(directory).glob("*.txt")
    for path in paths:
        ingest_document(path)

def ingest_document(path):
    with open(path, 'r', encoding="utf-8") as file:
        text = file.read()
        title = os.path.basename(path)
        source = str(path).replace("../../", "")
        chunk_texts = chunk_text(text, chunk_size=100, overlap=20)
        content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        embeddings = model.encode(chunk_texts, batch_size=32)

        with pool.connection() as conn:
            register_vector(conn)
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO documents_2(title, source, content_hash)
                    VALUES(%s, %s, %s)
                    ON CONFLICT(content_hash) DO NOTHING
                    RETURNING id;""", (title, source, content_hash))

                result = cursor.fetchone()
                document_id = result[0]
                if result is None:
                    print(
                        f"Skipping existing document: "
                        f"{path}"
                    )
                    return
                embeddings = model.encode(chunk_texts, batch_size=32)
                for chunk_index, (content, embeddings) in enumerate(zip(chunk_texts, embeddings)):
                    cursor.execute("""
                        INSERT INTO chunks_2(document_id, chunk_index, content, embedding)
                        VALUES(%s, %s, %s, %s);""", (document_id, chunk_index, content, embeddings))

            print(
            f"Inserted into document {document_id} "
            f"With {len(content)} chunks")
                

ingest_directory('../../evaluation/corpus')

