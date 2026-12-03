"""Boyer-Moore majority vote algorithm.

Why this module exists
----------------------
Finding the element that appears more than ``n/2`` times in a sequence
normally costs ``O(n)`` time and ``O(n)`` space (hash map of counts) or
``O(n log n)`` time and ``O(1)`` space (sorting).  The Boyer-Moore vote
algorithm does it in ``O(n)`` time and ``O(1)`` space by streaming the
sequence and keeping only a candidate and a counter.

The trade-off is that the algorithm is a *candidate* finder, not a
verifier: it always returns some element, even when no majority exists.
Callers that need certainty must verify the candidate with a second pass
or a counting structure.  ``majority_vote`` handles that verification for
you; ``MajorityVoteCounter`` exposes the raw streaming counter for cases
where a second pass is impossible or undesirable.

This implementation uses equality (``==``) to identify elements.  It
requires elements to be hashable only for the verification pass; the
streaming counter itself does not hash anything.
"""

from __future__ import annotations

from typing import Any, Iterable, Iterator, Optional, Tuple


class MajorityVoteCounter:
    """Streaming Boyer-Moore majority vote counter.

    Feed elements one at a time with :meth:`add`, then inspect
    :attr:`candidate` and :attr:`count`.  The counter uses constant space
    regardless of how many distinct elements are seen.

    The returned candidate is guaranteed to be the majority element only
    when a majority element exists.  When no element appears more than
    half the time the candidate is unspecified; use :func:`majority_vote`
    if you need a verified answer.

    Parameters
    ----------
    first:
        Optional first element to seed the counter with.  Passing it here
        avoids a separate ``add`` call for the common case of a non-empty
        stream.
    """

    __slots__ = ("_candidate", "_count", "_total")

    def __init__(self, first: Any = None) -> None:
        self._candidate: Optional[Any] = None
        self._count: int = 0
        self._total: int = 0
        if first is not None:
            self.add(first)

    def add(self, element: Any) -> None:
        """Consume one element of the stream.

        The algorithm pairs off elements that differ.  When the counter
        is zero the current element becomes the new candidate; otherwise
        a matching element increments the counter and a differing element
        decrements it.  Pairs cancel out, so any element appearing more
        than half the time survives as the final candidate.
        """
        self._total += 1
        if self._count == 0:
            self._candidate = element
            self._count = 1
        elif element == self._candidate:
            self._count += 1
        else:
            self._count -= 1

    def extend(self, elements: Iterable[Any]) -> None:
        """Consume an iterable of elements, one at a time."""
        for element in elements:
            self.add(element)

    @property
    def candidate(self) -> Optional[Any]:
        """The current candidate, or ``None`` if no elements were seen."""
        return self._candidate

    @property
    def count(self) -> int:
        """The current vote balance for :attr:`candidate`.

        This is *not* the number of times the candidate has been seen; it
        is the number of unmatched votes after pairing.  A positive value
        means the candidate survived all cancellations so far.  For a
        true frequency you must count occurrences separately.
        """
        return self._count

    @property
    def total(self) -> int:
        """Number of elements consumed so far."""
        return self._total

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return (
            f"MajorityVoteCounter(candidate={self._candidate!r}, "
            f"count={self._count}, total={self._total})"
        )


def majority_vote(elements: Iterable[Any]) -> Tuple[Optional[Any], int]:
    """Return the verified majority element and its frequency.

    This runs the streaming Boyer-Moore counter and then verifies the
    candidate with a second pass.  The sequence is materialised into a
    list because verification needs to revisit every element; if you
    cannot afford that memory, use :class:`MajorityVoteCounter` directly
    and verify with a counting structure of your own.

    Returns
    -------
    (element, count)
        ``element`` is the majority element (appearing more than half the
        time) and ``count`` is how many times it appears.  When no element
        is a majority, ``element`` is ``None`` and ``count`` is ``0``.

    Empty input is not a majority, so it returns ``(None, 0)``.
    """
    items = list(elements)
    if not items:
        return None, 0

    counter = MajorityVoteCounter(items[0])
    counter.extend(items[1:])
    candidate = counter.candidate

    # Verify: Boyer-Moore only guarantees the candidate when a majority
    # exists.  Without this pass the function would claim a majority for
    # every non-empty input, which is the classic misuse of the algorithm.
    occurrences = sum(1 for item in items if item == candidate)
    if occurrences * 2 > len(items):
        return candidate, occurrences
    return None, 0
