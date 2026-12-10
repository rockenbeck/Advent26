import re
from collections import defaultdict
import sys
import random
import math
import numpy as np

from input3 import *

test3=""".##..
.##.#
.....
#.##.
..##."""

test3="""#######
#######
#######
#######
#######
#######
#######"""

def day3a(s):

	trees = set()

	y = 0
	for line in s.split('\n'):
		x = 0
		for ch in line:
			if ch=='#':
				trees.add((x,y))
			x += 1
		xMax = x
		y += 1
	yMax = y

	cSquares = 0

	for (x,y) in trees:
		for d in range(1,min(yMax-y, xMax-x)):
			if (x+d,y) in trees and (x,y+d) in trees and (x+d,y+d) in trees:
				cSquares += 1

	print(f"{cSquares} squares")

# day3a(test3)
# day3a(input3)



def day3b(s):

	trees = set()

	y = 0
	for line in s.split('\n'):
		x = 0
		for ch in line:
			if ch=='#':
				trees.add((x,y))
			x += 1
		xMax = x
		y += 1
	yMax = y

	cSquares = 0

	for (x,y) in trees:
		for dX in range(1,xMax-x):
			for dY in range(0,yMax-y):
				if (x+dX,y+dY) in trees and (x+dX-dY,y+dY+dX) in trees and (x-dY,y+dX) in trees:
					cSquares += 1

	print(f"{cSquares} squares")

# day3b(test3)
day3b(input3)

