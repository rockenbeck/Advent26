import re
from collections import defaultdict
import sys
import random
import math
import numpy as np

# from input5 import *

test5="""[9] [*9] [/2] [1->9] [oct] [bksp]"""
input5="""[*9] [bksp] [oct] [/2] [9] [0->1] [*7] [5] [1->9]"""

def day5a(s):
	asetN = [set([0])]

	ops = list(s.split(' '))

	for iPress in range(3):
		setNNew = set()
		for n in asetN[-1]:
			for op in ops:
				# match op: Python 3.10 only :-()
				if op == "[5]":
					nNew = n * 10 + 5
				elif op == "[9]":
					nNew = n * 10 + 9
				elif op == "[*9]":
					nNew = n * 9
				elif op == "[*7]":
					nNew = n * 7
				elif op == "[/2]":
					nNew = n // 2
				elif op == "[0->1]":
					nNew = int(str(n).replace('0', '1'))
				elif op == "[1->9]":
					nNew = int(str(n).replace('1', '9'))
				elif op == "[oct]":
					nNew = int(oct(n)[2:])
				elif op == "[bksp]":
					nNew = n // 10
				else:
					assert(False)

				setNNew.add(nNew)
		asetN.append(setNNew)

	setFinal = set()
	for setT in asetN:
		setFinal.update(setT)

	print(f"setFinal = {sorted(setFinal)}, sum = {sum(setFinal)}")

# day5a(test5)
# day5a(input5)


def day5b(s):
	setN = set([0])

	ops = list(s.split(' '))

	while True:
		setNNew = set()
		for n in setN:
			for op in ops:
				# match op: Python 3.10 only :-()
				if op == "[5]":
					nNew = n * 10 + 5
				elif op == "[9]":
					nNew = n * 10 + 9
				elif op == "[*9]":
					nNew = n * 9
				elif op == "[*7]":
					nNew = n * 7
				elif op == "[/2]":
					nNew = n // 2
				elif op == "[0->1]":
					nNew = int(str(n).replace('0', '1'))
				elif op == "[1->9]":
					nNew = int(str(n).replace('1', '9'))
				elif op == "[oct]":
					nNew = int(oct(n)[2:])
				elif op == "[bksp]":
					nNew = n // 10
				else:
					assert(False)

				if nNew > 9999:
					continue

				if nNew not in setN:
					setNNew.add(nNew)
		if len(setNNew) == 0:
			break
		setN.update(setNNew)

	# print(f"setFinal = {sorted(setN)}")
	print(f"sum = {sum(setN)}")

# day5b(test5)
day5b(input5)

