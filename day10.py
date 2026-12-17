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
from input10 import *

test10="""###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""



def day10a(s):
	total = 1
	for lines in s.split("\n\n"):
		grid = Mp(lines)
		mpXyDist = {}

		robots = []

		# Find robots and replace them with spaces
		for xy,ch in grid.mpXyCh.items():
			if ch == '@':
				robots.append(xy)
				grid[xy] = '.'
		print(robots)

		# Djikstra out from each shelter
		for xyStart,ch in grid.mpXyCh.items():
			if ch != 'S':
				continue
			front = [(xyStart,0,None)]
			while front:
				(xy,dist,drGrad) = front.pop(0) # BB use queue instead?
				if xy not in mpXyDist or dist < mpXyDist[xy]:
					mpXyDist[xy] = dist
					for dr in "udlr":
						xyT = xyFromXyDr(xy,dr)
						if grid[xyT] == '.':
							front.append((xyT,dist+1,drOpposite(dr)))

		for xy in robots:
			print(f"{xy} dist {mpXyDist[xy]} from nearest S")
		cStep = sum(map(lambda xy: mpXyDist[xy], robots))
		total *= cStep

	print(f"total = {total}")

# day10a(test10)
# day10a(input10)


def day10b(s):
	total = 1
	for lines in s.split("\n\n"):
		grid = Mp(lines)
		mpXyDist = {}

		robots = []

		# Find robots and replace them with spaces
		for xy,ch in grid.mpXyCh.items():
			if ch == '@':
				robots.append(xy)
				grid[xy] = '.'
		robots = tuple(robots)
		print(robots)

		# Djikstra out from each shelter
		for xyStart,ch in grid.mpXyCh.items():
			if ch != 'S':
				continue
			grid[xyStart] = '.'
			front = [(xyStart,0,None)]
			while front:
				(xy,dist,drGrad) = front.pop(0) # BB use queue instead?
				if xy not in mpXyDist or dist < mpXyDist[xy]:
					mpXyDist[xy] = dist
					for dr in "udlr":
						xyT = xyFromXyDr(xy,dr)
						if grid[xyT] == '.':
							front.append((xyT,dist+1,drOpposite(dr)))

		mpRobotsCStep = defaultdict(lambda : 1000000000)
		mpRobotsCStep[robots] = 0
		counter = itertools.count()
		maxDist = max(map(lambda xy: mpXyDist[xy], robots))
		fringe = [(0 + maxDist, next(counter), maxDist, robots, 0)]
		while True:
			f,c,h,robots,cStep = heapq.heappop(fringe)
			if h == 0:
				break

			for dr in "udlr":
				robotsT = list(robots)
				for iRobot in range(len(robotsT)):
					xyT = xyFromXyDr(robotsT[iRobot],dr)
					if grid[xyT] == '.':
						robotsT[iRobot] = xyT
				robotsT = tuple(robotsT)
				if robotsT == robots:
					continue
				if cStep + 1 < mpRobotsCStep[robotsT]:
					mpRobotsCStep[robotsT] = cStep + 1
					maxDist = max(map(lambda xy: mpXyDist[xy], robotsT))
					n = (cStep + 1 + maxDist, next(counter), maxDist, robotsT, cStep + 1)
					heapq.heappush(fringe, n)
		
		print(cStep)
		total *= cStep

	print(f"total = {total}")

# day10b(test10)
day10b(input10)
