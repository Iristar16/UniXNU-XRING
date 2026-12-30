"""Only the pinned snapshot and synthetic values. No guest, network or device."""
from contract import *
import copy, unittest

MOCK=dict(source="synthetic",tree_kind="mock-apple-tree",unit="bytes",Revision=2,Version=2,
          physBase=0x2000,virtBase=0x90000,memSize=0x8000,memSizeActual=0x10000,
          topOfKernelData=0x6000,deviceTreeP=0x97000,deviceTreeLength=0x1000)
ROW=(0,7,0x1000,0,1,8)

class Tests(unittest.TestCase):
    def bad(self,reason,fn,*args):
        with self.assertRaisesRegex(ValueError,reason):
            fn(*args)

    def test_observed_order_and_partition(self):
        m=report()["2F_capture"]
        self.assertEqual(m["physical_order"],[61,62]+list(range(61)))
        self.assertEqual((m["size"],m["stride"],m["conventional_bytes"]),(3024,48,494407680))
        self.assertEqual([r[0] for r in m["rows"]],list(range(63)))

    def test_stride_and_length(self):
        self.assertEqual(map_check([ROW],48,48,1),[(4096,8192,0)])
        for size,stride,version,error in [(40,48,1,"size"),(32,32,1,"descriptor"),(48,48,2,"descriptor"),(41,41,1,"descriptor")]:
            self.bad(error,map_check,[ROW],size,stride,version)

    def test_sort_touch_overlap_and_ordinal(self):
        second=(1,7,0,0,1,8)
        self.assertEqual(map_check([ROW,second],96,48,1),[(0,4096,1),(4096,8192,0)])
        self.bad("ordinal",map_check,[ROW,ROW],96,48,1)
        self.bad("overlap",map_check,[ROW,(1,11,0,0,2,0)],96,48,1)

    def test_page_limits(self):
        self.assertEqual(span(END-PAGE,1,"efi-pages"),(END-PAGE,END))
        for a,n,why in [(1,1,"alignment"),(0,0,"zero"),(END-PAGE,2,"overflow"),(0,END//PAGE+1,"overflow"),
                        (-1,1,"uint"),(0,True,"uint"),(END,1,"uint")]:
            self.bad(why,span,a,n,"efi-pages")
        self.bad("unit",span,0,1,"XNU-pages")
        self.bad("overflow",map_check,[(0,7,0,END-PAGE,2,0)],48,48,1)

    def test_candidate_never_mmio_or_boot_services(self):
        m=capture()
        candidate(m,0x40000000,PAGE)
        for a,n in [(0x4000000,PAGE),(0x44000000,PAGE),(0x43fff000,2*PAGE)]:
            self.bad("not conventional",candidate,m,a,n)
        self.bad("page alignment",candidate,m,0x40000000,1)
        self.bad("origin",candidate,{"source":"static-ota"},0,PAGE)
        m["rows"][0]=(0,7,0x40000000,0,16384,0)
        self.bad("capture mismatch",candidate,m,0x40000000,PAGE)

    def test_source_gate(self):
        for name,other in [("Q81A","Q18"),("Q18","Q81A")]:
            self.bad("board/source",sample,name,BOARDS[other],"static-ota")
            self.bad("origin",sample,name,BOARDS[name],"QEMU-2F-before-console")
        self.bad("board/source",sample,"Q18",PROXY,"static-ota")
        self.bad("origin",sample,"O80",BOARDS["Q18"],"static-ota")
        self.bad("digest",pinned,records.DATA/"common.json","0"*64)

    def test_static_separation(self):
        for name,blob in BOARDS.items():
            d=static_layout(sample(name,blob,"static-ota"))
            self.assertEqual((len(d["banks"]),len(d["fixed"]),len(d["disabled"])),(3,30,6))
            self.assertEqual(d["unknown"],["pkvm_guest_firmware"])
            self.assertEqual(len(check_mock_placements(d,{})),7)
            self.assertEqual(sum(v[0] for v in d["requests"].values()),412745728)
            self.bad("not active",check_mock_placements,d,{d["disabled"][0]:0})
            self.bad("collision",check_mock_placements,d,{"rsv_mem_wifi_tx":0})

    def test_static_damage(self):
        base=sample("Q18",BOARDS["Q18"],"static-ota")
        for value,why in [("0x100000","overlap"),("0xb0000000","outside bank")]:
            c=copy.deepcopy(base)
            c["reserved"]["rsv_mem_zero"]["regions"][0]["start"]=value
            self.bad(why,static_layout,c)
        for key,value,why in [("alignment","0x3","alignment"),("size","0x100000001","request size")]:
            c=copy.deepcopy(base)
            c["reserved"]["rsv_mem_wifi_tx"][key]=value
            self.bad(why,static_layout,c)

    def test_mock_dynamic_constraints(self):
        x=(4096,4096,[(4096,20480)])
        d=dict(banks=[(0,32768)],fixed=[(8192,12288,"fixed")],requests={"a":x,"b":x})
        self.assertEqual(check_mock_placements(d,{"a":4096}),["b"])
        self.assertEqual(check_mock_placements(d,{"a":4096,"b":12288}),[])
        for a,why in [(1,"alignment"),(0,"window"),(8192,"collision"),(20480,"window"),(32768,"outside bank")]:
            self.bad(why,check_mock_placements,d,{"a":a})
        self.bad("collision",check_mock_placements,d,{"a":4096,"b":4096})

    def test_mock_interface_widths(self):
        self.assertFalse(mock_args(MOCK)["bootable"])
        for key,value,why in [("unit","efi-pages","unit"),("source","Q18","mock only"),
            ("tree_kind","android-fdt","mock only"),("Revision",65536,"uint"),("Version",1,"mock version"),
            ("deviceTreeLength",1<<32,"uint"),("deviceTreeLength",0,"zero"),("deviceTreeP",0x97001,"tree bounds"),
            ("topOfKernelData",0xa000,"kernel data"),("memSizeActual",0x1000,"actual"),
            ("virtBase",END-1,"overflow"),("physBase",END-1,"overflow")]:
            self.bad(why,mock_args,{**MOCK,key:value})

if __name__=="__main__":
    unittest.main(verbosity=2)
