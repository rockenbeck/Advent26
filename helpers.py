from collections import defaultdict

class Mp:
	### Helper class to read a rectangular ASCII map
	# BB rename - mp already means something in the Hungarian I sometimes use. Grid?

	def __init__(self, s, default=None):
		self.mpXyCh = {}
		self.default = default
		self.undoStack = []

		y = 0
		for line in s.split('\n'):
			if not line:
				continue # ignore blank lines
			x = 0
			for ch in line:
				self.mpXyCh[(x,y)] = ch
				x += 1
			self.xMax = x
			y += 1
		self.yMax = y

	def __getitem__(self, xy):
		if xy[0] < 0 or xy[0] >= self.xMax or xy[1] < 0 or xy[1] >= self.yMax:
			return self.default()
		return self.mpXyCh[xy]

	def __setitem__(self, xy, ch):
		if xy[0] < 0 or xy[0] >= self.xMax or xy[1] < 0 or xy[1] >= self.yMax:
			assert(false)
		self.undoStack.append((xy, self.mpXyCh[xy], ch))
		self.mpXyCh[xy] = ch

	def getMark(self):
		return len(self.undoStack)

	def undoToMark(self, mark):
		while len(self.undoStack) > mark:
			xy,chFrom,chTo = self.undoStack.pop()
			self.mpXyCh[xy] = chFrom

	def undo(self):
		if self.undoStack:
			self.undoToMark(len(self.undoStack) - 1)
		else:
			assert False

	def clearUndo(self):
		self.undoStack = []

	def getUndoStack(self, markStart = 0):
		return self.undoStack[markStart:]

	def redo(self, stack):
		for xy,chFrom,chTo in stack:
			self[xy] = chTo # appends to undo stack

	def __contains__(self, xy):
		return xy in self.mpXyCh

	def __str__(self, xyYouAreHere=None):
		s = ""
		for y in range(self.yMax):
			if y > 0:
				s += '\n'
			for x in range(self.xMax):
				if xyYouAreHere and (x,y) == xyYouAreHere:
					s += "*"
					continue
				s += self[(x,y)]
		return s



class Connector():
	### Helper to find connected groups in a graph

	def __init__(self):
		self.mpTTOther = {}
		
	def tRoot(self, t):
		### internal method
		self.ensure(t)
		tOther = self.mpTTOther[t]
		if tOther == t:
			return t
		tRoot = self.tRoot(tOther)
		self.mpTTOther[t] = tRoot
		return tRoot

	def ensure(self, t):
		### Add an element without connecting it to anything
		if t not in self.mpTTOther:
			self.mpTTOther[t] = t

	def connect(self, t, tOther):
		### Connect two elements into the same group
		tRoot = self.tRoot(t)
		tRootOther = self.tRoot(tOther)
		self.mpTTOther[tRoot] = tRootOther

	def disconnectAll(self):
		### Disconnect all elements, but leave them in connector
		###  The hope is that this might be much faster
		
		for t in self.mpTTOther.keys():
			self.mpTTOther[t] = t

	def groups(self):
		### All elements, grouped together as an iterator over sets
		mpTRootSetT = defaultdict(set)
		for t in self.mpTTOther.keys():
			mpTRootSetT[self.tRoot(t)].add(t)
		return mpTRootSetT.values()

	def numGroups(self):
		### Just the count, without the members
		setRoots = set()
		for t in self.mpTTOther.keys():
			setRoots.add(self.tRoot(t))
		return len(setRoots)



# direction-related helpers
# I think I had a better version of this in a past year

def xyFromXyDr(xy, dr):
	if dr == 'u':
		return (xy[0],xy[1]-1)
	if dr == 'd':
		return (xy[0],xy[1]+1)
	if dr == 'l':
		return (xy[0]-1,xy[1])
	if dr == 'r':
		return (xy[0]+1,xy[1])
	assert False

def drOpposite(dr):
	if dr == 'u':
		return 'd'
	elif dr == 'd':
		return 'u'
	elif dr == 'l':
		return 'r'
	elif dr == 'r':
		return 'l'
	else:
		assert False
