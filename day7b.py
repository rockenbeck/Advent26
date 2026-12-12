import re
from collections import defaultdict
import sys
import random
import math
import numpy as np

from input7 import *

class Loc:
	def __init__(self, name, xy=None):
		self.name = name
		self.xy = xy
		self.fInStack = False
		self.fFinal = False

	def __repr__(self):
		return self.name

class Rule:
	def __init__(self, locOut):
		self.locsIn = []
		self.locOut = locOut # not actually needed?
		self.dxy = None
		self.kind = None
		self.fInStack = False

	def __repr__(self):
		if self.kind == "offset":
			return f"{self.locOut} = {self.locsIn[0]} + {self.dxy}"
		elif self.kind == "mid":
			return f"{self.locOut} = mid({self.locsIn[0]}, {self.locsIn[1]})"
		elif self.kind == "extend":
			return f"{self.locOut} = extend({self.locsIn[0]}, {self.locsIn[1]})"
		else:
			assert(False)

class Locs:
	def __init__(self, s):
		self.mpNameLoc = {}
		self.mpLocRules = defaultdict(list)

		for line in s.split('\n'):
			mAt = re.match(r"^(.+) is at (.+),(.+)$", line)
			if mAt:
				loc = self.locEnsure(mAt.group(1))
				loc.xy = (int(mAt.group(2)), int(mAt.group(3)))
				loc.fFinal = True
				continue
			
			mFrom = re.match(r"^(.+) is (.+),(.+) from (.+)$", line)
			if mFrom:
				locA = self.locEnsure(mFrom.group(1))
				dxy = (int(mFrom.group(2)), int(mFrom.group(3)))
				locB = self.locEnsure(mFrom.group(4))

				ruleA = self.ruleAdd(locA)
				ruleA.kind = "offset"
				ruleA.locsIn = [locB]
				ruleA.dxy = dxy
				
				ruleB = self.ruleAdd(locB)
				ruleB.kind = "offset"
				ruleB.locsIn = [locA]
				ruleB.dxy = (-dxy[0], -dxy[1])

				continue

			mBetween = re.match(r"^(.+) is between (.+) and (.+)$", line)
			if mBetween:
				locMid = self.locEnsure(mBetween.group(1))
				locA = self.locEnsure(mBetween.group(2))
				locB = self.locEnsure(mBetween.group(3))

				ruleMid = self.ruleAdd(locMid)
				ruleMid.kind = "mid"
				ruleMid.locsIn = [locA, locB]

				ruleA = self.ruleAdd(locA)
				ruleA.kind = "extend"
				ruleA.locsIn = [locB, locMid]
				
				ruleB = self.ruleAdd(locB)
				ruleB.kind = "extend"
				ruleB.locsIn = [locA, locMid]

				continue

			assert(False)

	def locEnsure(self, name):
		if name in self.mpNameLoc:
			loc = self.mpNameLoc[name]
		else:
			loc = Loc(name)
			self.mpNameLoc[name] = loc
		return loc

	def ruleAdd(self, loc):
		rule = Rule(loc)
		self.mpLocRules[loc].append(rule)
		return rule

	def xyLoc(self, loc=None, name=None, indent=""):

		# recursively attempt to resolve each location
		# didn't work

		if loc == None:
			loc = self.mpNameLoc[name]

		if loc.xy == None:
			loc.fInStack = True

			for rule in self.mpLocRules[loc]:

				if rule.fInStack:
					continue

				rule.fInStack = True

				# fAllIn = True
				# for locIn in rule.locsIn:
				# 	if locIn.fInStack:
				# 		print(f"{indent}skip rule {rule} (loop)")
				# 		fAllIn = False
				# 		break
				# if not fAllIn:
				# 	continue

				# print(f"{indent}try rule {rule}")
				# Can we deduce all inputs?
				fAllIn = True
				for locIn in rule.locsIn:
					if self.xyLoc(locIn, indent=indent + " ") == None:
						# print(f"{indent}fail rule {rule} (failed {loc})")
						fAllIn = False
						break

				rule.fInStack = False

				if not fAllIn:
					continue

				if rule.kind == "offset":
					xy = rule.locsIn[0].xy
					loc.xy = (xy[0] + rule.dxy[0], xy[1] + rule.dxy[1])
				elif rule.kind == "mid":
					xyA = rule.locsIn[0].xy
					xyB = rule.locsIn[1].xy
					loc.xy = ((xyA[0] + xyB[0]) // 2, (xyA[1] + xyB[1]) // 2)
				elif rule.kind == "extend":
					xyA = rule.locsIn[0].xy
					xyB = rule.locsIn[1].xy
					loc.xy = (2 * xyB[0] - xyA[0], 2 * xyB[1] - xyA[1])
				else:
					assert(False)
				# print(f"{indent}rule {rule} succeeded, {loc.xy}")
				break

			loc.fInStack = False

		# if loc.xy == None:
		# 	print(f"{indent}failed loc {loc}")
			
		return loc.xy

	def relax(self):
		setLocFree = set()

		# assign random locations to elements which aren't fixed in place
		xMin,yMin,xMax,yMax = self.extents()
		for loc in self.mpNameLoc.values():
			if not loc.fFinal:
				assert loc.xy == None
				loc.xy = (random.randint(xMin,xMax - 1), random.randint(yMin,yMax - 1))
				setLocFree.add(loc)
				if len(self.mpLocRules[loc]) == 0:
					print(f"{loc} is free but has no rules")

		for i in range(100):
			aloc = list(setLocFree)
			# if i % 100000 == 0:
			print(f"{len(aloc)} remaining")
			while len(aloc) > 0:
				iloc = random.randint(0,len(aloc) - 1)
				iloc = -1
				loc = aloc.pop(iloc)
				assert(not loc.fFinal)

				rules = self.mpLocRules[loc]
				for rule in rules:
				# rule = rules[random.randint(0,len(rules)-1)]
				# if True:
					fAllInFinal = True
					for locIn in rule.locsIn:
						if not locIn.fFinal:
							fAllInFinal = False
					
					if rule.kind == "offset":
						xy = rule.locsIn[0].xy
						loc.xy = (xy[0] + rule.dxy[0], xy[1] + rule.dxy[1])
					elif rule.kind == "mid":
						xyA = rule.locsIn[0].xy
						xyB = rule.locsIn[1].xy
						loc.xy = ((xyA[0] + xyB[0]) // 2, (xyA[1] + xyB[1]) // 2)
					elif rule.kind == "extend":
						xyA = rule.locsIn[0].xy
						xyB = rule.locsIn[1].xy
						loc.xy = (2 * xyB[0] - xyA[0], 2 * xyB[1] - xyA[1])
					else:
						assert(False)

					if fAllInFinal:
						print(f"finalized {loc} with rule {rule}")
						loc.fFinal = True
						setLocFree.remove(loc)
						if len(setLocFree) == 0:
							print(f"resolved all locations")
							return True
						break
				# if loc.fFinal:
				# 	break
			# if i == 98:
			# 	...

		print(f"failed to resolve all locations")
		return False

	def extents(self):
		xMin,yMin = 1000000,1000000
		xMax,yMax = -1000000,-1000000

		for loc in self.mpNameLoc.values():
			xy = loc.xy
			if xy == None:
				continue
			xMin = min(xMin,xy[0])
			yMin = min(yMin,xy[1])
			xMax = max(xMax, xy[0])
			yMax = max(yMax, xy[1])

		return xMin,yMin,xMax,yMax

	def draw(self):
		xMin,yMin,xMax,yMax = self.extents()
		print((xMin,yMin),(xMax,yMax), (xMax-xMin,yMax-yMin))

		# upper left (nothing visible?)
		# xMax = xMin + 2000
		# yMax = yMin + 2000

		# lower right (also nothing, wth)
		# xMin = xMax - 2000
		# yMin = yMax - 2000

		di,dj = 64,64

		mpIjCh = defaultdict(lambda : ' ')

		cFree = 0
		for loc in self.mpNameLoc.values():
			if not loc.fFinal:
				cFree += 1
			xy = loc.xy
			if xy[0] < xMin or xy[0] >= xMax or xy[1] < yMin or xy[1] >= yMax: # outside zoom
				continue
			i = (xy[0] - xMin) * di // (xMax-xMin)
			j = (xy[1] - yMin) * dj // (yMax-yMin)
			if (i,j) not in mpIjCh:
				mpIjCh[(i,j)] = "1"
			else:
				mpIjCh[(i,j)] = chr(ord(mpIjCh[(i,j)]) + 1)

		print(f"{cFree} of {len(self.mpNameLoc.keys())} are free")

		sOut = ""
		for j in range(dj):
			for i in range(di):
				sOut += mpIjCh[(i,j)]
			sOut += '\n'
		print(sOut)

	def findPairs(self):
		for rules in self.mpLocRules.values():
			for rule in rules:
				if rule.kind == "extend":
					for ruleB in self.mpLocRules[rule.locsIn[1]]:
						if ruleB.kind == "extend": # and ruleB.locsIn[1] == rule.locOut:
							print(f"pair?: {rule} -> {ruleB}")


def day7b(s):

	locs = Locs(s)

	# for rule in sorted(locs.mpLocRules.values(), key=lambda arule: arule[0].locOut.name):
	# 	print(rule)
	# return

	# xy = locs.xyLoc(name="X") # Nope
	# if xy:
	# 	print(f"X at {xy[0]},{xy[1]}")

	# locs.relax()
	# locs.draw()
	# locX = locs.mpNameLoc["X"]
	# print(f"X at {locX.xy[0]},{locX.xy[1]} {'finale' if locX.fFinal else 'free'}")

	locs.findPairs()

day7b(input7)

