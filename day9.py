import re
from collections import defaultdict
import sys
import random
import math
import copy
import numpy as np

from helpers import *
from input9 import *

test9="""
...#..
......
F...F.
L..7..
......
...#.."""

test9b="""
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""


mpChTraceDrs = {'L':"ur", '|':"ud", 'J':"ul", 'F':"rd", '-':"lr", '7':"ld", '#':"", '.':""}

def doesTraceConnectInDir(chTrace, dr):
	### Whether trace with shape chTrace has a connection in dr (udlr)
	return dr in mpChTraceDrs[chTrace]

def drFollowTrace(chTrace, drIn):
	drs = mpChTraceDrs[chTrace]
	assert drOpposite(drIn) in drs
	if drs[0] == drOpposite(drIn):
		return drs[1]
	else:
		return drs[0]

def isTraceFromDr(xy, dr, mpXyTrace):
	xyT = xyFromXyDr(xy, dr)
	if xyT not in mpXyTrace:
		return False
	ch = mpXyTrace[xyT]
	if ch == '.':
		return None
	return doesTraceConnectInDir(ch, drOpposite(dr))

def cost(mp):
	mpChCost = {'|':2, '-':3, 'F':5, '7':7, 'L':11, 'J':13, '#':0, '.':0}

	cost = 0
	for y in range(mp.yMax):
		for x in range(mp.xMax):
			cost += mpChCost[mp[(x,y)]] * (1 + 1000 * x + y)

	return cost

def day9a(s):

	mpTrace = Mp(s)

	needsMore = True
	while needsMore:
		needsMore = False
		for xy,ch in mpTrace.mpXyCh.items():
			if ch != '.':
				continue

			# could be cleaner with new fns above

			u = isTraceFromDr(xy,'u',mpTrace)
			d = isTraceFromDr(xy,'d',mpTrace)
			l = isTraceFromDr(xy,'l',mpTrace)
			r = isTraceFromDr(xy,'r',mpTrace)

			cIn = sum(1 for d in (u,d,l,r) if d == True)
			assert cIn <= 2 # no T's according to rules
			if cIn == 2:
				ch = None
				if u == True and r == True:
					ch = 'L'
				elif u == True and d == True:
					ch = '|'
				elif u == True and l == True:
					ch = 'J'
				elif r == True and d == True:
					ch = 'F'
				elif r == True and l == True:
					ch = '-'
				elif d == True and l == True:
					ch = '7'
				else:
					assert False
				mpTrace[xy] = ch
				needsMore = True
				continue

			cNo = sum(1 for d in (u,d,l,r) if d == False)
			assert cNo <= 2 # must be at least 2 possibilities (no dead ends)
			if cNo == 2:
				ch = None
				if u == False and r == False:
					ch = '7'
				elif u == False and d == False:
					ch = '-'
				elif u == False and l == False:
					ch = 'F'
				elif r == False and d == False:
					ch = 'J'
				elif r == False and l == False:
					ch = '|'
				elif d == False and l == False:
					ch = 'L'
				else:
					assert False
				mpTrace[xy] = ch
				needsMore = True
				continue

	print(mpTrace)
	print(f"cost = {cost(mpTrace)}")


def getPoss(mpTrace, xy):
	assert mpTrace[xy] == '.'

	poss = set("|-F7LJ")

	chUp = mpTrace[(xy[0],xy[1]-1)]
	if chUp in "|F7":
		poss.discard('-')
		poss.discard('F')
		poss.discard('7')
	elif chUp != ".":
		poss.discard('|')
		poss.discard('L')
		poss.discard('J')

	chDown = mpTrace[(xy[0],xy[1]+1)] 
	if chDown in "|LJ":
		poss.discard('-')
		poss.discard('J')
		poss.discard('L')
	elif chDown != '.':
		poss.discard('|')
		poss.discard('F')
		poss.discard('7')

	chLeft = mpTrace[(xy[0]-1,xy[1])]
	if chLeft in "-FL":
		poss.discard('|')
		poss.discard('F')
		poss.discard('L')
	elif chLeft != '.':
		poss.discard('-')
		poss.discard('7')
		poss.discard('J')

	chRight = mpTrace[(xy[0]+1,xy[1])]
	if chRight in "-7J":
		poss.discard('|')
		poss.discard('7')
		poss.discard('J')
	elif chRight != '.':
		poss.discard('-')
		poss.discard('F')
		poss.discard('L')

	return poss

def fillTrivial(mpTrace, xyStart=None):

	setXyTest = set()
					
	if xyStart != None:
		for dr in "udlr":
			xy = xyFromXyDr(xyStart, dr)
			if mpTrace[xy] == '.':
				setXyTest.add(xy)
	else:
		for xy,ch in list(mpTrace.mpXyCh.items()):
			if ch == '.':
				setXyTest.add(xy)

	while setXyTest:
		xy = setXyTest.pop()
		if mpTrace[xy] != '.': # needed?
			continue

		poss = getPoss(mpTrace, xy)

		if len(poss) == 1:
			mpTrace[xy] = next(iter(poss))

			for dr in "udlr":
				xyT = xyFromXyDr(xy, dr)
				if mpTrace[xyT] == '.':
					setXyTest.add(xyT)

def day9a2(s):

	# better, and maybe more conducive to part B

	mpTrace = Mp(s, default = lambda: '#')

	fillTrivial(mpTrace)

	print(mpTrace)
	print(f"cost = {cost(mpTrace)}")

# day9a(test9)
# day9a2(test9)
# day9a2(input9)



class Island:
	### Set of connected unassigned locations ('.')

	def __init__(self, setXy):
		self.setXy = setXy
		self.edges = [] # can contain same edge multiple times if it loops back to same island

	def __repr__(self):
		return str(next(iter(self.setXy)))

class Edge:
	### Sequence of traces leading from one unassigned bit to another

	def __init__(self):
		self.xysEnds = () # start and end locations of last traces in edge
		self.islandsEnds = () # islands at start and end of edge
		self.l = 0 # number of traces in edge

	def __repr__(self):
		return str(self.xysEnds) + " " + str(self.l)

def findIslands(mpTrace):
	connector = Connector()

	for xy,ch in mpTrace.mpXyCh.items():
		if ch != '.':
			continue
		connector.ensure(xy)
		for d in "udlr":
			xyOther = xyFromXyDr(xy, d)
			if mpTrace[xyOther] == '.':
				connector.connect(xy, xyOther)

	islands = []

	for setXy in connector.groups():
		islands.append(Island(setXy))

	return islands

def followTraceToEnd(mpTrace, xyStart, drStart):
	xy = xyStart
	ch = mpTrace[xyStart]
	dr = drStart
	l = 1

	while True: # ?
		dr = drFollowTrace(ch, dr)
		xyNext = xyFromXyDr(xy, dr)
		ch = mpTrace[xyNext]
		if ch == '.':
			return xy,xyNext,l
		l += 1
		xy = xyNext

def findEdges(mpTrace, islands):
	mpXyIsland = {}
	for island in islands:
		for xy in island.setXy:
			mpXyIsland[xy] = island

	mpXyEdge = {}

	for island in islands:
		for xy in island.setXy:
			for dr in "udlr":
				xyStart = xyFromXyDr(xy, dr)
				if xyStart in mpXyEdge:
					continue # already found edge from other drection
				if xyStart not in mpTrace:
					continue # off edge of map
				chT = mpTrace[xyStart]
				if chT == '.':
					continue # in same island
				if not doesTraceConnectInDir(chT, drOpposite(dr)):
					continue # trace doesn't connect to island

				xyEnd,xyNext,l = followTraceToEnd(mpTrace, xyStart, dr)

				islandEnd = mpXyIsland[xyNext]

				edge = Edge()
				edge.xysEnds = (xyStart, xyEnd)
				edge.islandsEnds = (island, islandEnd)
				edge.l = l

				island.edges.append(edge)
				islandEnd.edges.append(edge)

				mpXyEdge[xyStart] = edge
				mpXyEdge[xyEnd] = edge


def findCycleBetweenIslands(mpTrace, islands):

	### https://en.wikipedia.org/wiki/Eulerian_path#Hierholzer's_algorithm

	# Must be all even for there to be an Eulerian cycle
	for island in islands:
		assert len(island.edges) & 1 == 0

	mpIslandFreeEdges = {}
	for island in islands:
		mpIslandFreeEdges[island] = list(island.edges)

	tour = []

	while len(mpIslandFreeEdges) > 0:
		islandStart = None

		if len(tour) == 0:
			islandStart = next(iter(mpIslandFreeEdges.keys()))
		else:
			iIslandStart = None
			for iIsland,(islandT,edgeT) in enumerate(tour):
				if islandT in mpIslandFreeEdges:
					iIslandStart = iIsland
					islandStart = islandT
					break
			assert islandStart != None
			tour = tour[iIslandStart:] + tour[:iIslandStart]

		island = islandStart
		while True:
			edges = mpIslandFreeEdges[island]
			edge = edges.pop()
			if len(edges) == 0:
				del mpIslandFreeEdges[island]

			islandNext = edge.islandsEnds[1] if edge.islandsEnds[0] == island else edge.islandsEnds[0]

			tour.append((island,edge))

			edgesNext = mpIslandFreeEdges[islandNext]
			edgesNext.remove(edge)
			if len(edgesNext) == 0:
				del mpIslandFreeEdges[islandNext]
		
			if islandNext == islandStart:
				break

		# B b C c A a
		# C d D e
		#         +-e-D
		#         |   |
		# A-a-B-b-C-d-+
		# |       | 
		# +-----c-+

	return tour


def day9b(s):
	mpTrace = Mp(s, default = lambda: '#')

	fillTrivial(mpTrace)
	print(mpTrace)

	islands = findIslands(mpTrace)

	if len(islands) == 0:
		print(f"done already cost = {cost(mpTrace)}") # not expected
		print(f"")
		return

	# for island in islands:
	# 	print(f"{list(island.setXy)}")

	findEdges(mpTrace, islands)
	for island in islands:
		print(f"{list(island.setXy)}, edges = {island.edges}")

	tour = findCycleBetweenIslands(mpTrace, islands)
	print(tour)

	mpIslandEdgePairs = defaultdict(list)
	for i in range(len(tour)):
		edgeIn = tour[i - 1][1]
		island = tour[i][0]
		edgeOut = tour[i][1]

		xyIn = edgeIn.xysEnds[0] if edgeIn.islandsEnds[0] == island else edgeIn.xysEnds[1]
		xyOut = edgeOut.xysEnds[0] if edgeOut.islandsEnds[0] == island else edgeOut.xysEnds[1]

		mpIslandEdgePairs[island].append((xyIn,xyOut))

	print(mpIslandEdgePairs)

	# at this point, could try to fill each island so that it connects the appropriate edges,
	#  but that's still sort of hard and additionally, it's not clear which end of loops to connect to
	# Abandoning this in favor of simpler connector-based solution below

	# print(mpTrace)
	# print(f"cost = {cost(mpTrace)}")

# day9b(test9)
# day9b(input9)


def printGroups(mpTrace, mpOrig, connector):
	mpXyId = {}
	mpXyRootId = {}
	id = "A"
	for xy,ch in mpTrace.mpXyCh.items():
		if ch == '#':
			continue
		xyRoot = connector.tRoot(xy)
		if xyRoot not in mpXyRootId:
			mpXyRootId[xyRoot] = id
			id = chr(ord(id) + 1)
		mpXyId[xy] = mpXyRootId[xyRoot]

	s = ""
	for y in range(mpTrace.yMax):
		if y > 0:
			s += '\n'
		for x in range(mpTrace.xMax):
			if (x,y) in mpXyId:
				id = mpXyId[(x,y)]
				if mpOrig[(x,y)] == '.':
					s += id.lower()
				else:
					s += id
			else:
				s += mpTrace[(x,y)]
	print(s,"\n")

def fillRecursive(mpTrace, xys, iXyStart, fills):			
	for iXy in range(iXyStart, len(xys)):
		xy = xys[iXy]
		if mpTrace[xy] != '.':
			continue

		poss = getPoss(mpTrace, xy)
		for ch in poss:
			mark = mpTrace.getMark()
			mpTrace[xy] = ch
			fillTrivial(mpTrace, xy)
			if fillRecursive(mpTrace, xys, iXy + 1, fills):
				if fills == None:
					return True
			mpTrace.undoToMark(mark)
		return False

	if fills != None:
		fills.append(mpTrace.getUndoStack())

	return True

def day9b2(s):
	mpTrace = Mp(s, default = lambda: '#')

	fillTrivial(mpTrace)
	# print(mpTrace, "\n")

	mpOrig = copy.deepcopy(mpTrace)

	# Fill completely, choosing arbitrarily when nothing is forced
	# BB works for tests, but not main input
	# Need to do some sort of search?

	islands = findIslands(mpTrace)

	for island in islands:
		mpTrace.clearUndo()
		xys = list(island.setXy)
		if not fillRecursive(mpTrace, xys, 0):
			print(mpOrig.__str__(xyYouAreHere = xys[0]), "\n")
			print(mpTrace.__str__(xyYouAreHere = xys[0]), "\n")
			assert False

	print(mpTrace, "\n")

	# Count number of connected loops
	
	connector = Connector()
	for xy,ch in mpTrace.mpXyCh.items():
		if ch == '#':
			continue
		for dr in "udlr":
			if doesTraceConnectInDir(ch, dr):
				xyOther = xyFromXyDr(xy,dr)
				connector.connect(xy, xyOther)

	# groups = connector.groups()

	printGroups(mpTrace, mpOrig, connector)

	# Merge separate loops by looking for 2x2 regions with two traces from each
	#  https://en.wikipedia.org/wiki/Vesicle_fusion

	while len(connector.groups()) > 1: # might work in 1 so could be if?
		# search for square block of adjacent groups to merge
		fFound = False
		for y in range(mpTrace.yMax - 1):
			for x in range(mpTrace.xMax - 1):
				if mpOrig[(x,y)] != '.' or mpOrig[(x+1,y)] != '.' or mpOrig[(x,y+1)] != '.' or mpOrig[(x+1,y+1)] != '.':
					continue
				xyRoot00 = connector.tRoot((x,y))
				xyRoot11 = connector.tRoot((x+1,y+1))
				if xyRoot00 == xyRoot11:
					continue
				xyRoot10 = connector.tRoot((x+1,y))
				xyRoot01 = connector.tRoot((x,y+1))
				if xyRoot00 == xyRoot10 and xyRoot01 == xyRoot11:
					sTop = mpTrace[(x,y)] + mpTrace[(x+1,y)]
					# JL LJ -- -J L- 
					sBottom = mpTrace[(x,y+1)] + mpTrace[(x+1,y+1)]
					# 7F F7 -- F- -7
					# if sTop == "JL" or sBottom == "7F":
					# 	continue
					sTopNew = {"JL":"||", "LJ":"||", "--":"7F", "-J":"7|", "L-":"|F"}[sTop]
					sBottomNew = {"7F":"||", "F7":"||", "--":"JL", "F-":"|L", "-7":"J|"}[sBottom]
					mpTrace[(x,y)] = sTopNew[0]
					mpTrace[(x+1,y)] = sTopNew[1]
					mpTrace[(x,y+1)] = sBottomNew[0]
					mpTrace[(x+1,y+1)] = sBottomNew[1]
					connector.connect((x,y),(x,y+1))
					fFound = True
				elif xyRoot00 == xyRoot01 and xyRoot10 == xyRoot11:
					sLeft = mpTrace[(x,y)] + mpTrace[(x,y+1)]
					# J 7 | | 7
					# 7 J | J |
					sRight = mpTrace[(x+1,y)] + mpTrace[(x+1,y+1)]
					# L F | | F
					# F L | L |
					# if sLeft == "J7" or sRight == "LF":
					# 	continue
					sLeftNew = {"J7":"--", "7J":"--", "||":"JF", "|J":"L-", "7|":"-F"}[sLeft]
					sRightNew = {"LF":"--", "FL":"--", "||":"J7", "|L":"J-", "F|":"-7"}[sRight]
					mpTrace[(x,y)] = sLeftNew[0]
					mpTrace[(x,y+1)] = sLeftNew[1]
					mpTrace[(x+1,y)] = sRightNew[0]
					mpTrace[(x+1,y+1)] = sRightNew[1]
					connector.connect((x,y),(x+1,y))
					fFound = True
				if fFound:
					break
			if fFound:
				break
		if not fFound:
			print(mpTrace, "\n")
			printGroups(mpTrace, mpOrig, connector)
			assert False
		# print(mpTrace, "\n")
		# printGroups(mpTrace, mpOrig, connector)

	print(mpTrace, "\n")
	print(f"cost = {cost(mpTrace)}")

# day9b2(test9)
# day9b2(test9b)
# day9b2(input9)

def connectTraces(mpTrace, connector):
	for xy,ch in mpTrace.mpXyCh.items():
		for dr in mpChTraceDrs[ch]:
			connector.connect(xy, xyFromXyDr(xy,dr))

def day9b3(s):
	mpTrace = Mp(s, default = lambda: '#')

	fillTrivial(mpTrace)
	# print(mpTrace, "\n")

	mpOrig = copy.deepcopy(mpTrace)

	# Find connected "islands" of unassigned cells
	islands = findIslands(mpTrace)

	# Find every possible fill for each island
	mpIslandFills = {}
	for island in islands:
		mpTrace.clearUndo()
		fills = []
		mpIslandFills[island] = fills
		fillRecursive(mpTrace, list(island.setXy), 0, fills)
		if len(fills) == 0:
			assert False

	# print(mpTrace, "\n")

	# Count number of connected loops
	
	islandsOrig = islands
	islands = sorted(islandsOrig, key=lambda island: len(mpIslandFills[island]))

	for i,island in enumerate(islands):
		print(f"{i}: island with {len(island.setXy)} elems has {len(mpIslandFills[island])} fills")

	iterIslands = None

	iPass = 0
	iIsland = 0

	connector = Connector()

	while True:
		connector.disconnectAll()
		connectTraces(mpTrace, connector)
		if connector.numGroups() <= 1:
			break

		# printGroups(mpTrace, mpOrig, connector)
		print(f"pass {iPass}: island {iIsland}/{len(islands)}: {connector.numGroups()} groups")

		if iterIslands == None:
			iterIslands = iter(islands)
		island = next(iterIslands, None)
		iIsland += 1
		if island == None:
			iterIslands = iter(islands)
			iPass += 1
			iIsland = 0
			island = next(iterIslands, None)

		nBest = None
		fillBest = None
		mpTrace.clearUndo()
		for fill in mpIslandFills[island]:
			mark = mpTrace.getMark()
			mpTrace.redo(fill)
			connector.disconnectAll()
			connectTraces(mpTrace, connector)
			n = connector.numGroups()
			if fillBest == None or n < nBest:
				fillBest = fill
				nBest = n
				if n == 1:
					print(f"cost = {cost(mpTrace)}") # just in case
					break
			mpTrace.undoToMark(mark)
		assert fillBest
		mpTrace.redo(fillBest)

	print(mpTrace, "\n")
	print(f"cost = {cost(mpTrace)}")

# day9b3(test9)
# day9b3(test9b)
day9b3(input9)
