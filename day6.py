import re
from collections import defaultdict
import sys
import random
import math
import numpy as np

from input6 import *

test6="""7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

class Graph:
	def __init__(self):
		self.mpIdAidConn = defaultdict(list)

	def connect(self, idA, idB):
		aidConnA = self.mpIdAidConn[idA]
		if idB not in aidConnA:
			aidConnA.append(idB)
		aidConnB = self.mpIdAidConn[idB]
		if idA not in aidConnB:
			aidConnB.append(idA)

	def neighbors(self, id):
		return self.mpIdAidConn[id]

	def completeSquare2(self, idA, idB, exclude):
		# return (idC,idD) which complete square with idA, idB, but not the ids in exclude

		for idC in self.neighbors(idB):
			if idC in exclude:
				continue
			for idD in self.neighbors(idC):
				if idD in exclude: # maybe not necessary?
					continue
				for idATest in self.neighbors(idD):
					if idATest == idA:
						return (idC, idD)
		return None
					
	def completeSquare3(self, idA, idB, idC):
		# return idD which complete square with idA, idB, idC

		for idD in self.neighbors(idC):
			if idD == idB:
				continue
			for idATest in self.neighbors(idD):
				if idATest == idA:
					return idD
		return None

def day6a(s):

	graph = Graph()

	for line in s.split('\n'):
		sIdA,sIds = line.split('-')
		idA = int(sIdA)
		for sIdB in sIds.split(','):
			idB = int(sIdB)
			graph.connect(idA, idB)

	ids = sorted(graph.mpIdAidConn.keys(), key=lambda id: len(graph.neighbors(id)))

	for id in ids:
		ns = graph.neighbors(id)
		assert(len(ns) == 2 or len(ns) == 3 or len(ns) == 4)

	mpXyId = {}

	# Arbitrarily choose one of the ids with two connections as the upper-left corner (0,0),
	#  and one of its neighbors as the one to the right

	assert(len(graph.neighbors(ids[0])) == 2) # else not a grid
	mpXyId[(0,0)] = ids[0]
	mpXyId[(1,0)] = graph.neighbors(ids[0])[0]

	idsPlaced = [mpXyId[(0,0)], mpXyId[(1,0)]]
	x,y = 0,0
	while True:
		# try to build downwards in leftmost column
		n = graph.completeSquare2(mpXyId[(x,y)], mpXyId[(x+1,y)], idsPlaced)
		if n == None:
			break
		mpXyId[(x+1,y+1)] = n[0]
		mpXyId[(x,y+1)] = n[1]
		idsPlaced.extend(n)
		y += 1
	yMax = y+1

	while True:
		# Start a new column
		x += 1
		y = 0

		n = graph.completeSquare2(mpXyId[(x,y+1)], mpXyId[(x,y)], idsPlaced)
		if n == None:
			break
		mpXyId[(x+1,y)] = n[0]
		mpXyId[(x+1,y+1)] = n[1]
		idsPlaced.extend(n)
		y += 1
		while y+1 < yMax:
			idD = graph.completeSquare3(mpXyId[(x,y+1)], mpXyId[(x,y)], mpXyId[(x+1,y)])
			assert(idD != None)
			mpXyId[(x+1,y+1)] = idD
			idsPlaced.append(idD)
			y += 1

	xMax = x+1

	assert(len(ids) == xMax * yMax)
	assert(len(idsPlaced) == xMax * yMax)

	# sOut = ""
	# for y in range(yMax):
	# 	for x in range(xMax):
	# 		sOut += str(mpXyId[(x,y)]) + " "
	# 	sOut += '\n'
	# print(sOut)

	assert(xMax & 1)
	assert(yMax & 1)
	print(f"middle id = {mpXyId[((xMax - 1)//2, (yMax - 1)//2)]}")

	mpIdXy = {}
	for xy,id in mpXyId.items():
		mpIdXy[id] = xy

	# ought to just do all this with NumPy

	x1,y1 = mpIdXy[1]
	x2,y2 = mpIdXy[2]
	x3,y3 = mpIdXy[3]

	dx12,dy12 = x2-x1,y2-y1
	sXy212 = dx12 * dx12 + dy12 * dy12
	dx13,dy13 = x3-x1,y3-y1
	sXy213 = dx13 * dx13 + dy13 * dy13
	print((dx12,dy12),(dx13,dy13))

	a1,b1 = 47,30
	a2,b2 = 29,59
	a3,b3 = 56,35

	da12,db12 = a2-a1,b2-b1
	# sAb212 = da12*da12 + db12*db12
	da13,db13 = a3-a1,b3-b1
	# sAb213 = da13*da13 + db13*db13
	print((da12,db12),(da13,db13))

	x2026,y2026 = mpIdXy[2026]
	print(((x2026 - x1), (y2026 - y1)))

	# Something is wrong with this math -- maybe assuming orthogonal bases
	# Should do matrix inverse
	# i2026 = ((x2026 - x1) * dx12 + (y2026 - y1) * dy12) / sXy212 
	# j2026 = ((x2026 - x1) * dx13 + (y2026 - y1) * dy13) / sXy213
	# print((i2026,j2026))
	# # print((i2026 * dx12 + j2026 * dx13, i2026 * dx12 + j2026 * dy13))
	# a2026 = a1 + i2026 * da12 + j2026 * da13
	# b2026 = b1 + i2026 * db12 + j2026 * db13

	# I can see by inspection that it needs to use -y,x
	a2026,b2026 = a1 - (y2026 - y1),b1 + (x2026 - x1)

	print((a2026,b2026))

# day6a(test6)
day6a(input6)

