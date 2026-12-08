# Scientific contract, proof sketches, falsifiers, and algorithm bridge

## Locked central research question

Quantum-native online paging manages admission, placement, eviction, release, migration and coherent access for unknown logical pages across heterogeneous physical tiers, preserving quantum information and respecting decoder capacity, deadlines, physical noise and QEC. The coherence/code-switch tests are ONE SUBCOMPONENT of that central controller.

## Physical code-space model

V_B: |0> -> |000>, |1> -> |111>; stabilizers Z1Z2 and Z2Z3. Valid only for correcting a *single X* error, not arbitrary Pauli errors; total code distance is 1. V_P=H^{tensor3} V_B; stabilizers X1X2, X2X3, for single Z error.

Let U=H^{tensor3}. Then U V_B=V_P and U^dag V_P=V_B. If the address A controls the known gates of U, C=|0><0|_A tensor I_D+|1><1|_A tensor U_D is unitary. Therefore C^dag C=I on A tensor D and for every external reference R, (C^dag C tensor I_R) leaves joint states unchanged. This is a standard exact construction, not a novelty theorem. The actual pulse decomposition of CH is a native compiler problem; source QASM uses CZ, Ry and CX only for CH, with CCX still in recovery.

## Syndrome-recovery lemma (restricted noise)

For the code B under exactly one X_j and perfect noiseless parity extraction, syndrome 10/11/01 for q1/q2/q3 is orthogonal and independent of the logical amplitudes (alpha,beta), so a coherent syndrome-controlled X_j corrects the DATA logical state for arbitrary reference R. A syndrome record is left in ancillas: in general one may NOT uncompute it after recovery without preserving error information. For independent Bernoulli X flips of probability p per physical data qubit, exactly 2 or 3 flips lead to logical X after minimum-weight recovery. Thus p_L=3p^2(1-p)+p^3=3p^2-2p^3. Not valid for Z noise, faulty syndrome gates, temporally correlated noise, or FTQC.

## Which-path counterexample

Controlled conversion C followed by a perfect inverse recovers the input. If a coherent which-path marker receives CNOT(A->env), the reduced address X expectation becomes 0 despite each classical branch having ideal fidelity; uncomputing the marker before discarding its environment restores X=+1. This behavior is understood from coherent-channel-control/Stinespring and is NOT a new phenomenon. The QPU experiment tests only one witness; no finite number of such witnesses proves a general diamond error bound without further assumptions/tomography.

## The QPAGE-H1 model integration

The previous 73-state controller has `SWAP_FP` representing move between FAST and PROTECTED *physical tiers*. A B<->P code conversion on the SAME q1-q3 wires does **not** implement a physical tier movement or two-page coherent load. Consequently all SWAP actions remain `NOT_TESTED` or `PARTIAL_ONLY` in `src/action_bridge.py`; no hardware action has been certified. The unified robust DP values and 781 historical traces are not rerun here. Their exact-DP/shield parity remains a valid negative result.

## Blocking gaps before a publishable hardware result

- Actual inter-tier logical-state migration primitive: transfer/teleportation or lattice-surgery code switch with real ancilla and destination, plus resource counts and phase/coherence bounds.
- Native mapping and calibration data; the previous V6 cross-context address-X inconsistency must be understood, not silently replaced by a better result.
- Valid algorithmic benefit vs strongest exact robust DP or closely related systems prior art under matched information. A smaller estimated abstract gate count is not hardware performance evidence.
- A certificate with sound whole-channel error bound incorporating branch coherence, syndrome handling, correlated noise memory or a carefully restricted setting, plus an algorithm consequence beyond inherited channel-distance inequalities and DP.

## Review gate

The QPU diagnostic may be technically useful on six qubits but is NOT evidence of a full heterogeneous paging algorithm or top-journal novelty. Hardware GO for the 15 diagnostic microcircuits needs provider quote and native acceptance. Hardware GO for the main journal claim remains NO-GO until gaps close. Historical negative results cannot be overwritten.

## Optional seven-qubit explicit register move (added before hardware observation)

Address q0, physical *source* repetition block q1–q3, initially zero *destination* block q4–q6, optional reference q7 for CPU-only proof. Under address 1, a three-Fredkin controlled register swap moves the unknown encoded quantum state into the destination physical qubits, leaving the source in |000>; controlled H on q4–q6 converts to the P-code space. Under address 0, source stays in place. Reverse controlled H and Fredkins restore the coherent superposition for all logical states and external reference R. A separate numerical Bell-reference check (8 qubits total) confirms exact reversal and fixed-branch destination fidelity.

This is an explicit **intra-device register-to-register state transfer** rather than merely toggling a code on the same wires. However, source and destination are currently simulated as identical local hardware blocks, not measured heterogeneous quantum memory tiers with distinct physical error/lifetime/decoder resources. Gate Fredkin/Toffoli synthesis and physical routing could be costly. Two optional 7q QASM2 circuits (`R7_MOVE_ECHO`, `R7_DEST_PHASE_STABILIZER`) are marked **quote-only/not authorized** until a native transpilation check after the 6q diagnostic, never submitted automatically. Their results do not establish the online paging algorithm's novelty or performance advantage.
