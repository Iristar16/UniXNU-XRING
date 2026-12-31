"""Offline assertions on public gitlink metadata, not a build test."""
import json, pathlib, re, sys
v=json.loads(pathlib.Path(sys.argv[1]).read_text()); rows=v['manifests']
checks=[]
def check(name, ok):
    checks.append({'case':name,'pass':bool(ok)}); assert ok,name
hex40=lambda s: bool(re.fullmatch(r'[0-9a-f]{40}',s))
for row in rows:
    check(row['release']+' metadata '+row['sha'][:7], all(hex40(row[k]) for k in ('sha','tree','xnu','AvailabilityVersions','Libc','IOKitUser','Libsystem')))
a,b=[next(r for r in rows if r['release']==name) for name in ('macOS 26.4','macOS 26.5')]
tag={r['repo']:r['commit'] for r in v['release_tags']}
check('26.5 pinned XNU release',b['xnu']==tag['apple-oss-distributions/xnu'])
check('26.5 pinned AvailabilityVersions release',b['AvailabilityVersions']==tag['apple-oss-distributions/AvailabilityVersions'])
check('26.4 and 26.5 share availability source',a['AvailabilityVersions']==b['AvailabilityVersions'])
check('26.4 vs 26.5 XNU differs',a['xnu']!=b['xnu'])
check('26.4 vs 26.5 Libc commits differ',a['Libc']!=b['Libc'])
for r in v['libc_26_4_to_26_5']:
    check('unchanged input '+r['path'], hex40(r['earlier_blob']) and r['earlier_blob']==r['matched_release_blob']==r['earlier_blob'] and r['identical'])
check('older release not equivalent', any(r['AvailabilityVersions']!=b['AvailabilityVersions'] for r in rows if r['release']=='macOS 26.3'))
check('metadata does not grant execution or integration evidence',not any(v[k] for k in ('availability_cli_executed','availability_redistributed','target_compatibility_tested','sdk_assembled','hardware_tested')))
print(json.dumps({'scope':'offline public metadata assertions only','pass_count':sum(c['pass'] for c in checks),'tests':checks},indent=2))
