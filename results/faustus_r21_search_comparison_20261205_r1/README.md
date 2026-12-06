# R21 search comparison r1: invalid runner attempt

Status: **INVALID / NOT SCORED.** The first runner used dequeue-time deduplication in the independent BFS and retained full path tuples in every queued state. A random cyclic graph caused duplicate queue growth and RSS near 1.9 GB. The process was interrupted before any metrics row or timing result was written. All 100 serialized inputs remain here, but this attempt is not a result and must not be pooled with R2 or any later run. R2 contains a corrected enqueue-time BFS and a separate partial audit.
