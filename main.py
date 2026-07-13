from enum import Enum

relations = {
    0: {
        "o": {4, 5},
        "n": set(),
        "c": {1, 7},
        "t": {3, 4, 5},
        "B": False,
        "L": False
    },
    1: {
        "o": {7},
        "n": {2},
        "c": {0},
        "t": {4, 5, 6},
        "B": True,
        "L": True
    },
    2: {
        "o": {6, 7},
        "n": {1, 3},
        "c": set(),
        "t": {5, 6, 7},
        "B": True,
        "L": True
    },
    3: {
        "o": {6},
        "n": {2},
        "c": {4},
        "t": {0, 6, 7},
        "B": True,
        "L": True
    },
    4: {
        "o": {0},
        "n": {5},
        "c": {3},
        "t": {0, 1, 7},
        "B": True,
        "L": False
    },
    5: {
        "o": {0},
        "n": {4},
        "c": {6},
        "t": {0, 1, 2},
        "B": True,
        "L": False
    },
    6: {
        "o": {2, 3},
        "n": {7},
        "c": {5},
        "t": {1, 2, 3},
        "B": False,
        "L": True
    },
    7: {
        "o": {1, 2},
        "n": {6},
        "c": {3},
        "t": {2, 3, 4},
        "B": False,
        "L": True
    }
}

def customItemGetter(itemsToGet, iterable):
    itemsToReturn = []
    for i in itemsToGet:
        itemsToReturn.append(iterable[i])
    return itemsToReturn

def chooseRandomSetElement(inputSet):
    return list(inputSet)[0]

class PieceColour(Enum):
    WHT = 0
    PNK = 1
    YEL = 2
    ORN = 3
    RED = 4
    GRN = 5
    BLU = 6
    BLK = 7


class Space():
    def __init__(self, index):
        self.index = index
        self.oppositeTo = set()
        self.nextTo = set()
        self.cornerTo = set()
        self.twoSpacesAwayFrom = set()
        self.notNextToNotOpposite = set()
        self.boomerangGroup = False
        self.longSide = False
    
    def __repr__(self):
        return f"S{self.index}"

    def __str__(self):
        return f"S{self.index}"

POSSIBLECONSTRAINTS = {"free", "B", "notB", "L", "notL", "nextTo", "opposite", "cornerWith", "notNextToNotOpposite", "sameConstraintAs", "oppositeConstraintTo"}

class Piece():
    def __init__(self, colour, board):
        self.colour = colour
        self.board = board
        self.constraintReferredPiece = None
        self.constraintType = None
        self.invertConstraint = False  # True if constraint is broken exactly when it would normally be fulfilled

    def constraintNotBroken(self, boardState, assignedSpace=None):
        if assignedSpace == None:
            assignedSpace = boardState.findPiece(self)
        referredPieceSpace = boardState.findPiece(self.constraintReferredPiece)
        if assignedSpace == None:
            return True
        match self.constraintType:
            case "free":
                return not self.invertConstraint
            case "B":
                return self.invertConstraint != assignedSpace.boomerangGroup
            case "notB":
                return self.invertConstraint == assignedSpace.boomerangGroup
            case "L":
                return self.invertConstraint != assignedSpace.longSide
            case "notL":
                return self.invertConstraint == assignedSpace.longSide
        # following consraints all take a reference, so check if referredPiece is even placed
        if referredPieceSpace == None:
            return True
        match self.constraintType:
            case "nextTo":
                return self.invertConstraint != referredPieceSpace in assignedSpace.nextTo
            case "opposite":
                return self.invertConstraint != referredPieceSpace in assignedSpace.oppositeTo
            case "cornerWith":
                return self.invertConstraint != referredPieceSpace in assignedSpace.cornerTo
            case "notNextToNotOpposite":
                return self.invertConstraint != referredPieceSpace in assignedSpace.notNextToNotOpposite


    def __repr__(self):
        return str(self.colour.name)

    def __str__(self):
        return str(self.colour.name)


class Board():
    def __init__(self):
        self.spaces = []
        self.pieces = {}
        for i in range(8):
            self.spaces.append(Space(i))
            self.pieces[PieceColour(i)] = Piece(PieceColour(i), self)
        for i in range(8):
            self.spaces[i].oppositeTo           = customItemGetter(relations[i]["o"], self.spaces)
            self.spaces[i].nextTo               = customItemGetter(relations[i]["n"], self.spaces)
            self.spaces[i].cornerTo             = customItemGetter(relations[i]["c"], self.spaces)
            self.spaces[i].twoSpacesAwayFrom    = customItemGetter(relations[i]["t"], self.spaces)
            self.spaces[i].notNextToNotOpposite = set(self.spaces).difference(self.spaces[i].nextTo, self.spaces[i].oppositeTo, {self.spaces[i]})
            self.spaces[i].boomerangGroup       = relations[i]["B"]
            self.spaces[i].longSide             = relations[i]["L"]
    
    def parseConstraints(self, inputStr):
        for line in inputStr.split(", "):
            tokens = line.split(" ")
            if tokens[1] not in POSSIBLECONSTRAINTS:
                    raise ValueError(line)
            if len(tokens) == 2:
                pieceA = PieceColour[tokens[0]]
                self.pieces[pieceA].constraintType = tokens[1]
            elif len(tokens) == 3:
                pieceA = PieceColour[tokens[0]]
                pieceB = PieceColour[tokens[2]]
                self.pieces[pieceA].constraintType = tokens[1]
                self.pieces[pieceA].constraintReferredPiece = self.pieces[pieceB]
            else:
                raise ValueError(line)
            self._solveReferentialConstraints()

    def _solveReferentialConstraints(self):
        for piece in self.pieces.values():
            if piece == piece.constraintReferredPiece:  # self-referential rule, becomes free
                piece.constraintType = "free"
                piece.constraintReferredPiece = None
                continue
            counter = 0
            while piece.constraintType in ("sameConstraintAs", "oppositeConstraintTo"):
                if piece.constraintType == "oppositeConstraintTo":
                    piece.invertConstraint = not piece.invertConstraint
                piece.constraintType = piece.constraintReferredPiece.constraintType
                piece.constraintReferredPiece = piece.constraintReferredPiece.constraintReferredPiece
                counter += 1
                if counter > 8:
                    raise RecursionError("Rules self-reference!")

    def solve(self, currentSolution=None):
        if currentSolution == None:
            currentSolution = BoardState(self)
        elif currentSolution.isValidSolution():
            return {currentSolution}

        nextSolutions = set()
        emptySpace = currentSolution.getRandomUnassignedSpace()
        for piece in currentSolution.unassignedPieces():
            nextSolution = currentSolution.getCopy()
            nextSolution.assignment[emptySpace] = piece
            if nextSolution.noConstraintViolations():
                nextSolutions.add(nextSolution)
        
        solutions = set()
        for nextSolution in nextSolutions:
            solutions.update(self.solve(nextSolution))
        return solutions


class BoardState():
    def __init__(self, board):
        self.board = board
        self.assignment = {space: None for space in self.board.spaces}
    
    def getCopy(self):
        newBoard = BoardState(self.board)
        newBoard.assignment = {space: piece for space, piece in self.assignment.items()}
        return newBoard

    def setBoardState(self, assignmentNames):
        assert(len(assignmentNames) == 8)
        for i, colour in enumerate(assignmentNames):
            if type(colour) == str:
                self.assignment[self.board.spaces[i]] = self.board.pieces[PieceColour[colour]]
            elif type(colour) in (PieceColour, int):
                self.assignment[self.board.spaces[i]] = self.board.pieces[colour]
            else:
                raise ValueError(colour)

    def isSameBoardState(self, otherBoardState):
        for space in self.board.spaces:
            index = space.index
            if self.assignment[space].colour != otherBoardState.assignment[otherBoardState.board.spaces[index]].colour:
                return False
        return True

    def pprint(self):
        fillChars = []
        ORDER = [3, 2, 1, 4, 0, 5, 6, 7]
        for space in self.board.spaces:
            if self.assignment[space] == None:
                fillChars.append("   ")
            else:
                fillChars.append(str(self.assignment[space]))
        print('''  ┌──[%s]──[%s]──[%s]──┐
  │ B                     │
[%s]                     │
  │                     [%s]
[%s]                     │
  │                       │
  └─────[%s]───[%s]─────┘
''' % tuple([fillChars[i] for i in ORDER]))

    def unassignedPieces(self):
        return set(self.board.pieces.values()).difference(self.assignment.values())
    
    def unassignedSpaces(self):
        return set(self.board.spaces).difference([k for k,v in self.assignment.items() if v != None])

    def getRandomUnassignedSpace(self):
        return chooseRandomSetElement(self.unassignedSpaces())

    def findPiece(self, piece):
        if piece == None:
            return None
        if piece in self.assignment.values():
            for space, assignedPiece in self.assignment.items():
                if piece == assignedPiece:
                    return space
        return None
    
    def noConstraintViolations(self):
        for space, piece in self.assignment.items():
            if piece == None:
                continue
            if not piece.constraintNotBroken(self, space):  # constraint broken
                return False
        return True
    
    def fullyPopulatedBoard(self):
        for piece in self.assignment.values():
            if piece == None:
                return False
        return True
    
    def isValidSolution(self):
        return self.noConstraintViolations() and self.fullyPopulatedBoard()


if __name__ == "__main__":
    board = Board()
    board.parseConstraints("WHT cornerWith ORN, PNK notL, YEL notNextToNotOpposite ORN, ORN nextTo PNK, RED cornerWith PNK, GRN oppositeConstraintTo PNK, BLU B, BLK notL")
    solutions = board.solve()

    if len(solutions) == 0:
        print("0 solutions found!")
    else:
        print(f"{len(solutions)} solutions found! example:\n")
        chooseRandomSetElement(solutions).pprint()

    mattiSolution = BoardState(board)
    mattiSolution.setBoardState(["BLK", "BLU", "YEL", "RED", "PNK", "ORN", "WHT", "GRN"])
    for solution in solutions:
        if mattiSolution.isSameBoardState(solution):
            print("Matti's solution found!")
            break