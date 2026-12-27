"""Verify that each legal chapter result routes to a tested variant. No engine or internet required."""
from pathlib import Path
from itertools import product
import json

def check(condition,message):
    if not condition:raise ValueError(message)
base=Path(__file__).resolve().parents[1]/'Design'
entries=[l for name in ('levels','alt') for l in json.loads((base/(name+'.json')).read_text(encoding='utf-8'))]
by_id={l['id']:l for l in entries}
check(len(entries)==len(by_id)==41, 'Duplicate ID or missing fixture')
gates={6:7,12:13,18:20,24:25,30:None}
tracks=list(product('AB','AB','AB','ABC','AB'))
allvisited=set()
for flags in tracks:
    selected={n:f for n,f in zip(gates,flags)}
    for n,k in gates.items():
        if k is not None:selected[k]=selected[n]
    for n in range(1,31):
        flag=selected.get(n,'A')
        key=f'{n:02}{flag}'
        l=by_id[key]
        check(l['n']==n and l['goal'] and l['title'] and l['branch'], key+' bad metadata')
        check(l['turnLimit']==(1 if n<25 else 2 if n<=27 else 3 if n<30 else 4),key+' bad turn budget')
        check(l['ruleVersion']=='0.2',key+' unknown ruleset')
        allvisited.add(key)
        if n in gates:
            seen={w['lane'] for w in l['turns'][-1]['waves']}
            check(seen=={'A':{0},'B':{1},'C':{0,1}}[flag], key+' wrong branch')
        if n==30:
            check(l.get('finalGate')==dict(unlockTurn=4,holdTailOfEachLane=1,finalWaveLimit=1),key+' wrong gate')
check(allvisited==set(by_id),'orphan solutions')
for n in (7,13,20,25):
    variants=[e for e in entries if e['n']==n]
    check(len(set(e['board'] for e in variants))==len(variants),str(n)+' identical variants')
print(f'OK | {len(tracks)} end-to-end route combinations | {len(allvisited)} tested solution IDs | 5 gates')
