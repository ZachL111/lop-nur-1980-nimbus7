import sys, pypdf, io
from PIL import Image
r = pypdf.PdfReader(sys.argv[1])
for i in map(int, sys.argv[2].split(',')):
    for k, im in enumerate(r.pages[i - 1].images):
        a = im.image.convert('L'); w = int(sys.argv[3]); a = a.resize((w, int(a.size[1] * w / a.size[0]))); a.save('indep2/work/guide_p%d_%d.png' % (i, k)); print(i, k, im.image.size, a.size)
