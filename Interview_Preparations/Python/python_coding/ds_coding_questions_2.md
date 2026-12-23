## Find Highest Frequency and If two numbers have same freq then return smaller one. 

```
nums = [1, 3, 2, 3, 4, 1, 3, 2, 2]
Output = 2
```

```py
def find_highest_freq_item(nums):
    num_count = {}
    for num in nums:
        if num in num_count:
            num_count[num] = num_count[num] + 1
        else:
            num_count[num] = 1
            
    print("🚀num_count.values():", num_count.values()) # [2, 3, 3, 1]
    print("🚀mohit ~ num_count.items():", num_count.items()) # [(1, 2), (3, 3), (2, 3), (4, 1)]
    max_freq = max(num_count.values()) # find highest frequency

    result = [] # lets save how many items have this highest frequency
    
    for item, freq in num_count.items():
        if freq == max_freq:
            result.append(item)

    print(min(result)) #  # Now find smallest item with higher frequency. = 2

find_highest_freq_item(nums)
```
### Solve above using Generator expression - 

```py
def find_highest_freq_item_using_generator(nums):
    num_count = {}
    for num in nums:
        num_count[num] = num_count.get(num, 0) + 1
    max_freq = max(num_count.values()) # find highest frequency

    # this is a generator expression - created with parentheses ()
    answer = min(
        num for num, freq in num_count.items()
        if freq == max_freq
    )
    print(answer)
```

### Why this called Generator without any generator or yield keyword?**

Python `has two ways to create generators`:

1. Generator functions using yield.
2. Generator expressions using parentheses ().

**Generator function (using yield)**

```py
def get_numbers():
    for i in range(5):
        yield i

result = get_numbers()

print(next(result)) # 0 -- Use of next method.

# next(result) raises StopIteration when no more values are available.

print(list(result)) # [1, 2, 3, 4]
```

**Generator expression (without yield) - Using Parentheses**

```py
nums = (x for x in range(5))

print(nums)
print(list(nums))

<generator object ...>
[0, 1, 2, 3, 4]
```

-----------------------

## Found a Pair Indices whose sum is target.

```
nums = [2, 7, 11, 15]
target = 9

Output: [0, 1]
```

```py
def two_nums(nums, target):
    nums_map = {}
    for index, num in enumerate(nums):
        remaining = target - num # for current value, how much left to become a target. 
        if remaining in nums_map:
            return [nums_map[remaining], index] # returned two pair index
        else:
            nums_map[num] = index
    return [] # if not found return empty

nums = [2, 7, 11, 15]
print('two_nums', two_nums(nums, 9)) # [0, 1]
```

---------

## Find a Longest Substring Without Repeating Characters.

```
s = "abcabcbb"
Output: 3
```
**Concept - Sliding Window**

To Implement Sliding Window - We `take two pointers named left and right`. Both start from starting Index 0 and move as per question logic.

```py
def longest_substr(str):
    left = 0 # starting index
    max_length = 0
    char_map = {}

    for right, char in enumerate(str):
        # Check for duplicates: If the current char exists in the dictionary and its previous index is greater than or equal to left, a duplicate exists inside the current window.
        if char in char_map and char_map[char] >= left:
            left = char_map[char] + 1 # increase left to remove the duplicate from the current window.
        
        char_map[char] = right # store char into map to check duplicacy
        max_length = max(max_length, right - left + 1) # find max length of substring
    return max_length

s = "abcabcbb"
print('longest_substr', longest_substr(s)) #3
print('longest_substr', longest_substr('aabbcdefghbbaa')) #7

```

`char_map[char] >= left` - This check ensures that you only consider duplicates inside the current sliding window, not characters from an earlier window.

## Find first Non-Repeating Character Index from given string.

```
s = "loveleetcode"

output: 2 (index of char v and v is first non repeating char in this string)
```

**Concept** -

1. `First iteration`: Build a frequency dictionary for every character.
2. `Second iteration`: Iterate over the original string and check which character has a frequency of 1. Return its index immediately.

```py
# lets solve this in O(n)
def first_non_repeating_char(str):
    char_map = {} # store frequency of each char
    for char in str:
        char_map[char] = char_map.get(char, 0) + 1
    
    # loop over string and check first element which has freq exact 1, return that.
    for index, char in enumerate(str):
        if char_map[char] == 1:
            return index
    
    return -1 # not found case
```

-------

## Group Anagrams - Given a list of strings, group all anagrams together. Two strings are anagrams if they contain the same characters with the same frequencies.

```
words = ["eat", "tea", "tan", "ate", "nat", "bat"]

output - 
[
    ["eat", "tea", "ate"],
    ["tan", "nat"],
    ["bat"]
]
```

**Concept -**

1. Sort each word using Python's sorted() method. Since sorted() returns a list, use ''.join() to convert it back into a string.
2. Create Dictonary - `sorted_word will be key` and `Value`: List of original words having the same sorted characters.
3. If sorted_word key exists in Dict then append original word to same key else create a new key with the original word as its first list element.
4. Finally, return dict.values() to get all grouped anagrams.

`Time complexity` = `O(n * n logn)` Because sorted(word) takes → O(n log n)

```py
def group_anagrams(words):
    groups = {}
    for word in words:
        sorted_word = ''.join(sorted(word)) # sort word
        if sorted_word in groups:
            groups[sorted_word].append(word) # append word in existing key
        else:
            groups[sorted_word] = [word] # push word in map
    
    print(list(groups.values()))

words = ["eat", "tea", "tan", "ate", "nat", "bat"]
group_anagrams(words)
```

--------------------

### General

```py
# If we do [0] * 26 -  It create a list of 26 items with value 0/

char_count = [0] * 26

print(char_count) # [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]

# How to Get Char key code - use method ord()

print(ord('a')) # 97
print(ord('A')) # 65

```

-------------

## Top K Frequent Elements

```
Given an integer array and an integer k, return the k most frequently occurring elements.
nums = [1, 1, 1, 2, 2, 3]
k = 2

Output: [1, 2]
```

**Concept** -  Dictonary + Reverse Soring based on Frequency + Find top K 

```py
def top_k_frequent(nums, k):
    nums_map = {}
    for num in nums:
        nums_map[num] = nums_map.get(num, 0) + 1
   
    sorted_freq = sorted(nums_map.items(), key=lambda item: item[1], reverse=True )
    # [(3, 4), (1, 3), (2, 2)]

    return [num for num, freq in sorted_freq[:k]]

    # return [item[0] for item in sorted_freq[:k]] (this also works)
    
print(top_k_frequent([1, 1, 1, 2, 2, 3, 3, 3, 3], 2)) # [3, 1]
```

-----------------

## Merge Overlapping Intervals - Given a list of intervals, merge all overlapping intervals and return the non-overlapping intervals.

```
intervals = [[1, 3], [2, 6], [15, 18], [8, 10]]

Output = [[1, 6], [8, 10], [15, 18]]
```

**Concept - Sorting + Greedy approach.**

We `call it a Greedy Algorithm because` at every step, we make the best immediate decision without reconsidering previous all decisions.

1. Sort intervals by starting time. Why? After sorting, we know that each new interval starts at or after the previous interval's start. This allows us to compare only the current interval with the last merged interval instead of checking every interval.
2. Initialize a result list and add the first interval to it.
3. Start iterating from the second interval.
4. Compare the current interval's starting time with the ending time of the last interval in result:
   - If current_start <= last_end, intervals overlap.
   - Update the last interval's ending time using max(last_end, current_end).
   - Otherwise, append the current interval to result as a new interval.
5. Return the result list.

`Time: O(n log n) — because of sorting used.`

```py
def merge_intervals(intervals):
    sorted_intervals = sorted(intervals, key=lambda item: item[0])

    result = [sorted_intervals[0]]  # put first item into result list
    
    for current in sorted_intervals[1:]: # start from first item
        last = result[-1] # pick last item from result list
        if current[0] <= last[1]:
            last[1] = max(current[1], last[1])
        else:
            result.append(current)
    return result

intervals = [[1, 3], [2, 6], [15, 18], [8, 10]]
print(merge_intervals(intervals)) #  [[1, 6], [8, 10], [15, 18]]
```

--------------------

## Find the Missing Number - You are given an array containing n distinct numbers from the range 0 to n. Find the missing number.

```
nums = [3, 0, 1]
Output = 2
```

```py
def find_missing(nums):
    max_num = len(nums)
    for item in range(max_num + 1):
        if item not in nums:
            return item
    return -1
```

### Another approach - 

```
Sum if series start from 0 to n = n * (n + 1) / 2
```

**Concept** = Calculate Sum of 0 till len(array), and then do sum of existing values, and finally remaining item will ne (total sum - sum of exsiting items)

```py
def find_missing(nums):
    total_nums = len(nums)
    series_sum = (total_nums * (total_nums + 1)) // 2 # series sum from 0 to n
    sum_of_nums = sum(nums) # sum of given numbers
    return series_sum - sum_of_nums # remaining num
```

### Why used '//' instead of '/' ?

- `/` returns a floating-point number.
- `//` returns an integer when both operands are integers.

-----------

## Best Time to Buy and Sell Stock

You are given an array where each element represents the stock price on a particular day. You need to buy the stock on one day and sell it on a future day to maximize your profit.

Return the maximum profit possible.

```
prices = [7, 1, 5, 3, 6, 4]

Output = 5 
```

**Approach** - `optimal Greedy approach`

`Why Greedy?` - At every iteration, you make the best local decision. You don't need to check every possible buy-and-sell combination.

1. Initialize min_price with first item and consider profit as 0.
2. Update min_price using min(min_price, price) to maintain the lowest buying price so far.
3. Calculate profit = price - min_price
4. Update maximum profit.

```py
def max_profit(prices):
     min_price = prices[0] # take 0th item as min price
    profit = 0
    for price in prices[1:]: # start from first item
        min_price = min(min_price, price) # maintain min price in each iteration
        profit = max(profit, price - min_price)
    return profit
```

-------

## General

`float('inf')` -  represents positive infinity.

```py
a = float('inf')

print(a)       # inf
print(a > 999999999)  # True

# Python supports negative infinity as well:

a = float('-inf')
print(a)  # -inf
```

**How to write two nested for loop?**

```py
 for i in range(len(nums)):
    for j in range(i, len(nums)):
```

---------------

## Maximum Subarray Sum (Kadane's Algorithm)

Given an integer array, find the contiguous subarray with the largest sum. Return that sum.

```
nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
Output = 6
```

**Concept** – `Greedy + Dynamic Programming`

`Kadane's algorithm` can return either the maximum sum or the actual subarray by tracking indices. Time complexity remains O(n).

1. Initialize two variables: current_sum = nums[0] and max_sum = nums[0]
2. Iterate through the array starting from the second element.
3. At every step Calculate current sum and also check for max sum
4. return max sum

```py
def max_subarray(nums):
    current_sum = nums[0] # assume first element as current_sum
    max_sum = nums[0] # assume first element as max_sum

    for num in nums[1:]: # start from first element
        current_sum = max(num, num + current_sum) # current value might be larger itself
        max_sum = max(max_sum, current_sum) 
    
    return max_sum
```

### Return the actual subarray instead of its sum ?

```py
def max_subarray(nums):
    current_sum = nums[0]
    max_sum = nums[0]

    temp_start = 0
    start = 0
    end = 0

    for i in range(1, len(nums)):

        if nums[i] > current_sum + nums[i]:
            current_sum = nums[i] # when current num is higher then current_sum + num[i]
            temp_start = i # update temp start (subarray could be start from this index)
        else:
            current_sum += nums[i] # else continue subarray by adding num[i]

        # When find better subarray - update max_sum, start and end.
        if current_sum > max_sum:
            max_sum = current_sum
            start = temp_start
            end = i

    return nums[start:end + 1]

nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
print(max_subarray(nums))
# [4, -1, 2, 1]
```

----------------------

## Alphabetical order 

Arrange the words in increasing order of number of characters in words. 
Whenever there are multiple words with same number of characters, then they should be alphabetically sorted.
All words are small case. There will be no numbers. Words will be separated by space.


Input: "laptop mobile and desktop are not exempt"
output: "and are not exempt laptop mobile desktop"

```py

def arrange_words(text):
    words =  text.split()
    # First sorted by length of each word and second sorted by word
    sorted_words =  sorted(words, key=lambda x: (len(x), x))
    return ' '.join(sorted_words)
```