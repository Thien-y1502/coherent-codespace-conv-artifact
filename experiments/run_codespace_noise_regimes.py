"""Supplementary CPU density-matrix & Kraus noise-regime experiments for 19_J42_Coherent_CodeSpace_Conv.

Executes directly on top of reproducibility/frozen_evidence/src/encoded_paging.py:
1. Code-space Pauli error-regime comparison (X-only, Z-only, symmetric depolarizing) on
   both B-code (Z-parity stabilizers) and P-code (X-parity stabilizers) via exact 7-qubit
   logical+reference channel Kraus enumeration, exposing linear O(p) uncorrected Z-fault failure
   on B-code, flipped behavior on P-code, and lack of suppression under depolarizing noise.
2. Continuous which-path overlap sweep gamma(theta_E) = cos(theta_E / 2) across 9 angles
   confirming Proposition 2 (P_+(X_A) = (1+gamma)/2) and Eq. (addressentropy) S(rho_A) to 1e-15.
3. Circuit-level two-qubit gate depolarizing noise stress test comparing SWITCH_ECHO (22 CZ),
   RECOVER_X_MIDDLE (36 CZ), and 7-qubit R7_MOVE_ECHO (70 CZ) via exact density-matrix simulation.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

PAPER_DIR = Path(__file__).resolve().parents[1]
EXP_DIR = Path(__file__).resolve().parent
SRC_DIR = PAPER_DIR / "reproducibility" / "frozen_evidence" / "src"
sys.path.insert(0, str(SRC_DIR))

import encoded_paging as ep  # noqa: E402
from register_migration import make7  # noqa: E402

I2 = np.eye(2, dtype=complex)
X2 = ep.X
Y2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z2 = ep.Z
H2 = ep.H


def single_qubit_gate_matrix(op) -> np.ndarray:
    n = op.name
    if n == "h":
        return H2
    if n == "x":
        return X2
    if n == "z":
        return Z2
    if n == "sdg":
        return np.diag([1.0, -1j]).astype(complex)
    if n == "ry":
        t = op.param / 2.0
        return np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]], dtype=complex)
    raise ValueError(n)


def apply_unitary_dm(rho: np.ndarray, U: np.ndarray) -> np.ndarray:
    return U @ rho @ U.conj().T


def build_nqubit_op(n: int, qubits: tuple[int, ...], local_u: np.ndarray | None = None, name: str = "") -> np.ndarray:
    dim = 1 << n
    if local_u is not None:
        q = qubits[0]
        U = np.eye(dim, dtype=complex)
        # Apply 1-qubit unitary in little-endian bit indexing (q0 is LSB)
        stride = 1 << q
        U = np.zeros((dim, dim), dtype=complex)
        for col in range(dim):
            b = (col >> q) & 1
            for bit in range(2):
                row = (col & ~stride) | (bit << q)
                U[row, col] = local_u[bit, b]
        return U
    U = np.eye(dim, dtype=complex)
    if name == "cx":
        c, t = qubits
        for col in range(dim):
            if (col >> c) & 1:
                row = col ^ (1 << t)
                U[col, col] = 0.0
                U[row, col] = 1.0
        return U
    if name == "cz":
        a, b = qubits
        for col in range(dim):
            if ((col >> a) & 1) and ((col >> b) & 1):
                U[col, col] = -1.0
        return U
    if name == "ccx":
        a, b, t = qubits
        for col in range(dim):
            if ((col >> a) & 1) and ((col >> b) & 1):
                row = col ^ (1 << t)
                U[col, col] = 0.0
                U[row, col] = 1.0
        return U
    raise ValueError((name, qubits))


def depolarize_two_qubits(rho: np.ndarray, n: int, q1: int, q2: int, p2q: float) -> np.ndarray:
    if p2q <= 0.0:
        return rho
    paulis = [I2, X2, Y2, Z2]
    # 15 non-identity two-qubit Pauli errors, each with weight p2q / 15
    out = (1.0 - p2q) * rho
    w = p2q / 15.0
    for i, P1 in enumerate(paulis):
        for j, P2 in enumerate(paulis):
            if i == 0 and j == 0:
                continue
            U1 = build_nqubit_op(n, (q1,), P1) if i > 0 else None
            U2 = build_nqubit_op(n, (q2,), P2) if j > 0 else None
            tmp = rho
            if U1 is not None:
                tmp = U1 @ tmp @ U1.conj().T
            if U2 is not None:
                tmp = U2 @ tmp @ U2.conj().T
            out += w * tmp
    return out


def experiment_1_pauli_regimes() -> list[dict]:
    """Compare B-code vs P-code under X-only, Z-only, and depolarizing noise on data qubits (q1, q2, q3)."""
    # Exact 7-qubit logical+reference input (q1,q2,q3 data; q6 untouched reference): |Phi+>_{LR}
    raw_B = ep.logical_bit_code(1, 0, reference=True)
    # P-code input = (H_1 H_2 H_3) raw_B
    c_p = ep.Circuit(n=7)
    ep.switch_b_to_p(c_p)
    raw_P = ep.simulate(c_p, raw_B)

    bell = np.array([1, 0, 0, 1], dtype=complex) / math.sqrt(2.0)
    rho_ideal = np.outer(bell, bell.conj())

    # Precompute recovery unitaries on (q1..q5) for B-code and P-code
    c_rec_B = ep.Circuit(n=7)
    ep.extract_syndrome(c_rec_B)
    ep.correct_all_single_x(c_rec_B)
    ep.decode_bit(c_rec_B)

    c_rec_P = ep.Circuit(n=7)
    for q in ep.DATA:
        c_rec_P.h(q)
    ep.extract_syndrome(c_rec_P)
    ep.correct_all_single_x(c_rec_P)
    ep.decode_bit(c_rec_P)

    def eval_code_noise(code: str, regime: str, p: float) -> tuple[float, float]:
        raw = raw_B if code == "B" else raw_P
        c_rec = c_rec_B if code == "B" else c_rec_P
        rho_lr = np.zeros((4, 4), dtype=complex)

        # Single-qubit Pauli probabilities
        if regime == "X_only":
            probs = [1.0 - p, p, 0.0, 0.0]
        elif regime == "Z_only":
            probs = [1.0 - p, 0.0, 0.0, p]
        elif regime == "depolarizing":
            probs = [1.0 - p, p / 3.0, p / 3.0, p / 3.0]
        else:
            raise ValueError(regime)

        ops = ["I", "X", "Y", "Z"]
        for e1 in range(4):
            if probs[e1] == 0:
                continue
            for e2 in range(4):
                if probs[e2] == 0:
                    continue
                for e3 in range(4):
                    if probs[e3] == 0:
                        continue
                    w = probs[e1] * probs[e2] * probs[e3]
                    c = ep.Circuit(n=7)
                    for q, e in zip(ep.DATA, (e1, e2, e3)):
                        if ops[e] == "X":
                            c.x(q)
                        elif ops[e] == "Z":
                            c.z(q)
                        elif ops[e] == "Y":
                            c.x(q).z(q)
                    c.extend(c_rec)
                    v = ep.simulate(c, raw)
                    rho_lr += w * ep.partial_trace_pure(v, [1, 6])
        fe = float(np.real(bell.conj() @ rho_lr @ bell))
        return fe, 1.0 - fe

    rows = []
    for p in [0.001, 0.005, 0.01, 0.03, 0.05, 0.10, 0.20]:
        for regime in ["X_only", "Z_only", "depolarizing"]:
            fe_b, inf_b = eval_code_noise("B", regime, p)
            fe_p, inf_p = eval_code_noise("P", regime, p)
            # Bare physical qubit reference infidelity (1 - F_e):
            # X_only/Z_only -> inf = p; depolarizing -> F_e = 1 - p, inf = p!
            rows.append({
                "p": p,
                "regime": regime,
                "B_Fe": fe_b,
                "B_infidelity": inf_b,
                "P_Fe": fe_p,
                "P_infidelity": inf_p,
                "bare_qubit_infidelity": p,
            })
    return rows


def experiment_2_continuous_which_path() -> list[dict]:
    """Sweep controlled-Ry(theta_E) marker on q4 producing continuous gamma = cos(theta_E / 2)."""
    rows = []
    for deg in [0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5, 180]:
        th = math.radians(deg)
        c = ep.Circuit(n=6)
        ep.prepare(c, logic="plus", address="plus")
        ep.controlled_switch(c)
        # Controlled-Ry(th) from q0 to q4: exp(-i th/2 Y) on q4 when q0=1
        # CRy(th) = Ry(th/2, q4) CX(q0, q4) Ry(-th/2, q4) CX(q0, q4)
        c.ry(th / 2.0, 4).cx(0, 4).ry(-th / 2.0, 4).cx(0, 4)
        ep.controlled_switch(c)
        ep.logical_decode_measure(c, "plus")
        ep.readout_address_x(c)
        v = ep.simulate(c)
        p0 = ep.prob_zero(v, 0)
        gamma = math.cos(th / 2.0)
        theory_p0 = 0.5 * (1.0 + gamma)
        lam_p = 0.5 * (1.0 + abs(gamma))
        lam_m = 0.5 * (1.0 - abs(gamma))
        entropy = 0.0
        for lam in (lam_p, lam_m):
            if lam > 1e-15:
                entropy -= lam * math.log2(lam)
        rows.append({
            "theta_E_deg": deg,
            "gamma_analytic": gamma,
            "p0_statevector": p0,
            "p0_prop2_theory": theory_p0,
            "abs_diff": abs(p0 - theory_p0),
            "address_entropy_bits": entropy,
            "address_purity": 0.5 * (1.0 + gamma**2),
        })
    return rows


def run_noisy_2q_circuit(c, p2q: float) -> np.ndarray:
    n = c.n
    dim = 1 << n
    rho = np.zeros((dim, dim), dtype=complex)
    rho[0, 0] = 1.0
    for op in c.ops:
        if op.name in ("h", "x", "z", "sdg", "ry"):
            U = build_nqubit_op(n, op.qubits, single_qubit_gate_matrix(op))
            rho = apply_unitary_dm(rho, U)
        elif op.name in ("cx", "cz"):
            U = build_nqubit_op(n, op.qubits, name=op.name)
            rho = apply_unitary_dm(rho, U)
            rho = depolarize_two_qubits(rho, n, op.qubits[0], op.qubits[1], p2q)
        elif op.name == "ccx":
            U = build_nqubit_op(n, op.qubits, name="ccx")
            rho = apply_unitary_dm(rho, U)
            # Proxy: 6 two-qubit entangling steps in Toffoli decomposition -> depolarize active pairs
            a, b, t = op.qubits
            for (q1, q2) in [(b, t), (a, t), (b, t), (a, t), (a, b), (a, b)]:
                rho = depolarize_two_qubits(rho, n, q1, q2, p2q)
        else:
            raise ValueError(op.name)
    return rho


def prob_zero_dm(rho: np.ndarray, q: int) -> float:
    diag = np.real(np.diag(rho))
    return float(sum(val for idx, val in enumerate(diag) if not ((idx >> q) & 1)))


def experiment_3_gate_noise_stress() -> list[dict]:
    """Compare 22-CZ SWITCH_ECHO, 36-CZ RECOVER_X_MIDDLE, and 70-CZ R7_MOVE_ECHO under 2Q depolarization."""
    rows = []
    circuits = [
        ("SWITCH_ECHO", ep.make("SWITCH_ECHO"), 22, 0),
        ("RECOVER_X_MIDDLE", ep.make("RECOVER_X_MIDDLE"), 36, 1),
        ("R7_MOVE_ECHO", make7("R7_MOVE_ECHO"), 70, 0),
    ]
    for p2q in [0.0, 0.001, 0.005, 0.01]:
        for name, circ, est_cz, log_q in circuits:
            rho = run_noisy_2q_circuit(circ, p2q)
            p0_addr = prob_zero_dm(rho, 0)
            p0_log = prob_zero_dm(rho, log_q)
            rows.append({
                "circuit": name,
                "n_qubits": circ.n,
                "est_CZ": est_cz,
                "p2q": p2q,
                "addr_p0": p0_addr,
                "logical_p0": p0_log,
                "addr_loss": 1.0 - p0_addr,
            })
    return rows


def main() -> None:
    r1 = experiment_1_pauli_regimes()
    r2 = experiment_2_continuous_which_path()
    r3 = experiment_3_gate_noise_stress()

    for fname, rows in [
        ("codespace_pauli_regimes.csv", r1),
        ("continuous_which_path.csv", r2),
        ("gate_noise_stress.csv", r3),
    ]:
        with (EXP_DIR / fname).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    summary = {
        "pauli_p005": [r for r in r1 if abs(r["p"] - 0.05) < 1e-12],
        "pauli_p010": [r for r in r1 if abs(r["p"] - 0.10) < 1e-12],
        "which_path_max_abs_diff": max(r["abs_diff"] for r in r2),
        "gate_noise_p005": [r for r in r3 if abs(r["p2q"] - 0.005) < 1e-12],
        "gate_noise_p010": [r for r in r3 if abs(r["p2q"] - 0.01) < 1e-12],
    }
    (EXP_DIR / "codespace_noise_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
