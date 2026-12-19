import re
from collections import defaultdict
from collections import deque
import sys
import random
import math
import copy
import numpy as np
import heapq
import itertools

from helpers import *
from input12 import *

test12="""Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""


class Room:
	def __init__(self, name, level, mpDoorPaths):
		self.name = name
		self.level = level
		self.mpDoorPaths = mpDoorPaths # (xLocal,yLocal) => [((xExit, yExit), dist),...]

	def __repr__(self):
		return self.name + ":" + str(self.level)

	# @classmethod
	# def fromString(s):
	# 	room = Room(name, 0, doors)
	# 	return room
 
def printRooms(rooms):
	for room in rooms:
		print(room)
		for xy,paths in room.mpDoorPaths.items():
			for path in paths:
				print(f"  door at {xy} paths to exit at {path[0]} with length {path[1]}")

def day12a(s,levelMost = 9):
	# Parse input

	xMax,yMax = None,None
	mpNameGridRecursive = {}
	mpNameGridMundane = {}

	for sRoom in s.split("\n\n\n"):
		sDesc,sRecursive,sMundane = sRoom.split("\n\n")

		# BB why the heck doesn't this work?
		# mDesc = re.match(r'^Room\: \"(.+)\"\:$', sDesc)
		# mDesc = re.match(r'^Room\: \"(.+)\"', sDesc)
		# name = mDesc.group(1)
		name = sDesc.split(' ')[1].strip('":') # gag me

		gridRecursive = Mp(sRecursive, None)
		gridMundane = Mp(sMundane, None)

		if xMax == None:
			xMax = gridMundane.xMax
			yMax = gridMundane.yMax
		assert gridMundane.xMax == xMax
		assert gridMundane.yMax == yMax
		assert gridRecursive.xMax == xMax
		assert gridRecursive.yMax == yMax

		mpNameGridRecursive[name] = gridRecursive
		mpNameGridMundane[name] = gridMundane

	rooms = [] # map (name,level) to room

	# Built rooms + paths for bottom level (0)

	for name,grid in mpNameGridMundane.items():
		mpDoorPaths = {} # (xLocal, yLocal) => ((xExit, yExit), dist)

		# BB assuming one door in middle of each side -- could be more general
		for xDoor,yDoor in [(xMax//2,0), (xMax//2,yMax-1), (0,yMax//2), (xMax-1,yMax//2)]:
			paths = []
			mpXyDist = {(xDoor,yDoor):0}
			fringe = deque()
			fringe.append((xDoor,yDoor))
			while fringe:
				xy = fringe.popleft()
				for dr in "udlr":
					xyT = xyFromXyDr(xy,dr)
					if xyT in grid.mpXyCh.keys(): # BB ick
						if grid[xyT] == '.':
							if xyT not in mpXyDist:
								mpXyDist[xyT] = mpXyDist[xy] + 1
								fringe.append(xyT)
					else: # off edge
						if xy[0] != xDoor or xy[1] != yDoor:
							paths.append((xyT, mpXyDist[xy] + 1))
			if paths:
				mpDoorPaths[(xDoor,yDoor)] = paths

		room = Room(name, 0, mpDoorPaths)
		rooms.append(room)

	printRooms(rooms)

	mpNameLevelRoom = {}
	for room in rooms:
		mpNameLevelRoom[(room.name,room.level)] = room

	# Build rooms + paths for higher levels from lower levels

	for level in range(1,levelMost+1):
		xMaxRoom = xMax ** (level + 1)
		yMaxRoom = yMax ** (level + 1)
		xMaxSub = xMax ** level
		yMaxSub = yMax ** level
		
		for name,grid in mpNameGridRecursive.items():
			if level==levelMost and name!="T": # only do final T for top level
				continue

			mpDoorPaths = {} # (xLocal, yLocal) => ((xExit, yExit), dist)

			# find doors along edges
			doors = []
			assert xMax==yMax # for following hacky edge iter
			for iEdge in range(xMax-1):
				for xyTemplate in ((iEdge,0), (xMax-1-iEdge, yMax-1), (0,yMax-1-iEdge), (xMax-1,iEdge)):
					# BB would be more clear to use ij to index within template
					#  and xy for position within expanded room?

					nameTemplate = grid[xyTemplate]
					roomSub = mpNameLevelRoom[(nameTemplate,level-1)]
					for xySub in roomSub.mpDoorPaths.keys():
						xyDoor = (xyTemplate[0] * xMaxSub + xySub[0], xyTemplate[1] * yMaxSub + xySub[1])

						# BB only need ones starting on left for last level
						if xyDoor[0] == 0 or xyDoor[0] == xMaxRoom-1 or xyDoor[1] == 0 or xyDoor[1] == yMaxRoom-1:
							doors.append(xyDoor)

			# find shortest paths from each door
			for xyDoor in doors:
				mpXyDist = {xyDoor:0}
				fringe = deque() # BB heapq better
				fringe.append(xyDoor)
				exits = set()
				while fringe:
					xy = fringe.popleft()
					if xy[0] < 0 or xy[0] >= xMaxRoom or xy[1] < 0 or xy[1] >= yMaxRoom:
						exits.add(xy)
					else:
						xyTemplate = (xy[0] // xMaxSub, xy[1] // yMaxSub)
						xySub = (xy[0] - xyTemplate[0] * xMaxSub, xy[1] - xyTemplate[1] * yMaxSub)
						nameTemplate = grid[xyTemplate]
						roomSub = mpNameLevelRoom[(nameTemplate,level-1)]
						if xySub not in roomSub.mpDoorPaths:
							continue
						paths = roomSub.mpDoorPaths[xySub]
						for xySubNext,dist in paths:
							xyNext = (xyTemplate[0] * xMaxSub + xySubNext[0], xyTemplate[1] * yMaxSub + xySubNext[1])

							distNext = mpXyDist[xy] + dist
							if xyNext not in mpXyDist or distNext < mpXyDist[xyNext]:
								mpXyDist[xyNext] = distNext
								fringe.append(xyNext)
				
				# build paths from exits
				pathsNew = []
				for xyExit in exits:
					# don't exit out the way we came it
					if abs(xyExit[0] - xyDoor[0]) > 1 or abs(xyExit[1] - xyDoor[1]) > 1:
						pathsNew.append((xyExit, mpXyDist[xyExit]))

				if pathsNew:
					mpDoorPaths[xyDoor] = pathsNew

			room = Room(name, level, mpDoorPaths)
			mpNameLevelRoom[(name,level)] = room

		if level == levelMost:
			roomsLevel = [mpNameLevelRoom[("T", levelMost)]]
		else:
			roomsLevel = map(lambda room: mpNameLevelRoom[(room.name, level)], rooms)
		printRooms(roomsLevel)
		print()

	roomFinal = mpNameLevelRoom[("T", levelMost)]

	# Find shortest path beginning on left and ending on right

	distShortest = None
	xMaxT = xMax ** (levelMost + 1)
	for xyDoor,paths in roomFinal.mpDoorPaths.items():
		if xyDoor[0] != 0:
			continue
		for xyExit,dist in paths:
			if xyExit[0] != xMaxT:
				continue
			if distShortest == None or dist < distShortest:
				distShortest = dist

	print(f"shortest path has len {distShortest-1}")	
		
# day12a(test12,levelMost=1)
# day12a(test12)
day12a(input12)

