def recall_at_k(results, relevant_ids, k):
    retrieved_ids = {
        result["id"]
        for result in results[:k]
    }

    relevant_ids = set(relevant_ids)

    if not relevant_ids:
        return 0.0

    found = retrieved_ids.intersection(relevant_ids)

    return len(found) / len(relevant_ids)


# def reciprocal_rank(results, relevant_ids):
#     relevant_ids = set(relevant_ids)

#     for rank, result in enumerate(results, start=1):
#         if result["id"] in relevant_ids:
#             return 1 / rank

#     return 0.0

results = [
    {"id": 8},
    {"id": 3},
    {"id": 11},
    {"id": 20}
]

relevant_ids = [3, 20]

def recall_at_k(results, relevant_ids, k):

    retrieved_ids = {
        result["id"]
        for result in results[:k]
    }

    relevant_ids = set(relevant_ids)
    if not relevant_ids: 
        return 0.0

    found = relevant_ids.intersection(retrieved_ids)

    return len(found)/len(relevant_ids)

result = recall_at_k(results, relevant_ids, k=10)

print(result)