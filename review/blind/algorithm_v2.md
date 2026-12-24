# Search rule v2 (written after seeing the v1 output and the first images; before running v2)

v1 result kept unchanged in detect_v1.json: 10 accepted, 127 rejected.

Why change: v1 used a 70 degree zenith limit and asked for at least 300 ring SAMPLES. Near the swath edges one sample covers
4 to 7 times more ground than at nadir, so the count rule removes the edges without saying so, and the angle limit cuts through
patches there. 11 candidates were lost only for that reason ("M1 ring too small"). The task is to search the whole orbit.
Open statement: one of the 11 (scan 3051, 40.2 N 90.5 E) lies in the region I knew from my launch context to be of interest,
and I recognised it at this point. The changes below are general and touch no contrast, isolation, uniformity or size limit.

Change 1  S3: zenith limit 75 instead of 70 degrees. At 75 degrees one 0.40 degree field of view is about 63 km long on the ground;
          beyond that a patch cannot be shown to be compact (limit A3 = 150 km).
Change 2  M1: the ring must hold at least 13 500 km2 of valid land (what 300 samples amount to at nadir) and at least 40 samples,
          instead of 300 samples. F1 in the same way: 9 000 km2 and 40 samples instead of 200 samples.
Nothing else changes (A1-A7 as in v1).

Filling the table to fifteen: accepted patches are ranked by contrast first. If fewer than fifteen are accepted, the list is
continued, clearly marked "near miss", with the candidates that fail exactly one of A3, A4, A5, by least violation relative to the limit.
