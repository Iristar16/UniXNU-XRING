# 3M · Public header generation and provenance

## Conclusion

The internal Libc wrapper from 3L is not the public header. At a fixed public XNU revision, two absent direct source files are explicitly generated during builds. An isolated POSIX generator experiment passed **33/33** checks; complete target headers and SDK remain unverified.

| Evidence | Pinned source |
|---|---|
| Public cdefs, generation rules and two generators | [XNU ac9718f](https://github.com/apple-oss-distributions/xnu/tree/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/bsd/sys) |
| Pointer-attribute header | [XNU ptrcheck.h](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/EXTERNAL_HEADERS/ptrcheck.h) |
| Availability tool and version definitions | [AvailabilityVersions 149b177](https://github.com/apple-oss-distributions/AvailabilityVersions/tree/149b1777f3e8c2133042d8e188f72e3adf6a7110) |
| Same-name platform header counterexample | [CF dc54c6b](https://github.com/apple-oss-distributions/CF/blob/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3/TargetConditionals.h) |

## Observations

- The XNU public cdefs unconditionally includes two headers listed as generated in its Makefile. The pointer-check header is conditional; its absence when bounds safety is enabled is an error. The pinned public EXTERNAL_HEADERS contains it, but target compiler compatibility is untested.
- The original POSIX generator (APSL 2.0) produced two identical 2905-byte files in isolation. Seven thresholds were exercised below, at threshold, in Darwin mode and when unset: 28 host macro fixtures. Generation, repetition, direct inclusion rejection, missing arguments and the missing alias dependency rejection bring the total to 33.
- The symbol alias generator has a separate real prerequisite. An empty-directory negative case returned nonzero and produced no output. The public AvailabilityVersions CMake configuration identifies a generation and installation rule for the corresponding tool, but installation and version compatibility were not tested.
- The public CF TargetConditionals.h explicitly serves its Linux build only. The name is not evidence of a compatible Darwin header.

[Independent probe](probe.py) · [Machine-readable checks](checks.json). All nine input Git blob SHA-1 values matched; two result records were byte-identical. Host GCC fixtures only, without SDK assembly, installation of generated headers, target execution or system build artifacts. Complete compatible target headers, real system libraries, hardware and boot capability remain unverified. Upstream source and generated files are not redistributed.
