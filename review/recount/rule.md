# The counting rule

It was fixed before any of these images was opened. Follow it as it is written. Where it leaves something open, choose yourself, write your choice down before you look at counts, and try at the end whether another sensible choice changes the counts.

## The patch finder

Each pass (one satellite passage over the region in daylight) is registered to the ground, put on a 10 km equal-area grid that covers about 33 to 49 N, 72 to 114 E, corrected for elevation (6.5 K per km) and compared with the 80th percentile within 150 km. Only samples seen at up to 75 degrees from the vertical are used. A patch is a connected group of cells at least 15 K colder than that 80th percentile, with

- a coldest cell at least 30 K colder than its surroundings, and at least 30 K colder than the usual clear temperature of the same place that month (for each cell a high percentile over all passes of that October, shifted by how warm this pass is as a whole),
- an area of 500 to 30,000 km2, on at least 3 scan lines,
- strict isolation: at least 95 % of the ring 20 to 60 km outside it is clear (less than 10 K below the surroundings). The loose version asks for 80 %.

## The count

Data: every file in `thir/` (155 orbits of October 1979, 1980 and 1981). Both orbits of 16 October 1980 are left out of the count. They may be used for the usual clear temperature of that month.

- Sites: the 21 points in `sites.csv`.
- For every pass that saw a site at up to 72 degrees from the vertical, imagine that a puff of air was released at the site exactly 7,425 s before the moment at which the satellite saw the site.
- Predicted area: where the puff should appear in the image. Winds: ERA5 at the two whole hours around the middle of the drift (linear in time, held constant outside those two hours), horizontal winds only, air stays at its height above sea level. Heights are spread evenly from 5 to 18 km. Independent normal errors per axis: 10 km for the start, 2.5 m/s for the wind (constant along the path, so 18.6 km), 8 km east-west and 5 km north-south for the image. The drift starts 0 to 10 minutes after the release, evenly spread. A puff at height h appears farther from the satellite's ground track by h x tan(angle from the vertical), so shift it that way. The area is the smallest one on the grid that holds 90 % of the possible places.
- A trial counts if at least 90 % of its area was observed, and at least 80 % of what was observed, outside any isolated patch, was clear (not more than 12 K below the usual clear temperature).
- A hit is a strictly isolated patch with its centre inside the area.
- Rate: hits divided by trials.
- Upper limit, 95 %, one-sided: the larger of the 95th percentile when whole days are resampled 10,000 times and the exact binomial limit with half the number of trials (and half the number of hits).
- Also: the depth (K below the surroundings) of the deepest hit and the number of hits at least 60 K deep; the same count with loose isolation; the same count without the condition on the clear scene; each year by itself.
