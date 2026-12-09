import re
from collections import defaultdict
import sys
import random
import math
import numpy as np

from input1 import *

test1="""57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""


def day1a(s):
	mpIdC = defaultdict(int)

	for line in s.split('\n'):
		id = int(line)
		mpIdC[id] = mpIdC[id] + 1

	ids = sorted(mpIdC.items(), key=lambda kv: kv[1], reverse=True)
	print(ids[0][0] * ids[1][0] * ids[2][0])

# day1a(test1)
# day1a(input1)

def day1b(s):
	mpIdC = defaultdict(int)

	for line in s.split('\n'):
		id = int(line)
		mpIdC[id] = mpIdC[id] + 1

	ids = sorted(mpIdC.items(), key=lambda kv: kv[1], reverse=True)
	print(ids[-1][0] * ids[-2][0] * ids[-3][0])

# day1b(test1)
day1b(input1)
