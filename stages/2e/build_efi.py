from lab import *
run(ZIG,"fmt","probe.zig")
stage()
run(ZIG,"build-exe","app.zig","-target","aarch64-uefi","-O","ReleaseSmall","-j1","-femit-bin=diagnostic.efi")
image=D/"diagnostic.efi"
info=pe_info(image.read_bytes())
info.update(sha256=digest(image),bios=digest(BIOS),sources={k:digest(D/k) for k in ("app.zig","reader.zig","pins.zig","platform.zig")})
(D/"image.json").write_text(json.dumps(info,indent=2))
print(info["machine"],info["subsystem"],info["bytes"])
