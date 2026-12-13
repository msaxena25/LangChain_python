# Input:  [10, 5, 20, 8, 20, 15]
# Output: 15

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
             
    
    