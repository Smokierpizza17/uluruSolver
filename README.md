# uluruSolver

Solves the board game [Uluru](https://boardgamegeek.com/boardgame/136284/uluru-neuer-tumult-am-ayers-rock) via a depth-first tree search.

Uluru is placed on an 8-sided board with 8 spaces, each holding one of 8
uniquely-coloured pieces. A round is set up by dealing out "clue" cards that
each describe a constraint on where a specific piece can (or can't) sit,
relative to the board's geometry or to another piece. This solver takes those
clues, encodes them as constraints, and performs a depth-first search over all
8! piece placements to find every board arrangement that satisfies every clue
simultaneously.

## How it works

- The board is modelled as 8 `Space` objects (indices `0`–`7`), each
  pre-computed with its geometric relationships to the other spaces:
  `oppositeTo`, `nextTo`, `cornerTo`, `twoSpacesAwayFrom`, plus two flags,
  `boomerangGroup` (`B`) and `longSide` (`L`), that mark which half of the
  board a space belongs to.
- The 8 pieces are modelled as `Piece` objects, one per `PieceColour`
  (`WHT`, `PNK`, `YEL`, `ORN`, `RED`, `GRN`, `BLU`, `BLK`). Each piece carries
  a single constraint (optionally referencing another piece).
- `Board.solve()` performs a recursive depth-first search: at each step it
  takes an unassigned space, tries placing each remaining piece there, prunes
  any branch that already violates a constraint, and recurses. It returns the
  full set of complete, constraint-satisfying `BoardState`s.
- `BoardState.pprint()` renders a solution as an ASCII picture of the board.

## Usage

Run the script directly:

```bash
python main.py
```

`main.py`'s `__main__` block shows the intended flow:

```python
board = Board()
board.parseConstraints(
    "WHT cornerWith ORN, PNK notL, YEL notNextToNotOpposite ORN, "
    "ORN nextTo PNK, RED cornerWith PNK, GRN oppositeConstraintTo PNK, "
    "BLU B, BLK notL"
)

solutions = board.solve()

if len(solutions) == 0:
    print("0 solutions found!")
else:
    print(f"{len(solutions)} solutions found! example:\n")
    chooseRandomSetElement(solutions).pprint()
```

To solve your own layout, edit the string passed to `parseConstraints` to
match the clue cards dealt in your game, then run the file. The solver prints
how many valid boards exist and pretty-prints one example. 

## How the cards are translated

Each Uluru clue card maps to one clause in the constraint string passed to
`Board.parseConstraints`. Clauses are separated by `", "` and each clause is
space-separated tokens:

```
<PIECE> <constraintType> [<PIECE2>]
```

- `<PIECE>` / `<PIECE2>` are `PieceColour` names: `WHT`, `PNK`, `YEL`, `ORN`,
  `RED`, `GRN`, `BLU`, `BLK`.
- `<constraintType>` is one of:

| Constraint | Meaning | Needs a 2nd piece? |
|---|---|---|
| `free` | No restriction on this piece | No |
| `B` | Piece must sit in the "boomerang" half of the board | No |
| `notB` | Piece must **not** sit in the boomerang half | No |
| `L` | Piece must sit on a "long side" space | No |
| `notL` | Piece must **not** sit on a long side space | No |
| `nextTo` | Piece must be adjacent to `<PIECE2>` | Yes |
| `opposite` | Piece must be directly across the board from `<PIECE2>` | Yes |
| `cornerWith` | Piece must be diagonally/corner-adjacent to `<PIECE2>` | Yes |
| `notNextToNotOpposite` | Piece must be neither adjacent to nor opposite `<PIECE2>` | Yes |
| `sameConstraintAs` | Piece inherits whatever constraint `<PIECE2>` has | Yes |
| `oppositeConstraintTo` | Piece gets the exact **inverse** of `<PIECE2>`'s constraint | Yes |

So a card that reads, for example, "the White piece is in a corner with the
Orange piece" becomes the clause `WHT cornerWith ORN`, and a card that reads
"the Pink piece is not on a long side" becomes `PNK notL`. A card referencing
another piece's clue, such as "Green's rule is the opposite of Pink's rule",
becomes `GRN oppositeConstraintTo PNK`.

`sameConstraintAs`/`oppositeConstraintTo` chains are resolved before solving
(`Board._solveReferentialConstraints`), walking back through references until
a concrete constraint is found; a self-referencing chain raises a
`RecursionError`, and a piece that (directly or indirectly) references itself
collapses to `free`.

## Board geometry reference

The eight spaces are numbered `0`–`7`. Their relationships to one another
(who's next to whom, opposite, cornering, two spaces away, and which side of
the board — boomerang group `B` / long side `L` — each belongs to) are all
declared up front in the `relations` dictionary at the top of `main.py`. See
`board.png` in this repo for the physical board layout that these indices
correspond to.

*AI disclaimer:* I used [claude.ai](https://claude.ai) to help writing this README.
