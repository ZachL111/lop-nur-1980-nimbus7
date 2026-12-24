# Decisions

Choices made without asking, with the reason. Times are UTC.

| When | Decision | Reason |
|---|---|---|
| 24 Dec 2026 | Work in a new repository; the earlier audit package stays outside it | Its run logs and agent reports are working notes. Only what the paper needs is taken over |
| 24 Dec 2026 | New decoder, geometry, patch finder and wind code, written from NASA's README for the product | The brief asks for an independent derivation |
| 24 Dec 2026 | Sample positions between the file's anchors are spaced by scan angle along the great circle, not linearly in latitude and longitude | Near the edge of the scan the ground spacing changes quickly. This moves the coldest sample by about 4 km |
| 24 Dec 2026 | Position error modelled as a constant offset along the scan (in samples) and along the track | A pointing or timing error acts that way. The offset in km then grows toward the edge of the scan, as observed |
| 24 Dec 2026 | Elevation from the public Terrain Tiles on AWS, lakes from Natural Earth | Small, quick, no account. NOAA's ERDDAP copy of ETOPO was too slow |
| 24 Dec 2026 | ERA5 from the NSF NCAR copy on AWS, with Google's ARCO-ERA5 as fallback | Both are public. The files are half the size. The two copies agree to 0.001 m/s on a test field |
| 24 Dec 2026 | All three Octobers (1979, 1980, 1981) used for Test 3 from the start | Avoids deciding when to stop after seeing the result |
| 24 Dec 2026 | Placebo shots are fired 7,425 s before each image instead of at 04:30 UTC | Every trial then has the drift time of the real case |
| 24 Dec 2026 | Strict isolation is the main definition, loose isolation is reported beside it | The seven known passes hold 12 strict and 79 loose natural patches. The candidate is strictly isolated. Showing both stops us from choosing the kinder one quietly |
| 24 Dec 2026 | A scored rule for the strip upwind of ground zero (Test 1c) | It is the one feature of the image that speaks against the claim. It can lower the odds and never raise them |
| 24 Dec 2026 | The moisture ratio is measured on the placebo passes instead of assumed | Better than a guess, and fixed before the data were opened |
| 24 Dec 2026 | The depth of the cloud (73 K) does not enter the verdict | How cold a test cloud should look after two hours is not known. The odds with it are reported separately |
| 24 Dec 2026 | Commits carry no credit line for the AI tools; the paper has a section on how AI was used | The author's standing preference for commits, and the brief for the paper |
| 24 Dec 2026 | Test 4 follows air from the cloud with ERA5 at 1 degree and one hour, with vertical motion, to local noon of 17 October | The small file can then be part of the repository. The wind error (200 km after a day) is far larger than what 1 degree leaves out |
| 24 Dec 2026 | The expected ozone signal counts both the nitrogen dioxide that TOMS would mistake for missing ozone and the ozone that the explosion itself makes | Johnston (1976) shows that both happen, with opposite signs. The rule is therefore two-sided |
| 24 Dec 2026 | ERA5 winds compared with eight balloon stations | It tests the assumed wind error of 2.5 m/s. The difference is 2.1 m/s per component between 200 and 400 hPa |
| 24 Dec 2026 | NOAA-6 data for Test 2 are taken from NOAA's PATMOS-x climate record (version 5.3) | It needs no account and holds the measured temperatures, scan times and view angles. |
| 24 Dec 2026 | Error found and corrected: the first run of Test 2 said PASS, the right answer is UNCLEAR | The daily file joins two passes and the program counted all of it as one. A map of the scan times showed the seam inside the search area. Each cell now counts only for the pass that took it. The wrong result is in commit 6c8e396, the rules did not change. |
| 24 Dec 2026 | The share of possible paths seen in at least one pass (67 %) is reported but does not decide | The rule asks for 80 % of the area in a pass, and 67 % is below that as well. |
| 24 Dec 2026 | HIRS/2 on NOAA-6 used for the part of the search area that the AVHRR record leaves out | Same satellite, same minute, full width of the pass, open access at CEDA. The rules allow another instrument, with the verdict limited to SUPPORTED |
| 24 Dec 2026 | Limits for HIRS set as shares of the contrast the candidate itself would show | A first guess of a fixed 30 K would have been wrong: a trial with the geometry of a November pass shows that HIRS would see such a cloud at about 29 K, not 73 K |
| 24 Dec 2026 | The rule for HIRS turned out to be bad. Both results are reported: FAIL as written, UNCLEAR when corrected | A calibration gap of HIRS lies across the search area, which the rule did not foresee. As written it calls warm desert a cold patch. The correction uses only a number written down before the data were opened |
| 24 Dec 2026 | The headline verdict uses the corrected HIRS rule, and the verdict for the rule as written stands next to it | A limit of 0.5 K cannot tell a cloud from bare ground. The reader can see both |
| 24 Dec 2026 | A second estimate of the look-alike rate from AVHRR on TIROS-N, NOAA-7 and NOAA-6 | The rate moves the verdict most, and Test 3 waits for a login. These files are open. It stands beside Test 3 and does not replace it |
| 24 Dec 2026 | ERA5 winds for Test 3 fetched before the THIR files are here | It saves time later. The hours follow from the start times in the file names. The humidity of 16 October stays unopened until the limit is fixed |
| 24 Dec 2026 | Error found by the blind re-analysis and corrected: the centre of the cloud lies 22 km farther east and 6 km farther north than we had it | Our first geometry ignored the clock that restarts inside each scan line, the slanted view of high ground and the warmth of sunlit slopes. The first version can still be run (`LOPNUR_FIRST=1`) and its results are in `results/first/` |
| 24 Dec 2026 | Every test is reported for the corrected position, and it is said where the first position gives something else | The position is an input, not a rule. No test changes its result. The wind fit gets worse, and the paper says so |
| 24 Dec 2026 | The patch finder takes the height of the ground at the point that the slanted view really meets | Same correction as above. Fixed before any new image of Test 3 is opened, and used for the real pass as well |
| 24 Dec 2026 | Error found and corrected: the NOAA-6 image was placed about 20 km too far west and 15 km too far south on our grid | The PATMOS-x file stores its coordinates rounded to 0.003 degrees, and the grid step was taken from the first two. Found while comparing two versions of the record. Test 2 was run again: 49 % of the area seen at 02:57 instead of 43 %, still unclear |
| 24 Dec 2026 | PATMOS-x version 7 used beside version 5.3 for Test 2, with rules fixed before the file was opened (Addendum 5) | The same NOAA-6 measurements. It should show most of the search area, which can settle Test 2 either way |
| 24 Dec 2026 | In the version 7 run, the parallax of the search area is computed for the whole pass from the satellite's ground track | The first program took the view angle of whichever pass a cell showed, which is wrong for cells of the other pass |
