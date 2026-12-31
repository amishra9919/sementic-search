from database import pool

def lexical_search(query, ):
    with pool.connection() as conn:
        with conn.cursor() as cursor: 
            cursor.execute("""
                SELECT id, document_id, content, pdb.score(id) AS bm5_search from chunks_2
                WHERE content ||| %s
                ORDER BY bm5_search DESC, id """, (query, ))
            result = cursor.fetchall()
            print(result)

lexical_search('Unlike semantic search, BM25 does not use vector embeddings')