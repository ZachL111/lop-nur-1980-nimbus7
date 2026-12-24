import sys, pypdf
r=pypdf.PdfReader(sys.argv[1]); print('pages',len(r.pages))
a,b=int(sys.argv[2]),int(sys.argv[3])
for i in range(a,min(b,len(r.pages))): print('=== page',i+1); print(r.pages[i].extract_text())
