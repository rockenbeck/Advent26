import re
from collections import defaultdict
import sys
import random
import math
import numpy as np

from input4 import *

test4="""rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""

def day4a(s):
	total = 0
	for line in s.split('\n'):
		for c in range(1,len(line)+1):
			fOk = True
			sInst = "?" * c
			for i,ch in enumerate(line):
				if ch == '?':
					continue
				iInst = i % c
				if sInst[iInst] == '?':
					sInst = sInst[:iInst] + ch + sInst[iInst+1:]
				elif sInst[iInst] != ch:
					fOk = False
					break
			if fOk:
				# print(line, sInst, c)
				total += c
				break

	print(f"total = {total}")

# day4a(test4)
# day4a(input4)

day4a("".join(input4.split()))
