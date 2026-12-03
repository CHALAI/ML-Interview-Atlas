# Google Interview Prep · 01 Interval Scheduling and Resource Allocation

[Related practice and self-checks](../study/01-algorithms.md#time-boundaries-and-interval-queries)

**Roles**　SWE / MLE　　**Topics**　Intervals, min-heaps, greedy algorithms　　**Core problem**　[LC 253 · Meeting Rooms II](https://leetcode.com/problems/meeting-rooms-ii/)

**Practice problem**　Given a list of start and end times, find the minimum number of rooms, then return the room assigned to each input interval. The examples below use half-open intervals, so a room becomes available as soon as the previous booking ends.

The interview reports list the frequency for this group of problems as **Very high**. The latest recorded appearance was **2026-09-29**, and the reports list phone screens, technical screens, and onsite coding rounds. The actual interview frequency is unknown. On the first run, start with minimum resources and concrete assignments, then move on to exactly `X` concurrent meetings and sharding. You can time the later variants separately.

## 1. Clarify the Time Boundaries Up Front

Assume half-open intervals `[start, end)`, so `[1, 3)` and `[3, 5)` can use the same room. Two nonempty intervals overlap when `max(s1, s2) < min(e1, e2)`. If zero-length records are permitted, confirm whether they occupy a resource. Treat them as empty intervals here. When an end precedes its start, clarify whether the input is invalid or explicitly permitted to span midnight.

## 2. Main Problem and Two Follow-Ups

### Find the Minimum Number of Rooms

Record each start as `+1` and each end as `-1`. Sort by time and **combine all changes at the same timestamp into a single net change** before taking the prefix sum. After applying the updates at time `t`, the running total gives the active count on `[t, next_t)`. Its maximum is the number of rooms required. The same model applies to peak parking lot occupancy, ordinary rental fleets, and server jobs that need exclusive access. Sorting takes `O(n log n)` time and storing the events takes `O(n)` space.

The meetings `[0,30), [5,10), [15,20)` require **2** rooms. At the peak, each simultaneous meeting needs its own room, which gives a lower bound. The greedy assignment below attains that bound.

### Assign a Vehicle to Each Booking

Sort the bookings by pickup time. Keep a min-heap with one entry `(latest booking's return time, vehicle ID)` per vehicle. If the earliest return time is `<=` the current pickup time, pop that entry and reuse the vehicle. Otherwise, add a new vehicle. Record the mapping from booking ID to vehicle ID, then push the vehicle ID with its new return time. Each vehicle put into service has exactly one heap entry, so the final heap size gives the fleet size. A new vehicle is needed only if the earliest return is too late, meaning every vehicle already in service is busy.

If the fleet is limited to `K` vehicles, the first booking that would need a `K+1`st vehicle shows that capacity is insufficient. Before going further, agree on whether the entire batch is rejected, only that booking is rejected, or rescheduling is allowed. The return contract determines how to store the assignments already made. Heap operations take `O(n log R)` time in total, where `R` is the number of vehicles put into service. Sorting adds `O(n log n)` time and the output mapping takes `O(n)` space. To use a heap to track the **current active count**, remove every completed entry before processing a new start. That heap contains only active entries.

```python
from heapq import heappop, heappush


def assign_rooms(intervals: list[tuple[int, int]]) -> tuple[int, list[int | None]]:
    """Return the room count and room IDs in input order. Empty intervals receive None."""
    by_start = sorted(enumerate(intervals), key=lambda item: item[1][0])
    room_by_interval: list[int | None] = [None] * len(intervals)
    occupied_until = []
    room_count = 0
    for index, (start, end) in by_start:
        if end < start:
            raise ValueError("end must be at or after start")
        if end == start:
            continue
        if occupied_until and occupied_until[0][0] <= start:
            _, room = heappop(occupied_until)
        else:
            room = room_count
            room_count += 1
        room_by_interval[index] = room
        heappush(occupied_until, (end, room))
    return room_count, room_by_interval


assert assign_rooms([(0, 30), (5, 10), (15, 20)]) == (2, [0, 1, 1])
assert assign_rooms([(3, 5), (1, 3), (2, 2)]) == (1, [0, 0, None])
assert assign_rooms([]) == (0, [])
```

### Return All Maximal Periods With Exactly X Meetings in Progress

Use the same sweep line. Check the active count for each `[t, next_t)`, then merge adjacent segments whose counts both equal `X`. The meetings can change at a boundary while the count stays the same. For example, if meeting A runs on `[0,2)` and meeting B runs on `[2,4)`, the result for `X=1` is `[0,4)`. For `X=0`, agree on a query window first, since the gaps before and after all meetings otherwise have unbounded ends.

## 3. Variants at a Glance

| Variant | What to write first in the interview | Assumptions to check |
| --- | --- | --- |
| Peak parking lot occupancy | Turn entry and exit times into occupancy intervals. Sweep the intervals to find how many vehicles are parked at once. | Check whether a vehicle can enter at the same instant another leaves. |
| A 24-hour clock that wraps at midnight | For a query on a continuous timeline, add 24 hours to the next-day end time. For a peak on a recurring daily clock, split 23:00–01:00 into `[23:00,24:00)` and `[00:00,01:00)`. | Clarify whether this is a one-off overnight interval or a daily recurrence. When only clock times are supplied, equal start and end times may indicate an empty interval or a full day. |
| Daily recurring server jobs | Define whether an instance continues into the next day, how often instances start, and whether they can share servers. Then sweep their actual occupancy. | The reports mention that jobs of the same type can share a server, different types are kept separate, and long jobs use dedicated machines. These constraints change the model. If a 36-hour job starts every 24 hours, the new instance starts while the prior one is still running. Clarify whether the dedicated machine can run both instances in parallel or whether the new launch is skipped. |
| Duty roster with employee details | Apply updates in batches by timestamp. Output maximal periods with the same roster, including the headcount, employee IDs, and names for each period. Skip periods when nobody is on duty. | Clarify whether to output employees or records. If one employee can have overlapping duty records, maintain a count by employee ID and remove the employee from the active set once that count reaches zero. Use IDs to distinguish employees who share a name. |
| Common free time in Google Calendar | Specify a query window. Collect busy intervals only for invitees, clip them to the window, take their union, and return its complement within the window. | An empty calendar makes the invitee available throughout the window. Normalize time zones first. Confirm the treatment of interval endpoints, the minimum meeting duration, and whether to include each boundary of the window. |
| Entry and exit priority at a turnstile | Use two queues and the direction taken in the previous second. If only one queue has people, serve it. If both have people, continue the previous direction, giving exits priority if the turnstile was idle last second. | Within a direction, lower indices go first. If arrival times are nondecreasing by index, two FIFO queues and a clock that skips idle gaps give `O(n)` time. If the input is unordered and the lowest original index must be selected across the entire waiting queue, sort the arrivals and use heaps ordered by original index. |
| Job scheduling with profits | Sort by end time. For each job, use binary search to find the last job whose end time is `<=` its start time. Use dynamic programming to choose whether to take each job. | Maximize total profit. The earliest-finish greedy rule applies to another problem and may miss a single high-profit job here. [LC 1235](https://leetcode.com/problems/maximum-profit-in-job-scheduling/) |

**Duty roster walkthrough**　A is on duty on `[10,50)`, B on `[20,60)`, and C and D both on `[30,40)`. In order, the output is `[10,20) A`, `[20,30) A/B`, `[30,40) A/B/C/D`, `[40,50) A/B`, and `[50,60) B`. The four records require one event sort. With a hash table of active employees and no need to sort each roster, the running time is `O(n log n + S)`, where `S` is the total number of employee entries across all output segments. During the sweep, start a new segment only when the set of active employees changes. That avoids copying the entire roster at internal events that leave it unchanged. If each segment needs names in sorted order, add the sorting costs for those segments.

**Overnight assignment follow-up**　If bookings repeat daily and each recurring booking needs a fixed room, peak occupancy on the clock gives only a lower bound. Consider a nine-hour period with three recurring bookings, `[0,4)`, `[3,7)`, and `[6,1)`. Every pair overlaps at some point, so each booking needs a different room, for a total of 3. At any given time, at most 2 bookings are active. Clarify whether the task is to compute the peak, assign rooms to the individual bookings on a given day, or give each recurring booking a fixed room.

## 4. Large-Scale Follow-Up · One-Minute Answer

> I would confirm whether we only need the global peak or also need room assignments. To compute just the peak, each data shard converts intervals into start and end events, aggregates events by timestamp, and emits a sorted stream. I would merge those streams, combine the changes across all shards at each timestamp, and calculate the global prefix sum. Adding the local peaks gives the wrong result when the peaks occur at different times. If we partition by time, each partition can report its net change and maximum local prefix sum. The active count at its start is the sum of the net changes in all preceding partitions. To recover vehicle IDs, I would also pass the vehicles still in use across the boundary and the IDs available for reuse to the next partition.

Let `k` be the number of shards and `m` the total number of events emitted after aggregation within each shard. A heap-based `k`-way merge takes `O(m log k)` time and `O(k)` extra space, plus the sorting costs within the shards. When partitioning by time, route each start and end to the partition that contains its timestamp.

Daily recurrence, intervals that span midnight, and resource sharing among jobs of the same type are separate assumptions. When the interviewer says the input is huge, ask about time resolution and window size. If the window really is one day measured in whole minutes, use a fixed-length difference array. Updating `n` intervals and scanning `U` time slots takes `O(n + U)` time. For sparse or high-precision timestamps, sorting the events avoids scanning empty time slots.

## 5. Five Questions to Check Before You Finish

1. Two bookings meet at a boundary. How many vehicles are needed? How does reuse affect the returned booking assignments?
2. If two employees hand over at the same time, why can the active-count segments be merged while the duty roster needs two segments?
3. Two data shards have peaks of 4 and 5. Is that enough to conclude the global peak is 9?
4. A person enters through the turnstile, then it sits idle for 3 seconds. In the next second, someone queues to enter and someone queues to exit. Who goes first?
5. A 36-hour job starts every 24 hours. Should the old instance continue? Can it share a server with the new instance? What assumptions support your answer?

<details>
<summary>Check your answers</summary>

1. One vehicle is enough. Both bookings map to the same vehicle ID.
2. The active count stays at 1 while the employee on duty changes.
3. The timestamps must be aligned to tell whether the two shards peak at the same time.
4. The person exiting goes first. The rule looks at the immediately preceding second.
5. If every instance runs to completion and needs an exclusive server, steady-state operation alternates between 1 and 2 active instances, with 12 hours of overlap each day. If instances of the same type can share a server or an older instance can be cut short, recalculate using the rules in the problem.

</details>

---

Based on the first Google interview report supplied with the notes. The algorithms, complexity analysis, and self-checks were added when the notes were prepared.
