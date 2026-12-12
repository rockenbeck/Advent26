import re
from collections import defaultdict
import sys
import random
import math
import numpy as np

# om input8 import *

test8="""Seed: abcde
Password start: 60
Password length: 8"""

def day4a(seed, iCh, cCh):

	s = seed

	N = 1
	while len(s) < iCh + cCh:
		s = s + s[N-1:N-1+N][::-1]
		# print(s)
		N += 1

	print(f"password = {s[iCh:iCh+cCh]}")

# day4a("abcde", 60-1, 8) # test
# day4a("gsvckrtf", 1476-1, 16) # final

def chFromICh(iCh, seed):
	while iCh >= len(seed):
		i = iCh - len(seed)
		N = int((math.sqrt(8 * i + 1) + 1) // 2)
		iMic = iCh = N * (N - 1) // 2
		iCh = 2 * N - (i - iMic) - 2
			
	return seed[iCh]


def day4b(seed, iCh, cCh):

	# for N in range(1,20):
	# 	iCh = N * (N - 1) // 2
	# 	print(f"{N}: {iCh}")

	# N^2 - N - 2i = 0
	# (-b +- sqrt(b^2 - 4ac))/2a
	# (1 +- sqrt(1 + 8i))/2
	# (sqrt(1+8i) + 1)//2

	# for i in range(20):
	# 	N = (math.sqrt(8 * i + 1) + 1)// 2
	# 	print(f"{i}: {int(N)}")

	s = ""
	for iChT in range(iCh,iCh+cCh):
		s += chFromICh(iChT, seed)
	print(f"'{s}'")

day4b("abcde", 100000000000000+60-1, 8) # test
day4b("gsvckrtf", 100000000000000+1476-1, 16) # final

