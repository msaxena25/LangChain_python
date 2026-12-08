# Find Higest Frequency and If two numbers have same freq then return smaller one. 

#nums = [1, 3, 2, 3, 4, 1, 3, 2]
nums = [1, 3, 2, 3, 4, 1, 3, 2, 2]

num_count = {}
for num in nums:
    if num in num_count:
        num_count[num] = num_count[num] + 1
    else:
        num_count[num] = 1
        
print(num_count)
max_freq = max(num_count.values()) # find highest frequency

result = [] # lets save how many items have this highest frequency
for item, count in num_count.items():
    if count == max_freq:
        result.append(item)

# Now find smallest item with higher frequency.
print(min(result)) # 2

# another best way to use Generator expression with min()
answer = min(
    num for num, count in num_count.items()
    if count == max_freq
)
print(answer)

#---------------------------------------------------------------

# Found a pair whose sum is target

"""
nums = [2, 7, 11, 15]
target = 9

Output: [0, 1]
"""


def two_nums(nums, target):
    nums_map = {}
    for index, num in enumerate(nums):
        remaining = target - num 
        if remaining in nums_map:
            return [nums_map[remaining], index] # returned two pair index
        else:
            nums_map[num] = index
    return [] # if not found return empty

nums = [2, 7, 11, 15]
print('two_nums', two_nums(nums, 9)) # [0, 1]

#--------------------------------------------------------------
    
# Question 3 – Longest Substring Without Repeating Characters

"""
s = "abcabcbb"
Output: 3
"""

def longest_substr(str):
    left = 0 # left index
    max_length = 0
    char_map = {}
    for right, char in enumerate(str):
        # checking if current char previously found and that index is >= left
        if char in char_map and char_map[char] >= left:
            left = char_map[char] + 1 # increase left when duplicate char found
        char_map[char] = right # store char into map to check duplicacy
        max_length = max(max_length, right - left + 1) # find max length of substring
    return max_length

s = "abcabcbb"
print('longest_substr', longest_substr(s)) #3
print('longest_substr', longest_substr('aabbcdefghbbaa')) #7

#----------------------------------------------------------------------------------

# Question 4 – First Non-Repeating Character

"""
s = "loveleetcode"

Output: 2
"""
def first_non_repeating_char(str):
    for index, char in enumerate(str):
        if str.count(char) == 1:
            return index
    return -1

print('first_non_repeating_char', first_non_repeating_char('loveleetcode')) # Overall: O(n²).

# lets solve this in O(n)
def first_non_repeating_char(str):
    char_map = {} # store frequency of each char
    for char in str:
        if char in char_map:
            char_map[char] = char_map[char] + 1
        else:
            char_map[char] = 1  
    
    # loop over str and check first element which has freq exact 1, return that.
    for index, char in enumerate(str):
        if char_map[char] == 1:
            return index
    
    return -1 # not found case

print('first_non_repeating_char', first_non_repeating_char('loveleetcode'))

'''
if char in char_map:
            char_map[char] = char_map[char] + 1
        else:
            char_map[char] = 1  
            
Refactored way - 

char_map[char] = char_map.get(char, 0) + 1
'''

#-------------------------------------------------------------------------------------

# Question 5 – Group Anagrams

'''
Problem:

Given a list of strings, group all anagrams together.

Two strings are anagrams if they contain the same characters with the same frequencies.

words = ["eat", "tea", "tan", "ate", "nat", "bat"]

output - 
[
    ["eat", "tea", "ate"],
    ["tan", "nat"],
    ["bat"]
]
'''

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

'''
sorted(word) → O(n log n)
''.join() → O(n)

so time complexity = O(n * n logn)
'''

#-------------------------------------------------------------------

char_count = [0] * 26
print(char_count) # [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]

print('ord', ord('b')) # 98

#--------------------------------------------------------------------

# Top K Frequent Elements


'''
Given an integer array nums and an integer k, return the k most frequently occurring elements.
nums = [1, 1, 1, 2, 2, 3]
k = 2

Output: [1, 2]
'''
def top_k_frequent(nums, k):
    nums_map = {}
    for num in nums:
        if num in nums_map:
            nums_map[num] = nums_map[num] + 1
        else:
            nums_map[num] = 1
    
    '''
    sorted_freq = sorted(nums_map.items(), reverse=True)
    print("🚀mohit ~ top_k_frequent ~ sorted_freq:", sorted_freq) # [(3, 4), (2, 2), (1, 3)]
    '''
    
    # key=lambda item: item[1] tells Python to sort using frequency. 
    sorted_freq = sorted(nums_map.items(), key=lambda item: item[1], reverse=True )
    print("🚀mohit ~ top_k_frequent ~ sorted_freq:", sorted_freq) # [(3, 4), (1, 3), (2, 2)]
    
    # ::k - means filter k elements from tuple.
    return [num for num, freq in sorted_freq[::k]]
    
print("🚀mohit ~ top_k_frequent([1, 1, 1, 2, 2, 3, 3, 3, 3], 2):", top_k_frequent([1, 1, 1, 2, 2, 3, 3, 3, 3], 2))

#-----------------------------------------------------------------------------

# Merge Overlapping Intervals

'''
Given a list of intervals, merge all overlapping intervals and return the non-overlapping intervals.

intervals = [[1, 3], [2, 6], [15, 18], [8, 10]]

Output = [[1, 6], [8, 10], [15, 18]]

'''

def merge_intervals(intervals):
    sorted_intervals = sorted(intervals, key=lambda item: item[0])
    result = [sorted_intervals[0]]  # put first item into result list
    for current in sorted_intervals[1:]: # start from first item
        last = result[-1] # pick last item from result list
        if current[0] <= last[1]:
            # we are updateing 1st element only because list are already sorted so 0th item is always in good place.
            last[1] = max(current[1], last[1])
        else:
            result.append(current)
    return result

intervals = [[1, 3], [2, 6], [15, 18], [8, 10]]
print("🚀mohit ~ merge_intervals(intervals):", merge_intervals(intervals)) #  [[1, 6], [8, 10], [15, 18]]

#-----------------------------------------------------------------------

# Find the Missing Number

'''
You are given an array containing n distinct numbers from the range 0 to n. Find the missing number.
nums = [3, 0, 1]
Output = 2
'''
def find_missing(nums):
    max_num = len(nums)
    for item in range(max_num + 1):
        if item not in nums:
            return item
    return -1

print("🚀mohit ~ find_missing([3,0,1]):", find_missing([3,0,1]))
print("🚀mohit ~ find_missing([0, 1]):", find_missing([0, 1]))

# another approach

def find_missing(nums):
    total_nums = len(nums)
    series_sum = (total_nums * (total_nums + 1)) // 2 # series sum from 0 to n
    sum_of_nums = sum(nums) # sum of given numbers
    return series_sum - sum_of_nums # remaining num
    
        
print("🚀mohit ~ find_missing([3,0,1]):", find_missing([3,0,1]))
print("🚀mohit ~ find_missing([0, 1]):", find_missing([0, 1]))

'''
Why // instead of /?
- / returns a floating-point number.
- // returns an integer when both operands are integers.

Sum of series = n * (n + 1) / 2
'''
#---------------------------------------------------------------------

# Best Time to Buy and Sell Stock

'''
You are given an array where each element represents the stock price on a particular day.

You need to buy the stock on one day and sell it on a future day to maximize your profit.

Return the maximum profit possible.

prices = [7, 1, 5, 3, 6, 4]

Output = 5
'''

def max_profit(prices):
    profit = 0
    for index, price in enumerate(prices):
      # find maximum price from rest of future days and compare from current day
      max_num = max(prices[index+1:]) if index < len(prices)-1 else 0
      if price < max_num:
          profit = max(profit, max_num-price)
    return profit

print("🚀mohit ~ max_profit([7, 1, 5, 3, 6, 4]):", max_profit([7, 1, 5, 3, 6, 4])) # 5 --- O(n²)

# Above solution have O(n²) , lets solve this O(n)

# float('inf') represents positive infinity in Python.

print("🚀mohit ~ float('inf'):", float('inf')) # inf

# O(n)
# When traverse in a loop, you can maintain history of previous traversed element, same concept used here and maintain min_price.
# current item is sell day, so check minium rate of previous traversed days
def max_profit(prices):
    min_price = float('inf') # initially take larger number as min_price
    profit = 0
    for price in prices:
        min_price = min(min_price, price) # maintain min price in each iteration
        profit = max(profit, price - min_price)
    return profit

print("🚀mohit ~ max_profit([7, 1, 5, 3, 6, 4]):", max_profit([7, 1, 5, 3, 6, 4])) 

#-------------------------------------------------------------------------

# Maximum Subarray Sum (Kadane's Algorithm)

'''
Given an integer array, find the contiguous subarray with the largest sum. Return that sum.

nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
Output = 6
'''

def max_subarray(nums):
    current_sum = nums[0] # assume first element as current_sum
    max_sum = nums[0] # assume first element as max_sum
    for num in nums[1:]: # start from first element
        current_sum = max(num, num + current_sum) # current value might be larger itself
        max_sum = max(max_sum, current_sum) 
    return max_sum

print("🚀mohit ~ max_subarray([-2, 1, -3, 4, -1, 2, 1, -5, 4]):", max_subarray([-2, 1, -3, 4, -1, 2, 1, -5, 4]))

'''
Two nested loop structure - 

 for i in range(len(nums)):
        for j in range(i, len(nums)):
        
        
'''
