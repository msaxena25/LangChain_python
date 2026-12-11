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