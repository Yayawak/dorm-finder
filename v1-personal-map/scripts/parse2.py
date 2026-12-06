import zipfile,json,sys
import xml.etree.ElementTree as ET
T='{urn:oasis:names:tc:opendocument:xmlns:table:1.0}';X='{urn:oasis:names:tc:opendocument:xmlns:text:1.0}';O='{urn:oasis:names:tc:opendocument:xmlns:office:1.0}'
XL='{http://www.w3.org/1999/xlink}'
root=ET.fromstring(zipfile.ZipFile(sys.argv[1]).read('content.xml'))
res={}
for t in root.iter(T+'table'):
    rows=[]
    for r in t.iter(T+'table-row'):
        cells=[]
        for c in r:
            if c.tag not in (T+'table-cell',T+'covered-table-cell'):continue
            n=int(c.get(T+'number-columns-repeated','1'))
            s='\n'.join(''.join(p.itertext()) for p in c.findall(X+'p'))
            hrefs=[a.get(XL+'href') for a in c.iter(X+'a')]
            f=c.get(T+'formula')
            v={'t':s}
            if hrefs:v['h']=hrefs
            if f and 'HYPERLINK' in f.upper(): v['f']=f
            cells += [v]*min(n,50)
        while cells and not cells[-1]['t'] and 'h' not in cells[-1]:cells.pop()
        if cells: rows.append(cells)
    res[t.get(T+'name')]=rows
json.dump(res,open('data2.json','w'),ensure_ascii=False)
