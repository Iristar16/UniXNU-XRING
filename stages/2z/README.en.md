# 2Z · MIG interface generation

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

Following the [UniXNU recipe](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L283-L306), we used [Apple's public sources](https://github.com/apple-oss-distributions/bootstrap_cmds/tree/c71d2d72f48995baaea76148f61002e5299841de). After a TLS handshake failure during Git tag lookup, the official GitHub API resolved `bootstrap_cmds-138`. The complete tree matched the [pinned record](checks.json). The host generator reported the same version tag.

In an isolated Ubuntu 24.04 x86-64 user directory extract the pinned commit into `apple` and provide the original [2W](../2w/README.en.md) cctools source directory as `tools`. Use Clang 18.1.3, flex 2.6.4, Bison 3.8.2 and Python 3.12. Set the variable to this stage directory. Run the [build](build.sh) then the [synthetic checks](probe.py).

```sh
nice -n 15 ionice -c3 bash "$S/build.sh"
python3 -B "$S/probe.py" host
```

Using `/potato-verify`, we checked exits and text. The default Linux Clang target rejected `-arch` and the driver exited 1. Passing `-target arm64-apple-macos13.0` explicitly to the original driver gave exit 0 for a synthetic sum interface. We checked names and arguments in the header and the function name and message number 81000 in both client and server text. Changing one input type to `missing_t` gave exit 1 with that name in the diagnostic.

Text generation only. No generated code was compiled or executed, no system service accessed and no runtime communication tested. No global installation. Upstream retains [APSL 2.0](https://github.com/apple-oss-distributions/bootstrap_cmds/blob/c71d2d72f48995baaea76148f61002e5299841de/APPLE_LICENSE) and individual notices including CMU. Only original scripts and summaries are published under the [project license](../../LICENSE).
