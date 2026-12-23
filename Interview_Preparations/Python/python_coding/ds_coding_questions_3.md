## Question - most frequent words in a list

### Write a Python function that takes a list of words and returns the top K most frequently occurring words.

```
words = [
    "python", "java", "python",
    "javascript", "java", "python",
    "react", "java"
]

top_k = 2

["java", "python"]
```

```py
def find_most_frequent_words(words, top_k):
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    sorted_freq =  sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    return [item[0] for item in sorted_freq[:top_k]]

find_most_frequent_words(words, 2) # ['python', 'java']
```

-----------

## Question

Given a list of dictionaries containing document IDs and text, along with a user query, write a function that counts how many times each query word appears across the document text and returns the word-frequency dictionary.

```
docs = [
        {
            'id': '1' ,
            'text': 'Hello Python, What about you'
        },
        {
                'id': 2,
                'text': 'Hello Abhishek hello'
            }
]

query = 'Hello How are you Abhi'
```

```py

def count_word(docs, query):
    output = {}
    query_split = query.lower().split() # By default, split() separates text using whitespace, not just a single space.
    # If docs is empty, it should 0 counts for the query words.
    for word in query_split:
        output[word] = 0
    
    for doc in docs:
        split_doc_text = doc['text'].lower().split()
        for word in query_split:
            if word in split_doc_text:
                output[word] = output.get(word, 0) + split_doc_text.count(word) # use count method (a word can occurr more then once in a same text)
    return output
    
count_word(docs, query)
# {'Hello': 3, 'How': 0, 'are': 0, 'you': 1, 'Abhi': 0}
```