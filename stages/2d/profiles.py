"""Explicit offline sample selection. No dispatch to EFI or peripheral code."""
from hashlib import sha256
from o3 import decode, describe, require

# Pins are the merged DTBs from the two separate OTAs, not the shared base.
BOARDS = {
    "Q81A": ("XiaoMi Xring_o3 Q81A PAD", "XiaoMi,Xring_o3-q81a-pad",
             "f5894fa7ebdbe5e6974165e42caa1ebfa0460e43ce169094a1fa0fb0fbe6f562"),
    "Q18": ("XiaoMi Xring_o3 Q18 PHONE", "XiaoMi,Xring_o3-q18-phone",
            "6ed5808b5daca4ab98b01260f70f3778e0852ac5fcf9b98e66972425f8b284a0"),
}


def inspect_sample(blob, expected):
    require(expected in BOARDS, "unknown target")
    model, compatible, pin = BOARDS[expected]
    nodes = decode(blob)
    root = nodes.get("/", {})
    require(root.get("model") == model.encode()+b"\0" and
            root.get("compatible") == compatible.encode()+b"\0", "OtherBoard")
    require(sha256(blob).hexdigest() == pin, "unpinned sample")
    return describe(nodes)
