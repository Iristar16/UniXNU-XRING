"""CPU-only validation. A second, deliberately simple oracle uses the original 4K records."""
import copy, unittest
from granules import (Part, SIZES, END, analyze, board_check, inputs, qemu_parts, run,
                      span, static_parts, translation_shape, vm_group, FILES, PROXY)
from collections import Counter

def oracle(rows,g):
    # Independent exhaustive bucketing of the 147457 observed 4 KiB units.
    # Retain counts and evidence labels, never synthesize VAs, PTEs or mappings.
    n=g//4096
    buckets={}
    for _,kind,base,_,count,flags in rows:
        for index in range(base//4096,base//4096+count):
            k=index//n
            if k not in buckets:
                buckets[k]=[0,set()]
            buckets[k][0]+=1
            buckets[k][1].add((kind,flags))
    classes=Counter()
    uniform=0
    for count,labels in buckets.values():
        if count!=n or len(labels)!=1:
            classes["mixed_or_partial"]+=1
            continue
        (kind,flags),=labels
        classes["mmio" if kind in (11,12) else "efi"+str(kind)]+=1
        if (kind,flags)==(7,8):
            uniform+=g
    return dict(classes),uniform

class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d,cls.e,cls.f,cls.serial=inputs()
        cls.m=cls.f["2F_capture"]
        cls.s=cls.f["static_ota"]
        cls.result=run()

    def bad(self,why,fn,*args):
        with self.assertRaisesRegex(ValueError,why):
            fn(*args)

    def test_01_efi_unit_independent(self):
        self.assertEqual(span(0,4,"efi-pages"),(0,16384))
        self.bad("unit",span,0,4,"kernel-pages")
        self.bad("alignment",span,1,4,"efi-pages")
        self.bad("granule",analyze,[],8192)
        self.bad("uint64",span,True,1)

    def test_02_vm_vs_hw(self):
        self.assertEqual(vm_group(16384,4096),4)
        self.assertEqual(vm_group(16384,16384),1)
        self.assertEqual(vm_group(4096,4096),1)
        for g in (16384,65536):
            self.bad("cannot isolate",vm_group,4096,g)
        self.bad("cannot isolate",vm_group,16384,65536)
        self.bad("VM assumption",vm_group,65536,65536)

    def test_03_qemu_independent_exhaustive(self):
        for g,excluded in zip(SIZES,(0,53248,200704)):
            a=self.result["virt"][g]
            classes,uniform=oracle(self.m["rows"],g)
            self.assertEqual((a["counts"],a["whole_uniform_bytes"]),(classes,uniform))
            self.assertEqual(a["excluded_edge_bytes"],excluded)
            self.assertEqual(uniform+excluded,494407680)
            self.assertEqual(a["reasons_nonexclusive"].get("mmio_edge",0),int(g!=4096))

    def test_04_granule_crossing_and_gap(self):
        r=analyze([Part(4096,20480,"efi7",8)],16384)
        self.assertEqual(r["counts"],{"mixed_or_partial":2})
        self.assertEqual(r["whole_uniform_bytes"],0)
        r=analyze([Part(0,4096,"efi7",8),Part(8192,16384,"efi7",8)],16384)
        self.assertEqual(r["reasons_nonexclusive"]["gap"],1)

    def test_05_equal_labels_merge_different_attributes_excluded(self):
        a=Part(0,4096,"efi7",8)
        b=Part(4096,16384,"efi7",8)
        self.assertEqual(analyze([b,a],16384)["whole_uniform_bytes"],16384)
        for mask in (1,8|(1<<63)):
            v=analyze([a,b._replace(attr=mask)],16384)
            self.assertEqual(v["whole_uniform_bytes"],0)
            self.assertEqual(v["reasons_nonexclusive"]["attr"],1)
        self.bad("overlap",analyze,[a,b._replace(lo=4095)],16384)

    def test_06_mmio_and_reserved_never_fill_ram(self):
        for kind in ("fixed","mmio","efi4","unresolved_ram"):
            v=analyze([Part(0,12288,"efi7",8),Part(12288,16384,kind,8)],16384)
            self.assertEqual(v["reasons_nonexclusive"]["kind"],1)
            self.assertEqual(v["excluded_edge_bytes"],12288)
        self.assertNotIn("whole_uniform_bytes",analyze([Part(0,16384,"mmio",8)],16384))

    def test_07_address_windows(self):
        for g in SIZES:
            self.assertEqual(translation_shape(END-g,0,g,g,48,40),1)
            self.assertEqual(translation_shape((1<<48)-g,0,g,g,48,40),1)
            self.bad("VA range",translation_shape,(1<<48)-g,0,2*g,g,48,40)
            self.bad("VA range",translation_shape,1<<48,0,g,g,48,40)
            self.bad("offset",translation_shape,0,1,g,g,48,40)
            self.bad("rounding",translation_shape,1,1,g,g,48,40)
            self.bad("rounding",translation_shape,0,0,g-1,g,48,40)

    def test_08_overflow(self):
        self.assertEqual(span(END-4096,1,"efi-pages")[1],END)
        self.bad("overflow",span,END-4096,2,"efi-pages")
        self.bad("overflow",span,0,END//4096+1,"efi-pages")
        self.bad("overflow",translation_shape,END-4096,0,8192,4096,48,40)
        self.bad("uint64",span,-1,4096)

    def test_09_two_ota_samples(self):
        a,b=self.result["static"].values()
        self.assertNotEqual(a["sha256"],b["sha256"])
        self.assertEqual(a["per_granule"],b["per_granule"])
        for row in (a,b):
            for g in SIZES:
                m=row["per_granule"][g]
                self.assertNotIn("whole_uniform_bytes",m)
                self.assertEqual(m["misaligned_fixed"],[] if g<65536 else ["rsv_mem_bl31","rsv_mem_bl31_nosec"])
                self.assertEqual(m["reasons_nonexclusive"].get("reserved_only",0),int(g==65536))
                self.assertEqual(m["counts"]["mmio"]*g,0x290000)

    def test_10_high_bank_and_holes(self):
        banks=self.s["Q81A"]["layout"]["banks"]
        self.assertEqual(len(banks),3)
        for a,b in zip(banks,banks[1:]):
            self.assertLess(a[1],b[0])
        for row in self.result["static"].values():
            self.assertEqual(row["pa_min_bits"],37)
        start,end=banks[-1]
        self.bad("PA range",translation_shape,0,start,end-start,16384,48,36)
        self.assertEqual(translation_shape(0,start,end-start,16384,48,40),(end-start)//16384)

    def test_11_unknown_dynamic_blocks_all(self):
        self.assertFalse(self.result["handoff_allowed"])
        for row in self.result["static"].values():
            self.assertIsNone(row["runtime_map"])
            self.assertEqual(len(row["pending"]),7)
            self.assertIn("unplaced_dynamic",row["blockers"])
            self.assertIn("placeholder",row["blockers"])
            self.assertIn("runtime_ownership_unknown",row["blockers"])
            for g in SIZES:
                m=row["per_granule"][g]
                self.assertEqual(m["pending_nonmultiple_size"],[])
                self.assertEqual(len(m["pending_without_granule_alignment"]),3)

    def test_12_source_mismatch(self):
        for name,other in [("Q81A","Q18"),("Q18","Q81A")]:
            self.bad("wrong digest",board_check,name,FILES[other],self.s[name],self.d,self.e)
            self.bad("board digest",board_check,name,FILES[name],self.s[other],self.d,self.e)
        self.bad("origin",board_check,"O80",FILES["Q18"],self.s["Q18"],self.d,self.e)
        self.bad("wrong digest",board_check,"Q18",PROXY,self.s["Q18"],self.d,self.e)
        corrupt=dict(self.s["Q18"],runtime_map=self.m)
        self.bad("origin",board_check,"Q18",FILES["Q18"],corrupt,self.d,self.e)
        self.bad("source",qemu_parts,dict(self.m,source="static-ota"),self.serial)
        self.bad("serial",qemu_parts,self.m,self.serial.replace(b" 16384 8",b" 16385 8",1))

    def test_13_static_overlap_rejected(self):
        c=copy.deepcopy(self.d["common"])
        c["gic"][0]["start"]="0x2000"
        self.bad("overlap",static_parts,c)

if __name__=="__main__":
    unittest.main(verbosity=2)
