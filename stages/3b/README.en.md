# 3B · Why IIG omitted Sum

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

The ordinary virtual declaration in [3A](../3a/README.en.md) parsed successfully but did not trigger RPC generation. The pinned public port uses [class metadata](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/iig.cpp#L1506-L1540) to select [classes for generation](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/iig.cpp#L2420-L2431), then applies [method criteria](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/iig.cpp#L447-L460) to select [RPC methods](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/iig.cpp#L1811-L1822) and [emit wrappers](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/iig.cpp#L4355-L4410). Changing only the method annotation separates these two conditions here.

From this directory run the [probe](probe.py) with the original generator via `python3 -B probe.py "$IIG"`. When comparing [results](checks.json), confirm `same_binary True`. The script only reports hash equality. All valid cases parsed the return type and both integer parameters and retained the declaration in the header.

- Unannotated, exit 0. The implementation lacks `Sum`, reproducing the original observation.

- `localonly`, exit 0. The header contains `Sum_Call`, while the implementation still lacks `Sum`.

- `remote`, exit 0. The header contains `Math_Sum_ID`. The implementation contains `Math_Sum_Msg`, `Math_Sum_Rpl` and `Sum_Invoke`.

- Unannotated with right parameter changed to `AbsentType`, exit 1 with an unknown type diagnostic.

Only textual markers of interface wrappers were verified. There is no evidence of generated addition logic. Output stayed temporary. No generated code was compiled or executed, no services were called and parity with Apple tools was not tested.
