# QPAGE-H1 — QPU readiness decision (20 October 2026)

## Result of completed work

Scientific scope remains fixed: online quantum-native paging of logical pages across heterogeneous tiers. CCLM/channel certification and Pauli-frame metadata remain **subcomponents**. Historical unified 73-state controller, 781 lifecycle event traces, exact robust DP and viability shield parity are not rerun here or represented as new results.

**Completed:** explicit restricted QEC encoder/converter, 6-qubit coherent address/code-space microcircuits, actual register-to-register coherent state move on 7 qubits, reversible physical-gate circuits, syndrome correction proof under at-most-one-X noise, 8-qubit reference entanglement tests, analytic X-noise channel verification, source/hash-locked QASM, automatic offline run/resume, posterior readout validation code and tests.

**Scope of physical subprimitive:** same physical device and gate model, two *abstract* source/destination blocks on distinct wires for 7q test, source bit repetition to target phase repetition. Not a heterogeneous memory hierarchy with calibrated different lifetime/QEC code distances or physical routing between devices. The bit repetition code is not fault-tolerant against general noise.

## Gate states

| Gate | Outcome | Meaning |
|---|---|---|
| ENGINE / model | PASS | Unified paging model was separately audited earlier; no new speedup or novelty |
| 6q physical source circuits | PASS IDEAL ONLY | 15 QASM2 circuits, exact 6q statevector |
| 7q intra-device register move | PASS IDEAL ONLY | 2 optional QASM2 circuits + Bell reference identity proof |
| Independent X-noise Bell-Choi check | PASS MODEL | 11 p values, follows known repetition-code formula |
| Raw SDK/backend quote | NOT TESTED | No authenticated Open Quantum SDK in this execution |
| Native transpilation/topology | NOT TESTED | CCX/Fredkin decomposition and routing overhead unknown |
| Calibration/provenance consistency | UNRESOLVED | V6 cross-context X spread 0.87109375 > 0.15; no native per-job provenance |
| Physical heterogeneous paging | NOT TESTED | No QEC decoder hardware and distinct physical memory tiers |
| Algorithm novelty vs optimal DP | UNRESOLVED | DP/shield parity persists; never beat same-info optimal VALUE |
| Publishable top-journal QPU claim | NO-GO | Strong algorithm plus physical evidence still incomplete |
| Limited QPU diagnostic readiness | CONDITIONAL | Quote+backend preflight; user/operator approval; no implicit submit |

## Frozen prospective QPU protocol

- All jobs are designed with one `qreg`, no mid-circuit measurement, QASM2 gate set H/X/CX/CZ/RY/CCX/SDG. Support for a concrete provider is **unverified**. Do not confuse source level with native layout.
- 15 six-qubit jobs: three mapping at 128 shots and twelve diagnostics at 256 shots, total **3456 planned shots** across stages 0–4.
- Two seven-qubit optional jobs: 256 shots each, stage 5 (**512 additional planned shots**); only attempt if source-native compatibility and cost acceptable. Full potential total 3968 shots, *not submitted*.
- Extracted gate-level CZ count before device routing for optional 7q `R7_MOVE_ECHO` is 70 and `R7_DEST_PHASE_STABILIZER` 35, assuming CCX=6 CX, CX=1 CZ+single-qubit gates. This is not actual transpiled native resource count, not hardware latency or an upper bound after routing.
- Stage gates and immutable thresholds in `hardware_frozen_protocol.json`; any failed stage stops next paid submissions. No reversal of bit-order or post-hoc shot increases.
- Prevent duplicate charged requests after ambiguous submit: reconcile provider job ID/name and Drive checkpoint before any retry; do not run concurrent operator instances.

## Before entering user-provided SDK secrets

1. Confirm a safe execution venue with actual network/SDK access; this chat kernel cannot submit QPU.
2. Create fresh access credentials in a dedicated secrets manager, **never paste into chat, notebook source, logs or ZIP**. If an authorized operator exists, inject securely; revoke when finished.
3. Verify exact provider, account/organization, backend, supported gate set, topology, maximum shots, native transpiler, historical mapping issue, execution/calibration timestamp fields and actual credit balance.
4. Retrieve *all quotes* under explicit Public/Standard, respect the user's cost cap, stage sequentially, require explicit submit authorization.
5. Get raw immutable JSON and native circuit provenance; run `qpu_gate.analyze` under the frozen controls.

## Publication gate

A QPU *diagnostic* success is neither a whole-channel diamond-norm certificate nor a physical multilevel paging test. The principal top-journal contribution still needs a distinguishable online paging mechanism with a nontrivial guarantee/resource scaling, compared to exact robust DP under matched access. To use hardware as main evidence, implement true physical inter-tier QEC protected paging with logical lifetime/noise/decoder overhead and independent cross-context controls. Keep historical V6 negative result visible.
