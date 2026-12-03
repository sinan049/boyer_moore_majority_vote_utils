# boyer_moore_majority_vote_utils

A constant-space streaming counter that finds the element appearing more than half the time in a single pass, plus a verified convenience wrapper.

```python
from boyer_moore_majority_vote_utils import MajorityVoteCounter, majority_vote

# Streaming: one pass, O(1) space.  The candidate is only guaranteed to
# be the majority element when a majority actually exists.
counter = MajorityVoteCounter()
for value in [3, 3, 4, 3, 5, 3]:
    counter.add(value)
assert counter.candidate == 3
assert counter.count == 2      # vote balance, not frequency
assert counter.total == 6

# Verified: runs the counter, then a second pass to confirm the count.
element, count = majority_vote([3, 3, 4, 3, 5, 3])
assert (element, count) == (3, 4)

# No majority -> (None, 0).
assert majority_vote([1, 1, 2, 2]) == (None, 0)
```

## Why this library exists

Counting every distinct element needs O(n) space.  Sorting needs O(n log n) time.  The Boyer-Moore vote algorithm gets both down to O(n) time and O(1) space by pairing off differing elements as they stream past; whatever survives the pairings is the only possible majority.  The catch is that it always names a candidate, even when no element is a majority.  This library makes that trade-off explicit: `MajorityVoteCounter` is the raw streaming counter for when a second pass is impossible, and `majority_vote` is the verified wrapper for when it is not.

## The awkward edge

`MajorityVoteCounter.candidate` is a candidate, not an answer.  On input `[1, 2, 3]` it will happily return some element even though nothing appears more than half the time.  If you need a guaranteed answer, use `majority_vote`, which verifies with a second pass and returns `(None, 0)` when no majority exists.  Also note that `count` is the vote balance after cancellations, not the number of times the candidate was seen; `majority_vote` returns the true frequency.
