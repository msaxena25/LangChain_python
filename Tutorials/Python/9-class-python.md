# Let's understand Python's `sorted()`


## Basic and Reverse sorting

```py
nums = [5, 2, 8, 1, 3]
result = sorted(nums) # [1, 2, 3, 5, 8]

result = sorted(nums, reverse=True)  # [8, 5, 3, 2, 1]

```

## Sorting strings alphabetically

For lowercase words, it sorts alphabetically.

```py
words = ["mobile", "laptop", "apple", "banana"]

print(sorted(words)) # ['apple', 'banana', 'laptop', 'mobile']
```


## 4. Sorting by length – `key=len`

```py
words = ["laptop", "and", "desktop", "are", "mobile"]

result = sorted(words, key=len) # ['and', 'are', 'laptop', 'mobile', 'desktop']
```

Here, `key=len` tells Python to `use the length of each word` for sorting.

## 5. Sorting using a lambda function

We can define our own sorting condition.

```py
words = ["laptop", "and", "desktop", "are", "mobile"]

result = sorted(words, key=lambda word: len(word)) # This does the same thing as `key=len`.
```

## 6. Multiple sorting conditions – tuple key

```py
words = ["laptop", "mobile", "and", "desktop", "are", "not", "exempt"]

result = sorted(words, key=lambda word: (len(word), word))

# ['and', 'are', 'not', 'exempt', 'laptop', 'mobile', 'desktop']
```

Python compares tuple values in order:

- First `len(word)` → shorter words first.
- Then `word` → alphabetical order when lengths are equal.

## 7. Sorting a list of tuples

```py
students = [
    ("Mohit", 30),
    ("Rahul", 25),
    ("Amit", 25),
    ("Vani", 5)
]

# Here, `x[1]` means sort using the second element of each tuple.
print(sorted(students, key=lambda x: x[1]))
```

## 8. Sorting a dictionary

```
dict.items()  - return all dictionary key-value pairs as tuples. You can access them using a loop:

for key, value in word_dict.items():
    print(key, value)
```

Consider:

```py
word_dict = {
    6: ["laptop", "mobile"],
    3: ["and", "are", "not"],
    7: ["desktop"]
}

# By defult it only takes Keys, Sort and then return sorted Keys List.
sorted(word_dict) # [3, 6, 7]

# Sort by Dictonary Items

sorted(word_dict.items()) # [(3, ['and', 'are', 'not']), (6, ['laptop', 'mobile']), (7, ['desktop'])]

# Sort by Dictonary Values

sorted(word_dict.values()): # [['and', 'are', 'not'], ['desktop'], ['laptop', 'mobile']]

# Sort dictionary by Specific Value

sorted(word_dict.items(), key=lambda x: len(x[1])) # This sorts dictionary entries by the number of words in each value list.
```

### How it works? -  word_dict.values()

```
sorted(word_dict.values())

word_dict.values() - It returns only the dictionary values, ignoring the keys.

dict_values([
    ['laptop', 'mobile'],
    ['and', 'are', 'not'],
    ['desktop']
])

Python sorts lists by comparing their elements lexicographically (just like alphabetical sorting).

It compares the first elements of each inner list. And that is - and, desktop, laptop.

Therefore, the result is:

[
    ['and', 'are', 'not'],
    ['desktop'],
    ['laptop', 'mobile']
]

```

### What if we want to sort by the length of each inner list?

```py
sorted(word_dict.values(), ken=len) # It will calculate length of each inner list and then sort.

[
    ['desktop'],
    ['laptop', 'mobile'],
    ['and', 'are', 'not']
]
```

## Sort by last digit of each number

```
x % 10? - It extracts the last digit of a number.

```py
nums = [15, 2, 8, 21, 4, 11]
sorted(nums, key=lambda x: x % 10) # [11, 21, 2, 4, 15, 8]
```

Python's sorting is stable. `If two numbers have the same last digit, their original relative order is preserved`. That's why 11 comes before 21.

## Question - Sort dictionary by values

1. Score in ascending order.
2. If scores are equal, name alphabetically.

```
scores = {
    "Mohit": 85,
    "Rahul": 92,
    "Amit": 75,
    "Vani": 92
}
```

```py
# Here multiple condition are given so we will use tuple in lambda function.

# First condition - based on value
# second condition - based on word

sorted(scores.items(), key=lambda x: (x[1], x[0]))
```

## Question 5 – Sort by last character

```
words = ["apple", "banana", "kiwi", "mango", "grape"]

Expected - ["banana", "apple", "grape", "mango", "kiwi"]
```

```py
sorted(words, key=lambda x: x[-1])

- x[-1] → last character.
- x[:-1] → all characters except the last one.
```

## Question 6 – Sort by frequency

Task: Sort numbers by:
1. Frequency in ascending order.
2. If frequency is equal, number in ascending order.

```
nums = [4, 2, 4, 3, 2, 4, 1, 3, 2]

Expected - [1, 3, 3, 2, 2, 2, 4, 4, 4]
```

```py
def sort_by_frequency(nums):
    freq = {}
    for item in nums:
        freq[item] = freq.get(item, 0) + 1

    sorted_list = sorted(
        freq.items(),
        key=lambda x: (x[1], x[0])
    )
    # First based on frequency and second based on number
    return sorted(nums, key=lambda x: (freq[x], x))

```