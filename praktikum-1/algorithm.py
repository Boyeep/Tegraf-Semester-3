"""Pencarian longest increasing subsequence dalam O(n log n)."""

from bisect import bisect_left
from dataclasses import dataclass
import re
from typing import Sequence


INPUT_LIMIT = 500


@dataclass
class LISResult:
    indices: list[int]
    lengths: list[int]
    predecessors: list[int | None]


def parse_sequence(text: str) -> list[int]:
    """Baca bilangan bulat yang dipisahkan spasi, koma, atau titik koma."""
    tokens = re.findall(r"[^\s,;]+", text)
    if not tokens:
        raise ValueError("Masukkan minimal satu bilangan bulat.")
    if len(tokens) > INPUT_LIMIT:
        raise ValueError(f"Masukkan maksimal {INPUT_LIMIT} bilangan.")

    values = []
    for position, token in enumerate(tokens, start=1):
        if not re.fullmatch(r"[+-]?[0-9]+", token):
            raise ValueError(f"Nilai ke-{position} harus berupa bilangan bulat.")
        try:
            values.append(int(token))
        except ValueError as error:
            raise ValueError(f"Bilangan ke-{position} terlalu besar.") from error
    return values


def longest_increasing_subsequence(sequence: Sequence[int]) -> LISResult:
    """Kembalikan indeks satu solusi LIS dan jejak untuk tiap posisi masukan."""
    tail_values: list[int] = []
    tail_indices: list[int] = []
    lengths: list[int] = []
    predecessors: list[int | None] = [None] * len(sequence)

    for index, value in enumerate(sequence):
        # Cari ekor pertama yang >= value agar nilai sama tidak menambah panjang.
        slot = bisect_left(tail_values, value)
        lengths.append(slot + 1)
        if slot:
            predecessors[index] = tail_indices[slot - 1]

        if slot == len(tail_values):
            tail_values.append(value)
            tail_indices.append(index)
        elif value < tail_values[slot]:
            tail_values[slot] = value
            tail_indices[slot] = index

    indices = []
    index = tail_indices[-1] if tail_indices else None
    while index is not None:
        indices.append(index)
        index = predecessors[index]
    indices.reverse()
    return LISResult(indices, lengths, predecessors)
