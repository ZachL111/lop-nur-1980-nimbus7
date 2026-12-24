"""writes report.md from results.json, so that every number in the tables is the computed one"""
import json; W = 'indep/work/'; R = json.load(open(W + 'results.json')); M = R['main']; A = R['other_choices']
row = lambda n, d, b='': '|' + '|'.join([b + n + b] + [b + str(x) + b for x in (d['trials'], d['hits'], '%.2f%%' % (100 * d['rate']), '%.2f%%' % (100 * d['upper95']), '%.1f' % d['deepest'] if d['deepest'] else '-', d['hits60'])]) + '|'
Y = M['years']; T = ['|count|trials|hits|rate|95% limit|deepest, K|hits of 60 K or more|', '|---|---|---|---|---|---|---|', row('strict, clear scene (main)', M['main'], '**')] + [row(y, Y[y]['main']) for y in Y] + [row('loose, clear scene', M['loose'], '**')] + [row(y, Y[y]['loose']) for y in Y] + [row('strict, any sky', M['anysky'], '**')] + [row(y, Y[y]['anysky']) for y in Y]
N = [('usual clear: 75th percentile (main: 85th)', 'usual clear: 75th percentile'), ('usual clear: 95th percentile', 'usual clear: 95th percentile'), ('average of samples in a cell (main: nearest sample)', 'average of samples in a cell'), ('no terrain fit of single passes', 'no terrain fit of the single pass (limb roll, mean offsets)'), ('grid shifted by half a cell', 'grid shifted by half a cell'), ('4 neighbours join a patch (main: 8)', '4 neighbours'), ('centre = coldest cell (main: mean position)', 'centre = coldest cell'), ('height shift without ground height', 'height shift h x tan without ground height'), ('only complete wind files', 'only trials with all wind files'), ('only strict patches set aside', 'only strict patches set aside'), ('damaged orbit included', 'damaged orbit 9923 included'), ('unobserved ring cells left out', 'ring: unobserved cells left out')]
B = ['|choice|trials|hits|rate|95% limit|deepest, K|60 K|loose hits|', '|---|---|---|---|---|---|---|---|'] + [row(a, A[k]['main']) + '%d|' % A[k]['loose']['hits'] for a, k in N]
D = {1: '1 Oct 1979, S12', 2: '3 Oct 1979, S02', 3: '5 Oct 1979, S17', 4: '5 Oct 1979, S19', 5: '12 Oct 1979, S11', 6: '14 Oct 1979, S09', 7: '17 Oct 1979, S18', 8: '21 Oct 1979, S01', 9: '28 Oct 1979, S01', 10: '28 Oct 1979, S01', 11: '1 Oct 1980, S17', 12: '12 Oct 1980, S16', 13: '22 Oct 1980, S05', 14: '24 Oct 1980, S02', 15: '10 Oct 1981, S03'}
L = {1: 'lone thin cloud', 2: 'lone cloud with a tail, cloud field 100 km away', 3: '(any sky only) cloud group south of a large band', 4: 'cloud on a mountain ridge, one of a row', 5: 'small cloud beyond the tip of a large band', 6: 'bar beside a very large field', 7: 'fragment beside a large cloud', 8: 'broken pieces among scattered clouds', 9: '(any sky only) probably the cloud of 10, one orbit earlier', 10: 'lone compact cloud with a tail, the deepest', 11: 'streak between larger fields', 12: 'small lone cloud', 13: 'streak at the end of a band', 14: 'piece of a broken cloud line', 15: 'streak beyond the tip of a large band'}
for h in R['hits']: assert D[h['number']].split(', ')[1] == h['site'] and int(D[h['number']].split()[0]) == int(h['time'][8:10]) and h['time'][:4] in D[h['number']] and ('any sky' in L[h['number']]) == (not h['counted_in_main'])
F = R['files']; S = R['stability_of_hits']; sy = R['strict_patches_by_year']; ns = M['patches']['strict']; nl = M['patches']['loose'] - ns; assert (F['total'], F['passes_in_count'], M['main']['trials'], ns, len(S['main_hits_kept_in_all']), len(S['other_hits_runs']), S['runs']) == (155, 147, 1549, 119, 6, 10, 11)
open(W + 'report.md', 'w').write('''# Isolated cold patches in predicted areas: independent count

THIR on Nimbus 7, 11.5 micron, October 1979 to 1981. I fixed all choices in `choices.md` before the first count (frozen copy: `choices_before_count.md`). The main count was made once and not changed.

## Main table

%s

The binomial limit with half the numbers was the larger one in every row. The 13 hits are 13 different patches in 13 passes. The years differ (8, 4 and 1 hits); with one common rate, chance alone gives a difference this large about 8 times in 100.

## Files and passes

Of 155 files, six hold no daylight scans over the region (4740, 4961, 5031, 5086, 9991, 15050). The rule leaves out 9991 and 9992; 9992 served only for the usual clear temperature and the patch list. I left out 9923 (11 October 1980): its calibration is wrong, counts are squeezed to about 0.6 of those one orbit earlier. That leaves 147 passes. Of 2332 pairs of pass and site, 1549 counted, 701 were too cloudy, 65 were observed below 90%%, 10 fell under the rule and 7 on the damaged file.

## Other choices, one at a time (strict, clear scene)

%s

## What the hits look like (`hits_sheet1.png` to `hits_sheet4.png`)

All look like clouds. I see no snow, lake or data fault, and within about two days before or after, the same ground was back within 10 K of its usual temperature.

%s

Only 1, 10 and 12 have no other cold area above 3000 km2 within 150 km.

`patches.csv` lists %d strictly isolated patches (1979: %d, 1980: %d, 1981: %d) and %d loose ones. One strict patch lies in orbit 9992 and is marked as not counted.

## Checks

Single passes agree with the monthly map to about 1 km (worst 3 km). Surroundings by brute force: within 0.1 K. Random puffs inside my 90%% areas: 90 to 91%%.

## Weakest points

1. Single hits are fragile. Six of the 13 stay in all 11 runs I compared; ten other trials become hits in at least one. The total (9 to 16) is steadier than the list. The number of hits of 60 K or more (0 to 3) hangs on single 10 km cells.
2. At 70 degrees from the vertical, neighbouring samples lie about 35 km apart along the scan line, so small patches are smeared: 3 hits in 566 trials beyond 50 degrees, 7 in 561 below 30.
3. Calibration was tested only roughly; an error below about 15%% in a pass would go unseen. For 430 counted trials the height field of one hour was missing and was interpolated.

## What I was told

The tool that started me passed on more than the task. A folder name and a one-line memory note name Lop Nur 1980 and Nimbus 7. The note says: private repository, all tests run, verdict undetermined, waiting for a EUMETSAT file and for the author's yes to publish. A background note, its author not established, asks that a named person be listed in the research. None of it gave a count, and I opened none of those places. In the input itself, `sites.csv` calls S00 "Lop Nur (ground zero)" and comments in the decoder programs mention three patches in orbit 9992. None of this changed the method.
''' % ('\n'.join(T), '\n'.join(B), '\n'.join('%d. %s: %s' % (k, D[k], L[k]) for k in D), ns, sy['1979'], sy['1980'], sy['1981'], nl))
