# 3Q · Generic bounded event queue and service fairness

**255,212 independent synthetic operations, zero mismatches.** This stage abstracts scheduling fairness related to earlier public timer/event dependencies into a bounded queue of two classes of ordinary records. No device, OS service or real interrupt is accessed; this is not driver or kernel code.

- All 100,262 accepted unique records were delivered, with no losses or duplicate deliveries. 33,633 full-capacity operations were rejected; 14,485 empty requests and four invalid operations were handled.
- An independent Python list oracle matches the C11 dual-ring structure operation by operation. All length-6 operation sequences were enumerated for capacities 1, 2 and 3 and burst limits 1, 2 and 3. Larger capacities additionally received 200,000 seeded random operations, drains and counterexamples.
- In an independent strict-priority counterexample, a low-priority record remains unserved after 100 competing services. With a high-priority burst cap of three, the low-priority head is served at the fourth service. This assumes that the low-priority record has been accepted and services continue; it does not guarantee wall-clock latency or admission of arbitrary traffic.
- Optimized and undefined-behavior-sanitized host builds produced identical results. This model verifies agreement on finite sequential inputs, not concurrent execution, real interrupts, latency or hardware synchronization.

[Original C11 queue](event_queue.c) · [Independent oracle and experiment](probe.py) · [Checks](checks.json). This is generic mathematics and software experimentation, not evidence of XRING execution, OS compatibility or physical boot.
