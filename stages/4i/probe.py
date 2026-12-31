"""Offline consistency checks on public upstream delta metadata only."""
import json,pathlib,sys
v=json.loads(pathlib.Path(sys.argv[1]).read_text());checks={}
def check(name,ok):
 checks[name]=bool(ok)
 if not ok:raise ValueError(name)
check('upstream two ahead and no behind',v['compare']['ahead']==2 and v['compare']['behind']==0 and len(v['compare']['commits'])==2)
check('complete metadata trees',all(t['truncated'] is False for t in v['trees']))
check('path count conservation',sum(v['change_class_counts'].values())==v['changed_paths']==129)
check('zero other paths',v['non_documentation_or_catalog_changes']==0 and v['build_source_paths_changed'] is False)
check('no changed path exact model names',v['model_named_changed_paths']==0)
check('root catalog target patterns absent',all(x['counts']['o3']==x['counts']['target_model']==x['counts']['board']==0 for x in v['root_catalog']))
check('title catalog exact match absent',all(x['exact_matches']==0 for x in v['title_catalog'].values()))
check('no public releases returned',v['public_releases_count']==0)
check('no new target dependency or physical evidence claimed',v['new_target_dependency_evidence_observed'] is False and v['physical_device_tested'] is False)
print(json.dumps({'checks':checks,'count':len(checks),'scope':'offline metadata consistency only'},indent=2,sort_keys=True))
