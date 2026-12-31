import concurrent.futures, hashlib, json, lzma, pathlib, subprocess
root=pathlib.Path.cwd(); packages=root/'packages'; packages.mkdir(exist_ok=True)
index=root/'Packages-amd64.xz'
assert hashlib.sha256(index.read_bytes()).hexdigest()=='be3d7d96a040eda0505c1808cccc67f183bbc05dff0842c50f88e6c396557412'
names='clang-19 libclang-cpp19 libllvm19 libclang-common-19-dev llvm-19-linker-tools libclang1-19 libz3-4'.split()
s=lzma.decompress(index.read_bytes()).decode()
entries={}
for p in s.split('\n\n'):
 x=dict(line.split(': ',1) for line in p.splitlines() if ': ' in line and not line.startswith(' '))
 if x.get('Package') in names:
  entries[x['Package']]={k:x[k] for k in ('Package','Version','Architecture','Filename','Size','SHA256')}
assert set(entries)==set(names),(set(names)-set(entries))
def verify(f,e):
 return f.is_file() and f.stat().st_size==int(e['Size']) and hashlib.sha256(f.read_bytes()).hexdigest()==e['SHA256']
def get(name):
 e=entries[name]; fn=packages/pathlib.Path(e['Filename']).name
 assert e['Filename'].startswith('pool/main/') and '..' not in pathlib.PurePosixPath(e['Filename']).parts
 if not verify(fn,e):
  partial=fn.with_suffix('.part')
  subprocess.run(['curl','-fSs','--max-time','90','https://deb.debian.org/debian/'+e['Filename'],'-o',str(partial)],check=True)
  assert verify(partial,e), name
  partial.replace(fn)
 metadata=subprocess.check_output(['dpkg-deb','-f',str(fn),'Package','Version','Architecture'],text=True)
 parsed=dict(line.split(': ',1) for line in metadata.splitlines())
 assert all(parsed[k]==e[k] for k in ('Package','Version','Architecture')),name
 print(name,e['Size'],'verified',flush=True)
 return str(fn.relative_to(root))
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 paths=list(pool.map(get,names))
manifest={'index_sha256':hashlib.sha256(index.read_bytes()).hexdigest(),'packages':[entries[n] for n in names],'total_bytes':sum(int(entries[n]['Size']) for n in names)}
(root/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
out=root/'isolated-root';out.mkdir(exist_ok=True)
for path in paths:
 subprocess.run(['dpkg-deb','-x',str(root/path),str(out)],check=True)
print('Extracted',len(paths),'verified packages',manifest['total_bytes'],'bytes',flush=True)
