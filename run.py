from pympler import asizeof

data = [10, 20, [30, 40]]

print(asizeof.asizeof(data))

import sys

data = [10, 20, [30, 40]]

print(sys.getsizeof(data))