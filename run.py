import numpy as np

a = [1, 2, 3]
b = [4, 5, 6]

# Expected output: 32

def prod(a, b):
    result = sum((a[i] * b[i]) for i in range(len(a)))
    return result

# Create Magnitude of list
import math
def magnitude(list):
    list_sum = sum(value * value for value in list)
    return math.sqrt(list_sum)

def coshine_similarity(list_a, list_b):
    return  prod(list_a, list_b) / (magnitude(list_a) * magnitude(list_b))

def find_relevent_docs(query, documents, top_k):
    similarity_list = []
    for doc in documents:
        cs = coshine_similarity(query, doc)
        similarity_list.append((doc, cs))
    
    # sorted list because we need higher score document
    sorted_list = sorted(similarity_list, key=lambda x: x[1], reverse=True)
    print("🚀sorted_list:", sorted_list) # [([1, 2, 3], 1.0), ([5, 6, 7], 0.9683296637314885), ([2, 1, 2], 0.8908708063747479)]
    return [item[0] for item in sorted_list[:top_k]] # [[1, 2, 3], [5, 6, 7]]

query = [1, 2, 3]

# Below is embedding list of documents
documents = [
    [1, 2, 3],  # Document 0
    [2, 1, 2],  # Document 1
    [5, 6, 7]   # Document 2
]
print(find_relevent_docs(query, documents, 2)) # 