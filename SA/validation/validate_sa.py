"""Structural artifact checks; not a Mermaid renderer or behavioral verification."""
from pathlib import Path
from collections import Counter
import re, json
root=Path(__file__).resolve().parents[1]
m=json.loads((root/'validation/model.json').read_text())
P=m['processes']; F=m['flows']; levels=m['levels']
checks=[]
def check(ok,label):
    checks.append((bool(ok),label))
def nid(p):return 'P'+p.replace('.','_') if p in P else p
edge_re=r'^\s*(\w+)\s+(-->|-\.->)\|([^|]+)\|\s*(\w+)\s*$'
actual={}
for level, diagrams in levels.items():
    doc=(root/f'DFD/dfd_level_{level}.md').read_text()
    blocks=re.findall(r'```mermaid\n(.*?)```',doc,re.S)
    check(len(blocks)==len(diagrams),f'L{level}: diagram count')
    for block,(parent,edges) in zip(blocks,diagrams):
        got=re.findall(edge_re,block,re.M)
        expected=[(nid(a),'-.->' if F[f][2]=='Control' else '-->',f,nid(b)) for a,f,b in edges]
        check(Counter(got)==Counter(expected),f'L{level}/{parent}: actual diagram edges and categories')
        check(block.startswith('flowchart LR'),f'L{level}/{parent}: LR notation')
        actual[(int(level),parent)]=edges
        for p,(pl,pp,name,*_) in P.items():
            if pl==int(level) and (int(level)<2 or pp==parent):
                check(f'{nid(p)}(("{p} {name}"))' in block,f'L{level}: process {p} circle and name')
        if int(level)>0:
            prev=[e for _,es in levels[str(int(level)-1)] for e in es]
            expected_in=Counter((a,f) for a,f,b in prev if b==parent)
            expected_out=Counter((f,b) for a,f,b in prev if a==parent)
            children={p for p,v in P.items() if v[1]==parent and v[0]==int(level)}
            got_in=Counter((a,f) for a,f,b in edges if a not in children and b in children)
            got_out=Counter((f,b) for a,f,b in edges if a in children and b not in children)
            check(expected_in==got_in and expected_out==got_out,f'L{int(level)-1}→L{level}: parent {parent} balanced including peers')
events=(root/'event_list.md').read_text(); context=(root/'context_diagram.md').read_text()
names=re.findall(r'^\| (Front Sensor Input|Left Sensor Input|Right Sensor Input|Dust Sensor Input|Current Tick|Direction|Clean) \|',events,re.M)
c_edges=re.findall(edge_re,context,re.M)
check(Counter(names)==Counter(f for _,_,f,_ in c_edges),'Event List ↔ Context labels')
check(Counter((a,f,b) for a,_,f,b in c_edges)==Counter((a if a!='0' else 'Controller',f,b if b!='0' else 'Controller') for a,f,b in levels['0'][0][1]),'Context ↔ L0 directions and entities')
dd=(root/'data_dictionary.md').read_text(); ps=(root/'process_specification.md').read_text()
for level,diagrams in levels.items():
    ddpart=dd.split(f'## DFD Level {level} 증분\n',1)[1].split('\n## ',1)[0]
    for a,f,b in [e for _,es in diagrams for e in es]:
        rows=[s.split('|')[1:-1] for s in ddpart.splitlines() if s.startswith(f'| {f} |')]
        check(bool(rows) and a in [s.strip() for s in rows[0][4].split(',')] and b in [s.strip() for s in rows[0][5].split(',')],f'L{level}: dictionary {a} → {f} → {b}')
for pid,(lev,parent,name,logic,trig,req) in P.items():
    section=ps.split(f'### {pid} {name}\n',1)
    check(len(section)==2,f'PSPEC {pid}: present')
    if len(section)!=2:continue
    section=section[1].split('\n### ',1)[0]
    edges=[e for _,es in levels[str(lev)] for e in es]
    for heading,values in [('Inputs',{f for a,f,b in edges if b==pid}),('Outputs',{f for a,f,b in edges if a==pid})]:
        observed=section.split(f'#### {heading}\n\n',1)[1].split('\n\n',1)[0]
        check(set(observed.split(', '))==values,f'PSPEC {pid}: exact {heading}')
    check(f'| Parent Process | {parent or "None"} |' in section,f'PSPEC {pid}: parent')
check(len(re.findall(r'^### \d',ps,re.M))==len(P),f'All {len(P)} processes have exactly one specification; no Level 4 PSPEC')
fsm=(root/'DFD/dfd_level_4_fsm.md').read_text()
for i,block in enumerate(re.findall(r'```mermaid\n(.*?)```',fsm,re.S),1):
    states=set(re.findall(r'^\s*state ".*" as (\w+)$',block,re.M))
    es=re.findall(r'^\s*(\[\*\]|\w+) --> (\w+) : .+$',block,re.M)
    # Initial arrow has no label by Mermaid convention.
    es+=re.findall(r'^\s*(\[\*\]) --> (\w+)\s*$',block,re.M)
    check(block.startswith('stateDiagram-v2') and all(a in states or a=='[*]' for a,b in es) and all(b in states for a,b in es),f'FSM {i}: declared states and notation')
    reached={'[*]'}
    for _ in range(len(states)+1):reached.update(b for a,b in es if a in reached)
    check(states<=reached,f'FSM {i}: syntactic reachability only')
# Current Tick is an external data value at every decomposition boundary.
for level,dest in [('0','0'),('1','2'),('2','2.2'),('3','2.2.1')]:
    check(sum(edge==['Clock','Current Tick',dest] for _,edges in levels[level] for edge in edges)==1,
          f'L{level}: Current Tick reaches {dest} exactly once')
check(F['Current Tick'][2]=='Data','Current Tick is Data, not a Boolean sensor/control pulse')
check('`Current Tick`' in fsm.split('- 입력:',1)[1].split('\n',1)[0], 'FSM boundary consumes Current Tick')
check('elapsed := Current Tick - boost_started_tick' in fsm and 'boost_started_tick := Current Tick' in fsm,
      'FSM derives elapsed from external Tick and saved start')
for level in range(4):
    doc=(root/f'DFD/dfd_level_{level}.md').read_text()
    check('Clock["시간 제공부"]' in doc,f'L{level}: declares time provider')
failed=[label for ok,label in checks if not ok]
report={'scope':'Static structure only. No Mermaid render, simulation, execution, or completeness proof.','checks':len(checks),'passed':sum(ok for ok,_ in checks),'failed':failed,'details':[{'passed':ok,'check':label} for ok,label in checks]}
(root/'validation/results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='details'},ensure_ascii=False,indent=2))
raise SystemExit(bool(failed))
