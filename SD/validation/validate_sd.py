"""Static SD document checks. Does not execute the RVC or parse/render Mermaid."""
from pathlib import Path
from collections import Counter
import re,json,hashlib
r=Path(__file__).resolve().parents[1]
s=(r/'structure_chart.md').read_text();t=(r/'transform_analysis.md').read_text()
sa=json.loads((r.parent/'SA/validation/model.json').read_text())
checks=[]
def check(ok,name):checks.append({'passed':bool(ok),'check':name})
def section(name,next_name):return s.split(name,1)[1].split(next_name,1)[0]
def rows(text):return [[c.strip() for c in line.split('|')[1:-1]] for line in text.splitlines() if line.startswith('|') and not line.startswith('|---')]
blocks=re.findall(r'```mermaid\n(.*?)```',s,re.S)
chart=blocks[0]
nodes=set(re.findall(r'^\s*(\w+)\[',chart,re.M))
edges=re.findall(r'^\s*(\w+) -->\|CALL [^|]+\| (\w+)\s*$',chart,re.M)
check(chart.startswith('flowchart TB'),'Structure Chart uses TB')
check(len(nodes)==14,'14 design modules declared')
check(all(a in nodes and b in nodes for a,b in edges),'All call endpoints declared')
indegree=Counter(b for a,b in edges)
check({n for n in nodes if indegree[n]==0}=={'Main'},'Main is sole root')
check(('Main','Controller') in edges,'Main calls Controller')
check(all(indegree[n]==1 for n in nodes if n!='Main'),'Each nonroot module has one caller')
reachable={'Main'}
for _ in nodes:reachable.update(b for a,b in edges if a in reachable)
check(reachable==nodes and len(edges)==len(nodes)-1,'Call tree reachable and acyclic')
desc=rows(section('## 4. Module Descriptions','## 5. Module Interfaces'))[1:]
check({row[0] for row in desc}==nodes,'Responsibilities cover all modules')
for name,resp,called in desc:
 expected=set() if called=='없음' else set(called.split(', '))
 check(expected=={b for a,b in edges if a==name},f'{name}: described callees match chart')
iface=rows(section('### 호출별 인터페이스','## 6. SA-to-SD Traceability'))[1:]
actual={(row[0],row[1]) for row in iface if row[0]!='실행 환경'}
check(actual==set(edges),'Interface table exactly covers call edges')
for row in iface:check(len(row)==5 and all(row),f'{row[1]}: inputs, returns and control documented')
trace=rows(section('## 6. SA-to-SD Traceability','## 7. 실행 순서 및 FSM 계약'))[1:]
check({row[0] for row in trace}==set(sa['processes']),'All SA Level 0-3 processes mapped')
covered=set()
for pid,name,mods,why in trace:
 check(name==sa['processes'][pid][2],f'SA {pid}: process name preserved')
 mapped=set(mods.split(', '));covered|=mapped
 check(mapped<=nodes and bool(why),f'SA {pid}: declared modules and rationale')
check(covered==nodes,'Every SD module has SA traceability')
for token in ['Obstacle Status','Dust Status','Current Tick','Obstacle Situation','Action Plan','Motion Intent','Cleaning Intent']:
 check(token in t and token in sa['flows'],f'Transform boundary flow: {token}')
leaf_ids={'1.1','1.2','2.1','2.2.1','2.2.2','3.1','3.2'}
tr={row[0] for row in rows(t) if row and row[0] in sa['processes']}
check(leaf_ids<=tr,'Transform analysis covers all SA leaves')
for p in r.glob('*.md'):
 for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if '://' not in target:check((p.parent/target.split('#')[0]).exists(),f'{p.name}: link {target}')
check('Clock -->|Current Tick| P221' in t,'Transform: external Current Tick reaches Central')
check('RP -.->|D: Current Tick = Progress.now_tick; C: turn_complete| C' in s,
      'Information exchange: ReadProgress returns Tick as data')
check('C -.->|D: Evaluation and Current Tick; C: turn_complete and context| AF' in s,
      'Information exchange: Controller passes Tick to AdvanceFSM')
check(any(row[0]=='Controller' and row[1]=='ReadProgress' and 'Current Tick' in row[3] for row in iface),
      'ReadProgress interface traces return to Current Tick')
check('now_tick - boost_started_tick >= 3' in s,'SD elapsed calculation uses saved start')
result={'scope':'Static document structure and traceability only; no execution, formal FSM proof or Mermaid rendering.','checks':len(checks),'passed':sum(c['passed'] for c in checks),'failed':[c['check'] for c in checks if not c['passed']],'details':checks}
(r/'validation/results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='details'},ensure_ascii=False,indent=2))
raise SystemExit(bool(result['failed']))
