import sys, pypdf
r = pypdf.PdfReader('indep2/input/docs/thir_guide.pdf')
for i in map(int, sys.argv[1].split(',')):
    w = pypdf.PdfWriter(); w.add_page(r.pages[i-1]); w.write('indep2/work/guide/g%03d.pdf' % i)
