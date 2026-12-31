# 2S · LLVM archive line endings and Git tree identity

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

[2R](../2r/README.en.md) failed the root tree check for the [pinned LLVM commit](https://github.com/llvm/llvm-project/commit/58c46bae21181fb4240cf964461bea738d96d50e) even after restoring archive metadata. We kept the [2Q verifier](../2q/tree_check.py) and used `/potato-no-patch` and `systematic-debugging` to trace the first differing bytes.

- All 4 [fixture](fixture.py) states agreed with Git 2.43.0 via `git write-tree`, covering prefix ordering, the executable bit, symlink targets and file contents.
- [One traversal](trace_tree.py) recorded 16836 directories. The root was `3d4d4c2`. Only `lld` and `llvm` differed among 41 entries in the [official root listing](https://api.github.com/repos/llvm/llvm-project/git/trees/90f22889f593fcc84ad57017d2bd2ea80b64441b). Following the differences through 13 subtree listings identified [6 files](blobs.json) with matching mode `100644` and different blob IDs. Each pair lists archive then Git. An auxiliary `git hash-object` call received `SIGSEGV` for an unknown reason. We then serialized tree objects directly from the listings and verified each against its parent without traversing local sources again.
- With temporary Git metadata and the extracted directory as work tree, `git check-attr` reported `eol=crlf` for all 6 paths. Changing only 39 CRLF sequences to LF reproduced all expected IDs. Work tree line endings can differ from repository bytes. This conclusion covers the pinned sample only.

## Offline replay

Use Python 3.12, Git and GNU tar in an isolated unprivileged Linux directory. Set `S` to this stage's script directory. Supply the retained [2R input](../2r/probe.json), [2Q metadata original](../2q/README.en.md), failing directory `source` with metadata restored and the official nonrecursive root listing `root.json`. Use fresh output paths. Run separately. The third command should exit 1.

```sh
python3 -B "$S/fixture.py"
python3 -B "$S/test_restore.py" -v
python3 -B "$S/trace_tree.py" source root.json dirs.json
python3 -B "$S/restore.py" llvm.tar.gz archival.source canonical
```

[Restoration](restore.py) extracts the exact archive by digest into a new directory and repeats the original metadata restoration step. It checks all 6 input and output pairs before writing line endings, then verifies the entire root with the original check. All [4 tests](test_restore.py) failed against an empty implementation and passed after correction. They cover unlisted files, modified inputs, incorrect targets and links. Discard the new directory to roll back. Originals remain intact.

**Verified**　The [results](checks.json) record root `90f2288`, matching the pinned commit exactly. This establishes source identity only. Next, check patch applicability on a separate copy and prepare CMake configuration. The existing `prepare.py` entry point would extract the archive again. No patch, configuration, compilation or device operation ran. Original work retains the [project license](../../LICENSE). Upstream licenses are unchanged.
