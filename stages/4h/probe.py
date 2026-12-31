"""Read-only evidence gate for a pinned public research snapshot.
This checks recorded evidence, not the correctness of all underlying experiments.
No network, system changes, target builds or device access.
"""
import argparse,copy,hashlib,json,pathlib,re,subprocess
EXPECTED_SNAPSHOT="d696cfc1de5ecf101279e70bf29d01909508e5fb"
EXPECTED_PIN_SHA256="1dee0a4239dd451521556927bea0b825764fedb456baf453880b47384c9c8bb2"
class Rejected(ValueError):pass
def require(ok,message):
 if not ok:raise Rejected(message)
def equal(value,expected,message):
 require(type(value) is type(expected) and value==expected,message)
def blob(raw):
 return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def verify_pins(pins,raw):
 require(type(pins) is dict and type(pins.get('schema')) is int and pins['schema']==1,'pin schema')
 equal(pins.get('snapshot_commit'),EXPECTED_SNAPSHOT,'snapshot identity')
 require(type(pins.get('files')) is list,'pins format')
 paths=set();records={}
 for entry in pins['files']:
  require(type(entry) is dict and type(entry.get('path')) is str and type(entry.get('sha')) is str,'pin type')
  p=entry['path'];sha=entry['sha'];parts=pathlib.PurePosixPath(p).parts
  require(not p.startswith('/') and '..' not in parts and p.startswith('stages/') and p.endswith('.json'),'pin path')
  require(p not in paths and re.fullmatch(r'[0-9a-f]{40}',sha) is not None,'pin identity')
  paths.add(p);require(p in raw,'missing evidence '+p)
  require(blob(raw[p])==sha,'changed evidence '+p)
  obj=json.loads(raw[p]);require(type(obj) is dict,'evidence shape '+p);records[p]=obj
 require(len(paths)==30 and set(raw)==paths,'file count')
 return records
def assess(r):
 get=lambda stage:r[f'stages/{stage}/checks.json']
 index=r['stages/index.json'];stages=[x['id'] for x in index['stages']]
 equal(len(stages),55,'snapshot stage count')
 require(len(set(stages))==len(stages),'duplicate stage')
 for stage in ['3G','3K','3L','3M','3N','3O','3T','3U','3V','3Y','3Z','4A','4B','4C','4D','4E','4F','4G']:require(stage in stages,'missing stage')
 equal(index['physical_devices_tested'],[],'physical device evidence absent')
 equal(index['macos_booted'],False,'macOS boot not established')
 equal(index['handoff_performed'],False,'handoff not established')
 for p,obj in r.items():
  for key in ('hardware_tested','physical_device_tested','actual_device_tested','device_tested',
              'target_os_tested','sdk_assembled','sdk_used','target_executed','target_linked',
              'apple_linked_or_executed','apple_linked','apple_executed','system_build'):
   if key in obj:equal(obj[key],False,p+' '+key)
 g=get('3g');equal(g['mig']['syntax_exit'],1,'MIG syntax unresolved');equal(g['iig']['syntax_exit'],1,'IIG syntax unresolved')
 equal(g['object_emitted'],False,'target generated object absent')
 equal(get('3k')['closure_verified'],False,'header closure absent')
 m=get('3m');equal(m['pass_count'],33,'POSIX check count');equal(m['full_target_headers_verified'],False,'target headers absent')
 n=r['stages/3n/evidence.json'];equal(n['availability_root_license_file_found'],False,'standalone tool license not evidenced')
 equal(n['target_compatibility_tested'],False,'target compatibility not tested')
 o=r['stages/3o/evidence.json'];equal(o['target_headers_complete'],False,'complete target headers not evidenced')
 equal(o['compilation_attempted'],False,'target compile not attempted')
 equal(get('3n')['pass_count'],20,'release provenance count');equal(get('3o')['count'],10,'metadata count')
 l=get('3l');equal(len(l['platforms']),3,'platform count')
 require(all(x['repeat_equal'] is True for x in l['platforms']),'reproduction')
 for stage,count,key in [('3p',162817,'cases'),('3q',255212,'operations'),('3r',121000,'cases')]:
  v=get(stage);equal(v[key],count,stage+' count');equal(v['mismatches'],0,stage+' mismatch')
 s=get('3s');counts=s['counts'];equal(s['input_events'],counts['clock_rejected']+counts['queue_backpressure']+counts['delivered'],'pipeline conservation')
 equal(s['mismatches'],0,'pipeline mismatch');equal(s['input_events'],24576,'pipeline count')
 t=get('3t');equal(t['compiler_target'],'aarch64-linux-gnu','generic target identity')
 require(all(v==t['outputs']['independent'] for v in t['outputs'].values()),'arithmetic mismatch')
 for k in ('aarch64_dynamic','aarch64_static'):equal(t['elf'][k]['machine'],183,'AArch64 ELF machine')
 equal(len(r['stages/3t/manifest.json']['packages']),21,'packages')
 u=get('3u');equal(u['per_architecture_individual_cases'],539029,'generic differential count')
 for mode in ('static','dynamic'):
  equal(u['end_to_end'][mode]['matching_published_json'],True,'pipeline comparison')
  for row in u['individual'][mode].values():equal(row['matching_published_json'],True,'case comparison')
 v=get('3v');equal(v['events_all_variants'],2052000,'thread count');equal(v['mismatches'],0,'thread mismatch')
 equal(v['memory_model_proof'],False,'finite test not complete proof')
 w=get('3w');equal(w['variants']['armv81_lse']['executions']['generic_baseline_model']['returncode'],-4,'feature mismatch')
 x=get('3x');equal(x['guarded_rejections'],2,'guarded feature count')
 y=get('3y')['target_results'];equal(y['aarch64-linux-gnu']['layout']['long_double'],16,'Linux long double')
 equal(y['arm64-apple-macos13.0']['layout']['long_double'],8,'Apple target long double')
 equal(y['arm64-apple-macos13.0']['object']['type'],1,'relocatable Mach-O only')
 z=get('3z')['targets'];equal(z['aarch64-linux-gnu']['va_list_size'],32,'Linux va_list')
 equal(z['arm64-apple-macos13.0']['va_list_size'],8,'Apple va_list')
 a=get('4a');equal(len(a['objects']),4,'object configurations');require(all(a['negative_controls'].values()),'invalid-format controls')
 b=get('4b');equal(len(b['variants']),4,'link configurations')
 require(all(x['output_sha256']==b['native_expected_sha256'] for x in b['variants'].values()),'link output mismatch')
 c=get('4c');require(all(x is True for x in c['negative'].values()),'shared-library controls')
 d=get('4d');equal(d['total_linux_cases'],80032,'weak symbol cases')
 e=get('4e');equal(e['actual_wrong_order_rejected'],True,'archive order')
 f=get('4f')['layouts'];equal(f['aarch64-linux-gnu']['this_adjust_bytes'],40,'Linux thunk adjustment')
 equal(f['arm64-apple-macos13.0']['this_adjust_bytes'],24,'Apple thunk adjustment')
 h=get('4g');equal(h['cases_per_configuration'],sum(h['expected_counts'].values()),'record count conservation')
 equal(h['mismatches'],0,'fixed interface mismatch')
 supported={
 'public_source_provenance':'verified_public_metadata',
 'host_generator_and_math':'verified_host_experiments',
 'generic_linux_aarch64_user_mode':'verified_emulated_linux_user_space',
 'apple_arm64_compiler_layout':'verified_static_compiler_observations'}
 blocked={
 'complete_target_headers_sdk':'not_established',
 'generated_target_code_compilation':'not_established',
 'authorized_compatible_target_system_libraries':'not_established',
 'target_system_build_or_link':'not_established',
 'physical_xring_hardware_functionality':'not_established',
 'macos_boot_or_handoff':'not_established'}
 return {'supported_claims':supported,'blocked_claims':blocked,'snapshot_stage_count':len(stages),
  'observations':{'host_math_cases':get('3p')['cases'],'emulated_individual_cases_per_link_configuration':u['per_architecture_individual_cases'],
  'synthetic_pipeline_input_events':s['input_events'],'thread_event_executions_across_configurations':v['events_all_variants'],
  'fixed_byte_cases_per_configuration':h['cases_per_configuration']},
  'note':'Recorded evidence only; counts overlap across experiments and must not be added as unique cases.'}
def claim(assessment,name):
 require(type(name) is str and name in assessment['supported_claims'],'unestablished claim: '+str(name))
 return assessment['supported_claims'][name]
def tests(pins,raw,records,assessment):
 out={}
 def rejected(name,fn):
  try:fn()
  except (Rejected,KeyError,TypeError,ValueError):out[name]=True;return
  raise AssertionError('negative accepted '+name)
 def mutated(p,k,v):
  data=copy.deepcopy(records);data[p][k]=v;return data
 p=next(iter(raw))
 miss=dict(raw);del miss[p];rejected('missing_evidence',lambda:verify_pins(pins,miss))
 changed=dict(raw);changed[p]+=b' ';rejected('altered_blob',lambda:verify_pins(pins,changed))
 wrong=copy.deepcopy(pins);wrong['snapshot_commit']='0'*40;rejected('wrong_snapshot',lambda:verify_pins(wrong,raw))
 dup=copy.deepcopy(pins);dup['files'].append(dup['files'][0]);rejected('duplicate_pin',lambda:verify_pins(dup,raw))
 unsafe=copy.deepcopy(pins);unsafe['files'][0]['path']='stages/../outside.json';rejected('unsafe_path',lambda:verify_pins(unsafe,raw))
 rejected('boolean_as_integer',lambda:assess(mutated('stages/3t/checks.json','hardware_tested',0)))
 rejected('overstated_target_boot',lambda:assess(mutated('stages/index.json','macos_booted',True)))
 rejected('overstated_device',lambda:assess(mutated('stages/4g/checks.json','physical_device_tested',True)))
 rejected('wrong_execution_origin',lambda:assess(mutated('stages/3t/checks.json','compiler_target','arm64-apple-macos')))
 rejected('wrong_count',lambda:assess(mutated('stages/4g/checks.json','cases_per_configuration',56001)))
 modified=copy.deepcopy(records);modified['stages/3u/checks.json']['end_to_end']['static']['matching_published_json']=False
 rejected('differential_mismatch',lambda:assess(modified))
 for k in assessment['blocked_claims']:rejected('refuse_'+k,lambda k=k:claim(assessment,k))
 rejected('unknown_claim',lambda:claim(assessment,'unmeasured_hardware_speed'))
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--pins',type=pathlib.Path,required=True)
 group=p.add_mutually_exclusive_group(required=True);group.add_argument('--snapshot-dir',type=pathlib.Path);group.add_argument('--repo',type=pathlib.Path)
 p.add_argument('--claim');args=p.parse_args()
 pin_bytes=args.pins.read_bytes();require(hashlib.sha256(pin_bytes).hexdigest()==EXPECTED_PIN_SHA256,'modified pin manifest')
 pins=json.loads(pin_bytes);raw={}
 for x in pins['files']:
  path=x['path'];require(isinstance(path,str) and path.startswith('stages/') and '..' not in pathlib.PurePosixPath(path).parts and path.endswith('.json'),'pin path')
  if args.snapshot_dir:raw[path]=(args.snapshot_dir/path).read_bytes()
  else:raw[path]=subprocess.check_output(['git','-C',str(args.repo),'show',pins['snapshot_commit']+':'+path])
 records=verify_pins(pins,raw);assessment=assess(records)
 result={'snapshot_commit':pins['snapshot_commit'],'verified_blobs':len(records),**assessment,
 'negative_controls':tests(pins,raw,records,assessment)}
 if args.claim:result['requested_claim']=claim(assessment,args.claim)
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':
 try:main()
 except (Rejected,KeyError,TypeError,ValueError,OSError,subprocess.CalledProcessError) as error:raise SystemExit('REJECTED: '+str(error))
