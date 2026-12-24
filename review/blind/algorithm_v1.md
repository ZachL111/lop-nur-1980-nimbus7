# Search rule v1 for isolated cold patches (fixed before any output or image was seen)

What I knew when writing this: the decode, the scan flags, noise statistics, limb positions and scan jitter. I had not
displayed any image and had not computed any temperature map or patch list. I did know, from text copied into my launch
context, that somebody is interested in one cold cloud in this orbit and why. No rule below uses a place, a time or a
size taken from that knowledge. All thresholds are applied identically to the whole orbit.

Samples
 S1 Brightness temperature T = header table (11.5 um) at the count. Valid: count 5..254 and position present.
 S2 Position as given by the file: block position belongs to the first of its four 11.5 um samples, the others by
    straight interpolation. No corrections.
 S3 Nadir angle = |k - 184| * 0.33882 deg (k = 0-based sample). Local zenith angle from 955 km altitude. Keep <= 70 deg.
 S4 Land = sample centre inside Natural Earth 1:10m land and not inside a Natural Earth 1:10m lake.
First guess
 F1 At every 3rd scan and 4th sample: B0 = median T of valid land samples 60-200 km away (needs >= 200 such samples).
    Every sample takes B0 from the nearest such node in scan/sample index.
 F2 Cold samples: T <= B0 - 13 K. Join neighbours (8-way, scan/sample index, never across the time gap).
 F3 Candidate: contains a sample with T <= B0 - 30 K.
Final measurement of each candidate (Tmin = its coldest sample)
 M1 Ring = valid land samples whose distance to the nearest patch sample is 25-150 km (needs >= 300).
    Tenv = median of the ring, Senv = half of (84th - 16th percentile).
 M2 Patch redefined: samples with T < Tenv - 13 K joined (8-way) to the coldest sample. Ring recomputed once around it.
 M3 Contrast C = Tenv - Tmin.
Accept only if all hold
 A1 C >= 30 K
 A2 at least 3 different samples (copies not counted) on at least 2 scans
 A3 compact: largest distance between two patch samples <= 150 km
 A4 isolated: at most 10 % of the ring samples are colder than Tenv - 13 K
 A5 uniform: Senv <= 7.5 K (one quarter of the minimum contrast)
 A6 warm enough to be a surface rather than a cloud deck: Tenv >= 240 K
 A7 over land: at least half of the patch samples are land and at least half of the valid samples 25-150 km away are land
Ranking: by C, largest first. Overlapping candidates that end up as the same patch are counted once.
Everything with C >= 30 K that fails A2-A7 is listed too, with the rule it failed.
Clear land searched: at each F1 node, the same ring test (25-150 km around the node; Tenv, Senv, A4, A5, A6, A7);
 sum of the ground area of land samples represented by the nodes that pass.
Afterwards, as remarks only (no effect on the ranking): terrain height of patch and ring, scan flags, 6.7 um value.
