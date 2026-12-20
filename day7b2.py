import re
from collections import defaultdict
import sys
import random
import math
import numpy as np
import itertools


from input7 import *
test7="""A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""

test7b="""A is at 1234,5678
A is between B and C
X is between B and C"""


def day7b2(s, target):

	names = set()
	eqs = []

	for line in s.split('\n'):
		mAt = re.match(r"^(.+) is at (.+),(.+)$", line)
		if mAt:
			name = mAt.group(1)
			names.add(name)
			xy = (int(mAt.group(2)), int(mAt.group(3)))
			eqs.append(([(name, 1)], xy))
			continue
		
		mFrom = re.match(r"^(.+) is (.+),(.+) from (.+)$", line)
		if mFrom:
			nameA = mFrom.group(1)
			dxy = (int(mFrom.group(2)), int(mFrom.group(3)))
			nameB = mFrom.group(4)
			names.add(nameA)
			names.add(nameB)
			eqs.append(([(nameA, 1), (nameB, -1)], dxy))
			continue

		mBetween = re.match(r"^(.+) is between (.+) and (.+)$", line)
		if mBetween:
			nameMid = mBetween.group(1)
			nameA = mBetween.group(2)
			nameB = mBetween.group(3)
			names.add(nameMid)
			names.add(nameA)
			names.add(nameB)
			eqs.append(([(nameMid, -2), (nameA, 1), (nameB, 1)], (0,0)))
			continue

		assert(False)

	print(f"{len(names)} locs with {len(eqs)} equations")

	assert target in names

	lName = sorted(filter(lambda name: name != target, names))
	lName.append(target)
	mpNameIx = {}
	for i,name in enumerate(lName):
		mpNameIx[name] = i
	# print(lName)

	# Not really necessary since we're swapping anyway
	lEq = list(filter(lambda eq: eq[0][0][0] != target, eqs))
	lEq += list(filter(lambda eq: eq[0][0][0] == target, eqs))

	# np.set_printoptions(linewidth=1000, precision=3, floatmode="maxprec_equal")
	np.set_printoptions(linewidth=1000,edgeitems=5)

	iMax = len(lEq)
	jMax = len(lName)
	A = np.zeros((iMax, jMax), dtype=object)
	bs = np.zeros((0,2), dtype=object)

	for iEq,eq in enumerate(lEq):
		for name,coeff in eq[0]:
			A[iEq,mpNameIx[name]] = coeff
		bs = np.vstack([bs, np.array([eq[1][0], eq[1][1]])])

	print(np.hstack([A,bs]), '\n')

	iDone = 0 # rows below this have 0..j zero
	for jPivot in range(0,jMax):
		# find pivot
		iPivot = None
		for iT in range(iDone,iMax):
			nPivot = A[iT,jPivot]
			if nPivot != 0:
				iPivot = iT
				break
		if iPivot == None:
			# print(f"skipping col {jPivot}={lName[jPivot]}")
			if jPivot == jMax-1:
				print(A)
				print(f"skipping col {jPivot}={lName[jPivot]}")
			continue
		if iPivot != iDone:
			#swap rows
			A[[iPivot,iDone],:] = A[[iDone,iPivot],:]
			bs[[iPivot,iDone],:] = bs[[iDone,iPivot],:]
			iPivot = iDone
		for iT in range(iPivot+1,iMax):
			n = A[iT,jPivot]
			if n != 0:
				# c = n//nPivot, multiplied all through by nPivot to make them work with ints
				# This decision results in crazy-large numbers in the final stages, so
				#  would better to use GCD or something
				A[iT,:] = nPivot * A[iT,:] - n * A[iPivot,:]
				bs[iT] = nPivot * bs[iT] - n * bs[iPivot]
		# print(np.hstack([A,bs]))
		# print()
		iDone += 1
		# if iDone >= iMax:
		# 	break

	print(np.hstack([A,bs]))
	# print(bs[iMax-1],A[-1,-1])
	xyTarget = bs[iMax-1] // A[-1,-1]
	print(f"{target} is at {xyTarget[0]},{xyTarget[1]}")

# day7b2(test7, "SHOVEL")
# day7b2(input7, "SHOVEL")
# day7b2(test7b, "X")
day7b2(input7, "X")

