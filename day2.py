import re
from collections import defaultdict
import sys
import random
import math
import numpy as np

from input2 import *

test2="""vbgyor"""

mpChI = {'r':0, 'o':1, 'y':2, 'g':3, 'b':4, 'v':5}

def Dist(s):

	dist = 0
	iPrev = 0
	for ch in s:
		i = mpChI[ch]
		if i > iPrev:
			dist += i - iPrev
		else:
			dist += i + 6 - iPrev
		iPrev = i
	return dist

def day2a(s):
	dist = Dist(s)
	print(f"dist = {dist}")


# day2a(test2)
# day2a(input2)

def day2b(s):
	mpChC = defaultdict(int)

	for ch in s:
		mpChC[ch] = mpChC[ch] + 1

	l = sorted(list(mpChC.items()), key = lambda kv: (6 - mpChI[kv[0]]) % 6)
	# print(l)

	sNew = ""
	for kv in l:
		sNew = sNew + kv[0] * kv[1]
	# print(sNew)

	print(f"dist = {Dist(sNew)}")

# day2b("groovyyoyo")
day2b(input2)
