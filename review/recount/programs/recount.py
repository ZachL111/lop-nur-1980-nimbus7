"""main table once more from trials.csv alone, with other code than the count; day resampling and binomial limit again"""
import csv, json, collections, random
from scipy.stats import beta
W = 'indep/work/'
T = list(csv.DictReader(open(W + 'trials.csv'))); R = json.load(open(W + 'results.json'))['main']; bad = 0
def limit(k, n): k, n = k / 2, n / 2; return beta.ppf(0.95, k + 1, n - k)
def two(k, n): k, n = k / 2, n / 2; return beta.ppf(0.975, k + 1, n - k)
def days(t, col):
    d = collections.defaultdict(lambda: [0, 0])
    for r in t: q = d[r['image_time_utc'][:10]]; q[0] += 1; q[1] += r[col] != ''
    v = list(d.values()); g = random.Random(7); s = []
    for _ in range(4000):
        c = [v[g.randrange(len(v))] for _ in v]; s.append(sum(x[1] for x in c) / sum(x[0] for x in c))
    s.sort(); return s[int(0.95 * len(s))], s[int(0.975 * len(s))]
for name, use, col in (('main', 'counted', 'deepest_strict_patch_K'), ('loose', 'counted', 'deepest_loose_patch_K'), ('anysky', 'counted_any_sky', 'deepest_strict_patch_K')):
    for y in ('all', '1979', '1980', '1981'):
        t = [r for r in T if r[use] == 'yes' and (y == 'all' or r['image_time_utc'].startswith(y))]; h = [float(r[col]) for r in t if r[col]]; m = R[name] if y == 'all' else R['years'][y][name]
        same = (len(t), len(h), round(max(h), 1), sum(x >= 60 for x in h)) == (m['trials'], m['hits'], round(m['deepest'], 1), m['hits60']); bad += not same
        print('%-7s %-5s trials %4d hits %2d rate %.2f%% deepest %.1f >=60: %d | binomial half: one-sided %.2f%% two-sided upper %.2f%% | days one-sided %.2f%% two-sided upper %.2f%% | results.json upper %.2f%% %s' % ((name, y, len(t), len(h), 100 * len(h) / len(t), max(h), sum(x >= 60 for x in h), 100 * limit(len(h), len(t)), 100 * two(len(h), len(t))) + tuple(100 * q for q in days(t, col)) + (100 * m['upper95'], 'same' if same else 'DIFFERENT')))
print('differences:', bad)
P = list(csv.DictReader(open(W + 'patches.csv'))); c = collections.Counter((p['isolation'], p['time_utc'][:4]) for p in P); print(dict(c), len(P))
