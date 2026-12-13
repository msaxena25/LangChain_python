## Valid Parentheses - Given a string containing (), {}, and [], determine whether the brackets are valid.

```
Input:  "([{}])"
Output: True

Input:  "([)]"
Output: False
```

`Approach - Stack (LIFO) + Dictionary mapping`

```py
def check_valid(parenthesis):
    mapping = {
        '(': ')',
        '[': ']',
        '{': '}'
    }
    stack = []
    for bracket in parenthesis:
        if bracket in mapping: # If open brackets then add in stack
            stack.append(bracket)
        else:
            if not stack: # incase stack empty
                return False

            last_item = stack.pop() # pop last item and match with current bracket
            if mapping[last_item] != bracket:
                return False

    return len(stack) == 0
```

----------

## String Problem – Longest Palindromic Substring

Given a string, find the longest substring that is a palindrome. A palindrome reads the same forward and backward.

```
Input:  "babad"
Output: "bab"  # "aba" is also valid
```

Approach -  **Expand Around Center** approach

We `need to check both odd and even centers`, regardless of whether the total string length is odd or even.

`Why`? Because a string can contain both odd-length and even-length palindromic substrings.
```
s = "abccba"
```
```py
def longest_palindrome(s):
    result = ""
    for i in range(len(s)):

        # For Odd length palindrome, left and right initiallly will be same.
        left, right = i, i

        # left and right pointers must be with in range.
        while left >= 0 and right < len(s) and s[left] == s[right]:
            # right - left + 1  = length of substring
            if right - left + 1 > len(result):
                result = s[left:right + 1] # pick substring
            left -= 1
            right += 1

        # For Even length palindrome, right will be i+1 element.
        left, right = i, i + 1

        while left >= 0 and right < len(s) and s[left] == s[right]:
            if right - left + 1 > len(result):
                result = s[left:right + 1]
            left -= 1
            right += 1

    return result

print(longest_palindrome("babad"))  # bab
print(longest_palindrome("cabbaab"))   # abba
```

---------

## Counting consecutive characters.

Given a string, compress consecutive repeated characters by writing the character followed by its count.
```
Input:  "aaabbccccdd"
Output: "a3b2c4d2"

Input:  "abcd"
Output: "abcd"
```

```py

def compress_string(input):
    result = input[0] # put first char into result
    count = 1
    last_char = input[0] # use to compare from current char
    for char in input[1:]:
        if char == last_char:
            count = count + 1
        else:
            if count > 1: # append count with result string
                result = result + '' + str(count)
            result = result + char
            last_char = char # update last char now
            count = 1 # reset count
            
    # check for count (If count have value then append it)
    if count > 1:
         result = result + '' + str(count)
    return result
```

----------

## Find the second largest number

Given an array of integers, find the second-largest distinct number without sorting.

```
Input:  [10, 5, 20, 8, 20, 15]
Output: 15

Input:  [5, 5, 5, 2]
Output: 2
```

**Approach** - maintaining two variables: largest and second_largest.

```py

def find_second_largest(nums):
    largest = nums[0]
    second_largest = float('-inf') # take negative Infinity as second largest

    for num in nums[1:]:
        if num > largest:
            second_largest = largest
            largest = num
            
        # num != largest - Without this largest and second largest would be same.
        elif num != largest and num > second_largest:
            second_largest = num

    if second_largest == float('-inf'):
        return None

    return second_largest

print(find_second_largest([10, 5, 20, 8, 20, 15])) # 15
print(find_second_largest([10, 10, 10])) # None
print(find_second_largest([10, 10, 8, 8, 7])) # 8
```