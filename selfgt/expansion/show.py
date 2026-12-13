import json, sys
L={json.loads(l)['instance_id']:json.loads(l) for l in open('data/livesqlbench-sqlite/livesqlbench_data_sqlite.jsonl')}
M={json.loads(l)['instance_id']:json.loads(l) for l in open('data/mini-interact/mini_interact.jsonl')}
for iid in sys.argv[1:]:
    m=M[iid]; print('=====',iid,m['conditions'])
    print('CLR:',L[iid]['query'])
    for a in m['user_query_ambiguity'].get('critical_ambiguity',[])+m['user_query_ambiguity'].get('non_critical_ambiguity',[]):
        print('  UQ',a['type'][:14],'|',a['term'],'|',' '.join((a['sql_snippet'] or '').split()))
    for a in m['knowledge_ambiguity']:
        print('  KA',a['term'],'| del',a['deleted_knowledge'],'|',' '.join((a['sql_snippet'] or '').split()))
