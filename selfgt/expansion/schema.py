import sys, re, json
db=sys.argv[1]; want=set(a.lower() for a in sys.argv[2:])
txt=open(f'data/mini-interact/{db}/{db}_schema.txt').read()
for m in re.finditer(r'CREATE TABLE "?(\w+)"? \((.*?)\n\);', txt, re.S):
    t=m.group(1); cols=[l.strip().split()[0] for l in m.group(2).split('\n') if l.strip() and not l.strip().startswith(('PRIMARY','FOREIGN','--'))]
    fks=re.findall(r'FOREIGN KEY \((\w+)\) REFERENCES (\w+)\((\w+)\)', m.group(2))
    if not want or t.lower() in want: print(t, ':', ', '.join(cols), '| FK', fks)
