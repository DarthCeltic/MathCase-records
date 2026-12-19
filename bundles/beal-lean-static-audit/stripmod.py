import re
def strip(s):
    out=[];i=0;n=len(s);depth=0
    while i<n:
        c=s[i]
        if depth>0:
            if s.startswith('/-',i): depth+=1;out.append('  ');i+=2;continue
            if s.startswith('-/',i): depth-=1;out.append('  ');i+=2;continue
            out.append('\n' if c=='\n' else ' ');i+=1;continue
        if s.startswith('/-',i): depth=1;out.append('  ');i+=2;continue
        if s.startswith('--',i):
            while i<n and s[i]!='\n': out.append(' ');i+=1
            continue
        m=re.compile(r'r(#*)"').match(s,i) if c=='r' and (i==0 or not (s[i-1].isalnum() or s[i-1] in "_'.")) else None
        if m:
            end='"'+m.group(1);j=s.find(end,m.end());j=n if j<0 else j+len(end)
            out.append(re.sub(r'[^\n]',' ',s[i:j]));i=j;continue
        if c=='"':
            j=i+1
            while j<n and s[j]!='"':
                j+=2 if s[j]=='\\' else 1
            j=min(j+1,n);out.append('"'+re.sub(r'[^\n]',' ',s[i+1:j-1])+'"');i=j;continue
        if c=="'" and (i==0 or not (s[i-1].isalnum() or s[i-1] in "_'")):
            m=re.compile(r"'(\\.[0-9a-fx]*|[^\\'])'").match(s,i)
            if m: out.append("'"+' '*(m.end()-i-2)+"'");i=m.end();continue
        out.append(c);i+=1
    return ''.join(out)
