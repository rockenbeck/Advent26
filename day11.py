import re
from collections import defaultdict
import sys
import random
import math
import copy
import numpy as np
import heapq
import itertools

from helpers import *
from input11 import *

test11="""acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""


class Op:
	def __init__(self, s):
		m = re.match(r"^acc = (?:(?:acc \+ ([+-]?\d+))|(?:([+-]?\d+) - acc))(?:(?: if acc ([<>]) ([+-]?\d+))?)$", s)
		if m.group(1):
			self.op = "accPlus"
			self.arg = int(m.group(1))
		else:
			assert m.group(2)
			self.op = "minusAcc"
			self.arg = int(m.group(2))

		if m.group(3):
			self.cond = m.group(3)
			self.condArg = int(m.group(4))
		else:
			self.cond = None

def day11a(s):
	ops = []
	for line in s.split("\n"):
		ops.append(Op(line))

	acc = 2026
	for op in ops:
		if op.cond == '>':
			if acc <= op.condArg:
				continue
		elif op.cond == '<':
			if acc >= op.condArg:
				continue
		if op.op == "accPlus":
			acc += op.arg
		else:
			assert op.op == "minusAcc"
			acc = op.arg - acc

	print(f"acc = {acc}")

# day11a(test11)
# day11a(input11)


setAcc0 = set()
setIOpAcc = set()

def runReverse(ops, iOp, accOut):
	if iOp == 0:
		setAcc0.add(accOut)
		return
	
	if (iOp,accOut) in setIOpAcc:
		return
	setIOpAcc.add((iOp,accOut))

	op = ops[iOp-1]
	if op.op == "accPlus":
		accIn = accOut - op.arg
	else:
		assert op.op == "minusAcc"
		accIn = op.arg - accOut

	if op.cond == '>':
		if accIn > op.condArg:
			runReverse(ops, iOp - 1, accIn)
		if accOut <= op.condArg:
			runReverse(ops, iOp - 1, accOut)
	elif op.cond == '<':
		if accIn < op.condArg:
			runReverse(ops, iOp - 1, accIn)
		if accOut >= op.condArg:
			runReverse(ops, iOp - 1, accOut)
	else:
		runReverse(ops, iOp - 1, accIn)
	
def day11b(s):
	ops = []
	for line in s.split("\n"):
		ops.append(Op(line))

	runReverse(ops, len(ops), 2026)

	print(list(setAcc0))
	print(f"len = {len(setAcc0)}")

# day11b(test11)
# day11b(input11) # takes forever


def day11b2(s):
	ops = []
	for line in s.split("\n"):
		ops.append(Op(line))

	accsOut = set([2026])

	for iOp in range(len(ops)-1, -1, -1):
		op = ops[iOp]
		
		accsIn = set()

		for accOut in accsOut:
			if op.op == "accPlus":
				accIn = accOut - op.arg
			else:
				assert op.op == "minusAcc"
				accIn = op.arg - accOut

			if op.cond == '>':
				if accIn > op.condArg:
					accsIn.add(accIn)
				if accOut <= op.condArg:
					accsIn.add(accOut)
			elif op.cond == '<':
				if accIn < op.condArg:
					accsIn.add(accIn)
				if accOut >= op.condArg:
					accsIn.add(accOut)
			else:
				accsIn.add(accIn)

		print(f"{iOp}: len = {len(accsIn)}")
		accsOut = accsIn

	print(list(accsOut))
	print(f"len = {len(accsOut)}")


# day11b2(test11)
# day11b2(input11) # takes forever and eventually dies, with over a billion active values


def mergeRanges(rangesIn):
	### merge adjacent and overlapping ranges

	ranges = sorted(rangesIn) # sort by first element
	rangesNew = []
	rangeAccum = ranges[0]
	for rangeNext in ranges[1:]:
		if rangeNext[0] <= rangeAccum[1]:
			rangeAccum = (rangeAccum[0], max(rangeAccum[1], rangeNext[1]))
		else:
			rangesNew.append(rangeAccum)
			rangeAccum = rangeNext
	rangesNew.append(rangeAccum)
	return rangesNew

def day11b3(s):
	ops = []
	for line in s.split("\n"):
		ops.append(Op(line))

	rangesOut = [(2026, 2027)]

	for iOp in range(len(ops)-1, -1, -1):
		op = ops[iOp]
		
		rangesIn = []

		for rangeOut in rangesOut:
			if op.op == "accPlus":
				rangeIn = (rangeOut[0] - op.arg, rangeOut[1] - op.arg)
			else:
				assert op.op == "minusAcc"
				rangeIn = (op.arg - (rangeOut[1] - 1), op.arg - rangeOut[0] + 1)

			if op.cond == '>':
				rangesIn.append((max(rangeIn[0], op.condArg + 1), rangeIn[1]))
				rangesIn.append((rangeOut[0], min(op.condArg + 1, rangeOut[1])))
			elif op.cond == '<':
				rangesIn.append((rangeIn[0], min(op.condArg, rangeIn[1])))
				rangesIn.append((max(rangeOut[0], op.condArg), rangeOut[1]))
			else:
				rangesIn.append(rangeIn)

		if op.cond == None:
			# No extra strip/merge required if no condition
			rangesOut = rangesIn
		else:
			# strip empty/inverted ranges
			rangesIn = list(filter(lambda range: range[0] < range[1], rangesIn))

			rangesOut = mergeRanges(rangesIn)

		total = sum(map(lambda range : range[1] - range[0], rangesOut))
		print(f"{iOp}: {len(rangesOut)} ranges with {total} values")


# day11b3(test11)
day11b3(input11)
