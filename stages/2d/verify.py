"""Offline acceptance checks. No writes outside this directory."""
import json
import struct
import sys
import unittest
from hashlib import sha256
from o3 import HERE, GIC, RSV, decode, describe
from profiles import BOARDS, inspect_sample

LOCAL = HERE.parent
BASE = LOCAL.parent
FOLD = LOCAL/"lhasa"
MATRIX = LOCAL/"xring-matrix"
PAD = LOCAL/"firmware"
samples = {"Q81A": (PAD/"q81a.dtb").read_bytes(), "Q18": (FOLD/"q18.dtb").read_bytes()}


def load(path):
    return json.loads(path.read_bytes())


def digest(blob):
    return sha256(blob).hexdigest()


class Check(unittest.TestCase):
    def test_01_provenance(self):
        old = load(BASE/"research/uefi.json")["images"]
        fold = load(FOLD/"manifest.json")
        self.assertIn("pre-device=lhasa", fold["identity"])
        self.assertIn("pre-device=yingtian",load(BASE/"research/ota.json")["ota"])
        for name, pin in [("Q81A",old["replay-q81a"]["embedded_dtb_sha256"]),
                          ("Q18",fold["merged_sha256"])]:
            self.assertEqual(digest(samples[name]),pin)
            self.assertEqual(BOARDS[name][2],pin)
        self.assertEqual(digest((BASE/"uefi/platform.zig").read_bytes()),
                         "be3e8ecabf27939a151b11e65433012ef5fc9e04957646bd1a305ab8cb2c60c5")

    def test_02_independent_descriptors(self):
        a,b = [inspect_sample(samples[name],name) for name in ("Q81A","Q18")]
        self.assertEqual(a,b)
        reference=load(FOLD/"comparison.json")
        for key in ("pad","fold"):
            p=reference[key]
            self.assertEqual(sum(a["cpu_clusters"],[]),p["cpu_reg"])
            self.assertEqual(a["psci"],p["psci_method"])
            for field in ("timer_ppi","gic","memory"):
                self.assertEqual(a[field],p[field])
        rr=list(a["reserved"].values())
        self.assertEqual([sum(r["kind"]==k for r in rr) for k in ("fixed","dynamic","placeholder")],[31,12,1])
        self.assertEqual(sum(r["disabled"] for r in rr),6)
        self.assertTrue(all(("regions" in r)==(r["kind"]=="fixed") for r in rr))
        Check.result=a

    def test_03_no_cross_selection(self):
        for source,target in (("Q81A","Q18"),("Q18","Q81A")):
            with self.assertRaisesRegex(ValueError,"OtherBoard"):
                inspect_sample(samples[source],target)
        with self.assertRaisesRegex(ValueError,"unknown target"):
            inspect_sample(samples["Q18"],"Q1")

    def test_04_non_target(self):
        matrix=load(MATRIX/"matrix.json")["boards"]
        for name in ("O81A","O80","Q1"):
            data=(MATRIX/"work"/(name+".dtb")).read_bytes()
            self.assertEqual(digest(data),matrix[name]["sha256"])
            for target in BOARDS:
                with self.assertRaisesRegex(ValueError,"OtherBoard"):
                    inspect_sample(data,target)

    def test_05_identity(self):
        for target,data in samples.items():
            for s in BOARDS[target][:2]:
                key=s.encode()+b"\0"
                self.assertEqual(data.count(key),1)
                changed=data.replace(key,key.replace(b"8",b"9"))
                with self.assertRaisesRegex(ValueError,"OtherBoard"):
                    inspect_sample(changed,target)

    def test_06_wrong_source_same_identity(self):
        old=(MATRIX/"work/Q18.dtb").read_bytes()
        self.assertEqual(digest(old),load(FOLD/"comparison.json")["input_sha256"]["proxy"])
        self.assertEqual(describe(decode(old)),inspect_sample(samples["Q18"],"Q18"))
        with self.assertRaisesRegex(ValueError,"unpinned sample"):
            inspect_sample(old,"Q18")

    def test_07_damage(self):
        data=samples["Q81A"]
        for sample,reason in [(b"","size"),(data[:-1],"header"),(bytes(4)+data[4:],"header"),
                              (data[:12]+bytes(4)+data[16:],"layout"),
                              (data[:40]+b"\x01"+data[41:],"unsupported reserve map"),
                              (data[:56]+bytes(4)+data[60:],"invalid FDT"),
                              (data[:31]+b"\x01"+data[32:],"unpinned sample")]:
            with self.assertRaisesRegex(ValueError,reason):
                inspect_sample(sample,"Q81A")

    def test_08_semantic_errors_without_pin(self):
        t=decode(samples["Q18"])
        cpu="/cpus/cpu-map/cluster0/"
        ram=t["/memory@0"]["reg"]
        for path,key,value,reason in [
            (cpu+"core0","cpu",t[cpu+"core1"]["cpu"],"cpu affinity"),
            (cpu+"core1","cpu",t[cpu+"core0"]["cpu"],"cpu-map"),
            ("/psci","method",b"hvc\0","PSCI"),
            ("/timer","interrupts",bytes(48),"timer interrupts"),
            ("/timer","interrupt-parent",bytes(4),"timer parent"),
            (GIC,"reg",bytes(32),"invalid range"),
            (GIC,"redistributor-stride",bytes(8),"GIC regions"),
            ("/memory@0","reg",ram[:-1],"range width"),
            ("/memory@0","reg",ram[:16]+ram[:16]+ram[32:],"bank overlap"),
            (RSV+"/rsv_mem_zero","reg",struct.pack(">QQ",2**64-1,2),"invalid range"),
            (RSV+"/rsv_mem_wifi_tx","size",bytes(8),"dynamic size"),
            (RSV+"/rsv_mem_wifi_tx","alignment",(3).to_bytes(8,"big"),"alignment"),
            (RSV+"/pkvm_guest_firmware","no-map",b"","missing allocation")]:
            with self.subTest(path=path,key=key),self.assertRaisesRegex(ValueError,reason):
                describe({**t,path:{**t[path],key:value}})
        for k in ("/psci",GIC,RSV+"/rsv_mem_zero"):
            with self.assertRaises(ValueError):
                describe({path:v for path,v in t.items() if path!=k})


if __name__=="__main__":
    with (HERE/"tests.txt").open("w",encoding="utf8") as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(Check))
    print((HERE/"tests.txt").read_text(encoding="utf8"))
    if not result.wasSuccessful():
        sys.exit(1)
    report=dict(scope="offline DTB only",hardware_tested=[],boot_tests=[],inputs={
        k:digest(v) for k,v in samples.items()},common=Check.result)
    (HERE/"common.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf8",newline="\n")
