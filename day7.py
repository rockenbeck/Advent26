import re
from collections import defaultdict
import sys
import random
import math
import numpy as np

from input7 import *

test7="""A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""

class Loc:
	def __init__(self, sDesc):
		mAt = re.match(r"^(.+) is at (.+),(.+)$", sDesc)
		if mAt:
			self.name = mAt.group(1)
			self.x = int(mAt.group(2))
			self.y = int(mAt.group(3))
			return
		
		mFrom = re.match(r"^(.+) is (.+),(.+) from (.+)$", sDesc)
		if mFrom:
			self.name = mFrom.group(1)
			self.dx = int(mFrom.group(2))
			self.dy = int(mFrom.group(3))
			self.nameFrom = mFrom.group(4)
			return

		mBetween = re.match(r"^(.+) is between (.+) and (.+)$", sDesc)
		if mBetween:
			self.name = mBetween.group(1)
			self.nameA = mBetween.group(2)
			self.nameB = mBetween.group(3)
			return

		assert(False)

class Locs:
	def __init__(self, s):
		self.mpNameLoc = {}

		for line in s.split('\n'):
			loc = Loc(line)
			if loc.name in self.mpNameLoc:
				# hack which might be sufficient to handle "backwards" constraints? It is not.
				if hasattr(loc, "nameFrom") and loc.nameFrom not in self.mpNameLoc:
					loc.name,loc.nameFrom = loc.nameFrom,loc.name
					loc.dx,loc.dy = -loc.dx,-loc.dy
			self.mpNameLoc[loc.name] = loc

	def xyLoc(self, name):
		if name not in self.mpNameLoc:
			return None,None
		loc = self.mpNameLoc[name]
		if not hasattr(loc, "x"):
			if hasattr(loc, "nameFrom"):
				xFrom,yFrom = self.xyLoc(loc.nameFrom)
				if xFrom == None:
					loc.x,loc.y = None,None
				else:
					loc.x,loc.y = xFrom + loc.dx, yFrom + loc.dy
			else:
				xA,yA = self.xyLoc(loc.nameA)
				xB,yB = self.xyLoc(loc.nameB)
				if xA == None or xB == None:
					loc.x,loc.y = None,None
				else:
					loc.x = (xA + xB) // 2
					loc.y = (yA + yB) // 2

		return loc.x, loc.y

def day7a(s):

	locs = Locs(s)

	x,y = locs.xyLoc("SHOVEL")
	print(f"SHOVEL at {x},{y}") # no space after comma! AoC cares

# day7a(test7)
# day7a(input7)

def day7b(s):

	locs = Locs(s)

	# x,y = locs.xyLoc("X") # Nope
	# print(f"X at {x},{y}")

	xMin,yMin = 1000000,1000000
	xMax,yMax = -1000000,-1000000

	for name in locs.mpNameLoc.keys():
		x,y = locs.xyLoc(name)
		if x == None:
			continue
		xMin = min(xMin,x)
		yMin = min(yMin,y)
		xMax = max(xMax, x)
		yMax = max(yMax, y)
	print((xMin,yMin),(xMax,yMax), (xMax-xMin,yMax-yMin))

	# upper left (nothing visible?)
	# xMax = xMin + 2000
	# yMax = yMin + 2000

	# lower right (also nothing, wth)
	# xMin = xMax - 2000
	# yMin = yMax - 2000

	di,dj = 32,32
	mpIjCh = defaultdict(lambda : ' ')

	cNone = 0
	for name in locs.mpNameLoc.keys():
		x,y = locs.xyLoc(name)
		if x == None:
			cNone += 1
			continue
		if x < xMin or x >= xMax or y < yMin or y >= yMax: # outside zoom
			continue
		i = (x - xMin) * di // (xMax-xMin)
		j = (y - yMin) * dj // (yMax-yMin)
		if (i,j) not in mpIjCh:
			mpIjCh[(i,j)] = "1"
		else:
			mpIjCh[(i,j)] = chr(ord(mpIjCh[(i,j)]) + 1)

	print(f"{cNone} of {len(locs.mpNameLoc.keys())} are unknown")

	sOut = ""
	for j in range(dj):
		for i in range(di):
			sOut += mpIjCh[(i,j)]
		sOut += '\n'
	print(sOut)

day7b(input7)

