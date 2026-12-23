#Creating embedding and storing in table 

import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

with psycopg.connect("dbname=sementic_search user=arpit") as conn:
    register_vector(conn) 
    ##we cannot send embedding to the db without register 
    ##It configures your Python Psycopg connection to understand PostgreSQL's VECTOR data type

    with conn.cursor() as cursor:
        cursor.execute("""SELECT id, content from documents;""")
        rows = cursor.fetchall()
        for doc_id, content in rows:
            embedding = model.encode(content)
            cursor.execute("""UPDATE documents
                                SET embedding = %s 
                                WHERE id = %s""",
                                (embedding, doc_id))
    """For the first document, conceptually:
            embedding → first %s
            doc_id    → second %s

            So PostgreSQL effectively performs:

            UPDATE documents
            SET embedding = <384-dimensional embedding>
            WHERE id = 1;

            Then the loop repeats for document 2.
    """
#-----------------------------------------------------------------------------
#match the query => vector search
model = SentenceTransformer('all-MiniLM-L6-v2')

query = 'database'
query_embedding = model.encode(query)

with psycopg.connect('dbname=sementic_search user=arpit') as conn:
    register_vector(conn)
    with conn.cursor() as cursor:
        cursor.execute("""
                    SELECT id, content, embedding <=> %s AS distance FROM documents
                    WHERE embedding IS NOT NULL
                    ORDER BY embedding<=>%s;""", (query_embedding, query_embedding))
        res = cursor.fetchall()

for row in res:
    print(row)


#------------------------------------------------------------------------------------------
#Keyword Search --> inbuild pgvector using text-search vector(tsvector) match this text-search query(tsquery)
query = 'Windows are simpler than Mac'
query_embedding = model.encode(query)

with psycopg.connect('dbname=sementic_search user=arpit') as conn:
    register_vector(conn)
    with conn.cursor() as cursor: 
        cursor.execute("""
            SELECT id, content FROM documents
            WHERE 
                to_tsvector('english', content)
                @@
                plainto_tsquery('english', %s);""", (query,))

        result = cursor.fetchall()
        print("resutl: ", result)