# 3V · Actual concurrent user-space queue experiment

**90 threaded scenarios, 2,052,000 synthetic events, zero mismatches.** 3Q validated sequential operations only. This stage creates an independent C11/pthreads bounded single-producer/single-consumer queue and actually executes it concurrently. Ordinary message data has no device, driver or system-kernel dependency.

- Five capacities (1, 2, 16, 256, 1024), three scheduling perturbations (default, producer yielding, consumer yielding), and two index initializations (zero and near the unsigned 64-bit maximum with actual wraparound). Each build executes 30 scenarios and 684,000 events.
- Each scenario confirms an empty rejection and a full-capacity rejection, then verifies unique consecutive IDs, payload values, modulo-2⁶⁴ sum/XOR and final indices across two threads against an independent Python integer oracle. Six invalid argument controls per build are all rejected.
- Three actual ordinary user-space builds were executed: native x86_64 (ELF machine 62), static and dynamic AArch64 (183, QEMU user 10.0.13). Each reports lock-free 64-bit index atomics; all scenario results match across configurations. Two complete run records were byte-identical.
- The cloud workspace was missing after reconnection. The isolated private toolchain was restored from the exact authenticated 3T index and package manifest (21 packages); the basic arithmetic result is byte-identical to the published 3T record. No global installation or settings changes occurred.

This tests only the C11 SPSC implementation and its acquire/release assumptions. Finite threaded runs and user-mode emulation cannot prove every physical ARM memory-ordering behavior, arbitrary scheduling or multiple-producer safety, actual hardware timing or target-OS compatibility.

[Original concurrent experiment](spsc.c) · [Independent verifier](probe.py) · [90 scenario results](checks.json). No third-party toolchain or executable redistribution.
