# Humidity at cirrus height: independent calculation

**What I had been told.** My start-up text held a line that was not in the task. [Quotation from the author's notes left out before publication. It says that this project exists, that its verdict was undetermined and that it waited for files.] I did not look further; the method follows the task.

## Part 1
- Limit: **73.8 %** (484 clouds; ±4.5 from resampling passes).
- Dry: 787 of 1,566 clear rows, 97 of 484 clouds, ratio **2.50**. Not dry: 779 and 387, ratio **0.62**.
- Point of interest (true place 40.217 N, 91.378 E): **59.5 %**; path **68.2** (04), **65.7** (05), **61.2** (06), **60.2** (07 UTC). None reaches the limit.

A second, separate calculation agrees. The path values come from the rim of the circle; over the path itself ERA5 has about 50 %.

## Part 2a

Change|Limit|Highest of five|Class|Ratio
---|---|---|---|---
none|73.8|68.2|dry|2.50
percentile 10|55.7|68.2|**not dry**|0.80
percentile 15|63.6|68.2|**not dry**|0.75
percentile 25|82.0|68.2|dry|2.39
percentile 30|88.1|68.2|dry|2.21
radius 50 km|66.2|61.9|dry|2.31
radius 100 km|80.5|74.0|dry|2.57
radius 150 km|91.3|101.4|**not dry**|0.58
layer 7-12 km|83.6|68.2|dry|2.64
layer 9-12 km|58.3|68.2|**not dry**|0.87
top 8 km|73.8|67.4|dry|2.50
top 10.5 km|73.8|65.1|dry|2.50
top 12 km|73.8|60.2|dry|2.50
hour before*|73.8|65.6|dry|2.50
hour after*|73.8|66.4|dry|2.50
median|37.9|51.5|**not dry**|0.81

*Point only, four and three of five values; the input has those hours for only 35 and 58 clouds.

## Part 2b: the data cannot decide it
Measured and computed 6.7 µm temperatures agree well (correlation 0.95; 136,000 clear cells, 145 passes). The general error is -1.9 K, and -3.7 K at the point's angle and scan edge.

Around the point (26 clear cells, 65-74 degrees) the satellite measured 234.1 K; ERA5 gives 238.4 K. Without the general error the region is **0.7 ± 1.0 K** colder than 138 such rings elsewhere. So the air was probably slightly **moister** than ERA5 says: factor **1.17** (1 sigma 0.93-1.49, 5-95 % 0.80-1.73) if the difference lies only in 7-11 km, 1.10 (0.96-1.26) if in the whole column. No difference is also possible.

With the same correction at clouds and clear rows, the limit becomes 68.4 (whole column 71.6) and the point's highest value 77.8 (73.6): nominally **not dry**. But its 5-95 % range, 53-115, covers both sides; the chance of reaching the limit is 0.71 (0.58). An ERA5 error of 8 % is enough to cross; this check is good to about 25 %.

Counting only the 246 clouds that also show a dip at 6.7 µm (so probably high; not planned), the limit is 85.4 before and 79.9 (whole column 83.3) after correction, and the point stays below it. Figure: fig_2b.png

## Part 2c
ERA5 is as dry as at the point (59.5 %) for 66 of 484 clouds: **13.6 %** (95 %: 9-18). At or below 68.2 %: 82, **16.9 %** (12-22). Among the 246 probably high clouds: 8 % and 12 %.

## Weakest points
1. "Dry" depends on the rule: 5 of 15 changes reverse it.
2. In 10 % of resamplings the limit falls below 68.2.
3. Many listed clouds may lie below 8 km: seen as opaque, only 15 of 484 reach it (a lower bound).
4. Only 36 % of the signal comes from 7-11 km.
5. The clear cells lie mostly west and north; one is within 100 km, almost none south.
6. Not blind: I corrected line strengths and separated the scan edges after seeing results. My original rule gives 1.1 ± 1.2 K, factor 1.30 (0.99-1.71).
7. The line list for rt67.py was not supplied. I downloaded none and built one from theory; two versions agree.
8. All passes are from October 1979-1981.
