"""Pencarian tur kuda pada papan catur 8 × 8."""

from dataclasses import dataclass
from typing import Literal


BOARD_SIZE = 8
SQUARE_COUNT = BOARD_SIZE ** 2
KNIGHT_OFFSETS = (
    (-2, -1), (-2, 1), (-1, -2), (-1, 2),
    (1, -2), (1, 2), (2, -1), (2, 1),
)


def knight_neighbors(square: int) -> tuple[int, ...]:
    row, column = divmod(square, BOARD_SIZE)
    neighbors = []
    for row_offset, column_offset in KNIGHT_OFFSETS:
        r, c = row + row_offset, column + column_offset
        if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
            neighbors.append(r * BOARD_SIZE + c)
    return tuple(neighbors)


NEIGHBORS = tuple(knight_neighbors(square) for square in range(SQUARE_COUNT))


def square_name(square: int) -> str:
    row, column = divmod(square, BOARD_SIZE)
    return f"{'abcdefgh'[column]}{BOARD_SIZE - row}"


@dataclass
class Tour:
    path: list[int]
    explored: int


def find_knights_tour(start: int, mode: Literal["open", "closed"] = "open") -> Tour | None:
    """Cari satu rute memakai backtracking dengan urutan kandidat Warnsdorff."""
    if type(start) is not int or not 0 <= start < SQUARE_COUNT:
        raise ValueError("Kotak awal harus berada di papan 8 × 8.")
    if mode not in ("open", "closed"):
        raise ValueError("Jenis rute harus open atau closed.")

    path = [start]
    visited = [False] * SQUARE_COUNT
    visited[start] = True
    closing_squares = set(NEIGHBORS[start])
    closed = mode == "closed"
    explored = 0

    def search(square: int) -> bool:
        nonlocal explored
        explored += 1
        remaining = SQUARE_COUNT - len(path)
        if remaining == 0:
            return (square in closing_squares) == closed

        candidates = []
        for next_square in NEIGHBORS[square]:
            if not visited[next_square]:
                degree = sum(not visited[neighbor] for neighbor in NEIGHBORS[next_square])
                candidates.append((degree, next_square))
        candidates.sort()

        # Kotak tanpa jalan lanjutan hanya bisa menjadi tujuan terakhir.
        if remaining > 1 and candidates and candidates[0][0] == 0:
            return False

        for _, next_square in candidates:
            visited[next_square] = True
            path.append(next_square)
            # Sisakan setidaknya satu kandidat kotak akhir untuk closed tour.
            can_finish = not closed or remaining == 1 or any(
                not visited[end] for end in closing_squares
            )
            if can_finish and search(next_square):
                return True
            path.pop()
            visited[next_square] = False
        return False

    return Tour(path, explored) if search(start) else None
