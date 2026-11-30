from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from time import time

from utils.parsers import parse_args


@dataclass
class Ghost:
    direction: complex
    pos: complex
    coll: int = 0

    def add_collisions(self, nb: int) -> None:
        self.coll += nb

    def move(self) -> int:
        if self.pos + self.direction not in grid:
            self.direction *= 1j
            self.coll += 1
            return 1
        self.pos += self.direction
        return 0


def parse_input(lines: list[str]) -> list:
    items = []
    for r, row in enumerate(lines):
        for c, char in enumerate(row):
            if char in ".><v^":
                grid[complex(c, r)] = True
            if char == ">":
                items.append(Ghost(direction=1 + 0j, pos=complex(c, r)))
            elif char == "^":
                items.append(Ghost(direction=-1j, pos=complex(c, r)))
            elif char == "<":
                items.append(Ghost(direction=-1 + 0j, pos=complex(c, r)))
            elif char == "v":
                items.append(Ghost(direction=1j, pos=complex(c, r)))
    return items


def move_and_check(limit: int) -> None:
    for ghost in ghosts:
        if ghost.coll < limit:
            ghost.move()
    for pos, nb in Counter(g.pos for g in ghosts if g.coll < limit).items():
        if nb == 1:
            continue
        for ghost in ghosts:
            if ghost.pos == pos:
                ghost.coll += 1
                ghost.direction *= -1


if __name__ == "__main__":
    args = parse_args()
    t = time()
    grid = {}
    with Path(f"{Path(__file__).parent}/inputs/{Path(__file__).stem}_{args.part}.txt").open("r") as file:
        ghosts = parse_input(file.read().strip().split("\n"))
    if args.part == 1:
        collisions = 0
        for _ in range(10):
            collisions += sum(ghost.move() for ghost in ghosts)
            for pos, nb in Counter(g.pos for g in ghosts).items():
                if nb == 1:
                    continue
                collisions += nb
                for ghost in ghosts:
                    if ghost.pos == pos:
                        ghost.direction *= -1
        print(collisions)
    else:
        limit = 10000 if args.part == 2 else 1000000000000
        rounds = 0
        while any(ghost.coll < limit for ghost in ghosts):
            cpt = 0
            seen = {}
            while any(ghost.coll < limit for ghost in ghosts):
                move_and_check(limit)
                cpt += 1
                key = str([f"{g.direction}-{g.pos}" for g in ghosts])
                if key in seen:
                    # There is a loop here
                    break
                else:
                    seen[key] = (cpt, [g.coll for g in ghosts])

            loop_size = cpt - seen[key][0]
            if not loop_size:
                print(rounds + cpt)
                break

            # How many collisions happened for each ghost during a loop
            delta_collisions = [c2 - c1 for c1, c2 in zip(seen[key][1], [g.coll for g in ghosts])]

            # We search for the next ghost to disappear. This is not completely correct as the rest of the div could change the result (collisions are not linear in time), but this naive heuristic seems to be enough here.
            min_index = min(
                [(i, (limit - g.coll) // delta_collisions[i]) for i, g in enumerate(ghosts)], key=lambda x: x[1]
            )[0]
            min_collisions = ghosts[min_index].coll
            min_delta = delta_collisions[min_index]

            loops, remaining = divmod(limit - min_collisions, min_delta)

            # Collisions are not linear in time, so last disappearance can happen before the end of the loop. Better to calculate the end.
            if len(ghosts) == 1 and loops:
                loops -= 1

            # Update ghost collisions count
            for i, ghost in enumerate(ghosts):
                if ghost.coll < limit:
                    ghost.add_collisions(loops * delta_collisions[i])

            # We skipped the loops, but ghost may not have disappeared yet.
            rest_cpt = 0
            while any(0 < limit - ghosts[i].coll < min_delta for i in range(len(ghosts))):
                move_and_check(limit)
                rest_cpt += 1

            rounds += cpt + loops * loop_size + rest_cpt
            ghosts = [ghost for ghost in ghosts if ghost.coll < limit]
    print(time() - t)
