from pathlib import Path
import re

p19 = Path(__file__).resolve().parent.parent
raw = (p19 / "source_original_readonly" / "main.tex").read_text(encoding="utf-8")
lines = raw.splitlines()

def grab(marker_start, marker_end=None, include_end=False):
    i0 = next(i for i, l in enumerate(lines) if marker_start in l)
    if marker_end is None:
        return "\n".join(lines[i0:])
    i1 = next(i for i in range(i0 + 1, len(lines)) if marker_end in lines[i])
    if include_end:
        i1 += 1
    return "\n".join(lines[i0:i1])

# Extract exact blocks from source_original_readonly/main.tex
preamble = """\\documentclass[conference]{IEEEtran}
\\IEEEoverridecommandlockouts
\\usepackage[T1]{fontenc}
\\usepackage[utf8]{inputenc}
\\usepackage{amsmath,amssymb,amsfonts,amsthm}
\\usepackage{graphicx,placeins}
\\usepackage{booktabs}
\\usepackage{multirow}
\\usepackage{xcolor}
\\usepackage{cite}
\\usepackage{algpseudocode}
\\usepackage[hidelinks]{hyperref}
\\numberwithin{equation}{section}
\\newtheorem{theorem}{Theorem}
\\newtheorem{proposition}[theorem]{Proposition}
\\newtheorem{lemma}[theorem]{Lemma}
\\newtheorem{corollary}[theorem]{Corollary}
\\newtheorem{definition}[theorem]{Definition}
\\begin{document}
\\title{Coherent Code-Space Conversion and Register Transfer for Logical Quantum Pages: Exact-Circuit and Restricted-Noise Analysis}
\\author{
\\IEEEauthorblockN{1\\textsuperscript{st} Nguyen Minh Tuan}
\\IEEEauthorblockA{
Quantum Intelligence Algorithms Laboratory\\\\
Department of Information Security, Faculty of Information Technology\\\\
Posts and Telecommunications Institute of Technology\\\\
Ho Chi Minh City, 70000, Viet Nam\\\\
minhtuan@ptit.edu.vn
}
\\and
\\IEEEauthorblockN{2\\textsuperscript{nd} Bui Phi Hung}
\\IEEEauthorblockA{
Quantum Intelligence Algorithms Laboratory\\\\
Department of Information Security, Faculty of Information Technology\\\\
Posts and Telecommunications Institute of Technology\\\\
Ho Chi Minh City, 70000, Viet Nam\\\\
n23dcat028@student.ptithcm.edu.vn
}
}
\\maketitle
"""

abs_intro_rel_phys = grab("\\begin{abstract}", "\\section{Coherent Code-Space Conversion}")
tier_bound = grab("\\subsection{Physical Tier Semantics}", "\\section{Quantum-Channel Consequences")
sec4_conv = grab("\\section{Coherent Code-Space Conversion}", "\\section{Register-to-Register Transfer")
sec5_move = grab("\\section{Register-to-Register Transfer", "\\section{Restricted Syndrome Recovery")
sec13_comp = grab("\\section{Circuit Composition and Information-Preserving Control}", "\\section{Complete Restricted-Noise Grid")
sec9_ref   = grab("\\section{Reference-System Calculus and Full Channel Interpretation}", "\\section{Detailed Error-Pattern")
sec6_syn   = grab("\\section{Restricted Syndrome Recovery and Noise Semantics}", "\\section{Circuit Program and Evidence Protocol}")
sec10_pat  = grab("\\section{Detailed Error-Pattern and Stabilizer Analysis}", "\\section{Traceability of Circuit Tests")
sec12_chan = grab("\\section{Quantum-Channel Consequences of the Restricted Model}", "\\section{Circuit Composition")
sec16_ent  = grab("\\section{Coherence Witnesses and Entropy of a Recorded Path}", "\\section{Operator-Level Reconstruction")
sec17_op   = grab("\\section{Operator-Level Reconstruction of the Parity Tests}", "\\begin{thebibliography}")
sec7_prog  = grab("\\section{Circuit Program and Evidence Protocol}", "\\section{Numerical Results and Interpretation}")
sec11_diag = grab("\\subsection{Diagnostic Readout}", "\\subsection{Physical Tier Semantics}")
sec15_cons = grab("\\section{Source-to-Result Consistency}", "\\subsection{Mathematical and Physical Evidence}")
sec8_res   = grab("\\section{Numerical Results and Interpretation}", "\\section{Discussion and Limitations}")
sec14_grid = grab("\\section{Complete Restricted-Noise Grid and Numerical Protocol}", "\\section{Source-to-Result Consistency}")
sec15_end  = grab("\\subsection{Mathematical and Physical Evidence}", "\\section{Coherence Witnesses")
sec_disc   = grab("\\section{Discussion and Limitations}", "\\section{Conclusion}")
sec_conc   = grab("\\section{Conclusion}", "\\appendices")
bib_block  = grab("\\begin{thebibliography}{99}")

# Promote/demote relocated sections into cohesive subsections cleanly
def sec_to_sub(txt, new_sub=None):
    ls = txt.splitlines()
    if ls and ls[0].startswith("\\section{"):
        if new_sub:
            ls[0] = f"\\subsection{{{new_sub}}}"
        else:
            ls[0] = ls[0].replace("\\section{", "\\subsection{", 1)
    out = []
    for l in ls:
        if l.startswith("\\subsection{") and l != ls[0]:
            l = l.replace("\\subsection{", "\\subsubsection{", 1)
        out.append(l)
    return "\n".join(out)

# Build clean 8-section body (0 post-Conclusion sections, 0 \appendices)
sec4_merged = "\n\n".join([
    "\\section{Coherent Code-Space Conversion and Register Transfer}",
    sec_to_sub(sec4_conv, "Controlled Code-Space Conversion and Basis-Fidelity Insufficiency").replace("\\subsection{Controlled Code Conversion}", "\\subsubsection{Controlled Code Conversion}").replace("\\subsection{Basis-Fidelity Insufficiency}", "\\subsubsection{Basis-Fidelity Insufficiency}").replace("\\subsection{Six-Qubit Diagnostic}", "\\subsubsection{Six-Qubit Diagnostic}"),
    sec_to_sub(sec5_move, "Encoded Register-to-Register Transfer and Which-Path Diagnostics").replace("\\subsection{Encoded State Transfer}", "\\subsubsection{Encoded State Transfer}").replace("\\subsection{Environmental Path Information}", "\\subsubsection{Environmental Path Information}").replace("\\subsection{Transfer Resources}", "\\subsubsection{Transfer Resources}"),
    sec_to_sub(sec13_comp, "Controlled-SWAP Composition, Coherent Deallocation, and Operator Transport"),
    sec_to_sub(sec9_ref, "Reference-System Purification, Cross Terms, and Diamond-Distance Requirements"),
])

sec5_merged = "\n\n".join([
    "\\section{Channel-Level Semantics, Syndrome Recovery, and Parity Operators}",
    sec_to_sub(sec6_syn, "Restricted Parity Extraction and Logical Bit-Flip Channel").replace("\\subsection{Parity Syndrome Extraction}", "\\subsubsection{Parity Syndrome Extraction}").replace("\\subsection{Logical Bit-Flip Probability}", "\\subsubsection{Logical Bit-Flip Probability}").replace("\\subsection{Model and Device Evidence}", "\\subsubsection{Model and Device Evidence}"),
    sec_to_sub(sec10_pat, "Complete Bit-Flip Enumeration, Syndrome Subspaces, and Phase-Error Counterexample"),
    sec_to_sub(sec12_chan, "Channel Entanglement Fidelity, Address Dephasing, and Compositional Error"),
    sec_to_sub(sec16_ent, "Which-Path Entropy and Marker Uncomputation"),
    sec_to_sub(sec17_op, "Operator-Level Parity Projectors and Three-Qubit Limits"),
])

sec6_merged = "\n\n".join([
    "\\section{Circuit Program, Protocols, and Resource Accounting}",
    sec_to_sub(sec7_prog, "Diagnostic Circuit Suite, Gate Inventory, and Paging Interface").replace("\\subsection{Circuit Set and Readout}", "\\subsubsection{Circuit Set and Readout}").replace("\\subsection{Resource Accounting}", "\\subsubsection{Resource Accounting}").replace("\\subsection{Online Paging Interface}", "\\subsubsection{Online Paging Interface}"),
    sec_to_sub(sec11_diag, "Diagnostic Readout Conventions"),
    sec_to_sub(sec15_cons, "Stage Accounting and Hardware Measurement Boundaries"),
])

# In sec8_res, drop redundant partial 9-row tab:noisepts because complete 11-row tab:allnoise is included cleanly in Sec VII
s8_clean = sec8_res
if "\\begin{table}[t]\\centering\\footnotesize\n\\caption{Selected points" in s8_clean:
    i_a = s8_clean.index("\\begin{table}[t]\\centering\\footnotesize\n\\caption{Selected points")
    i_b = s8_clean.index("\\end{table}", i_a) + len("\\end{table}")
    s8_clean = s8_clean[:i_a] + s8_clean[i_b:]
s8_clean = s8_clean.replace("Table~\\ref{tab:noisepts}", "Table~\\ref{tab:allnoise}")

sec7_merged = "\n\n".join([
    "\\section{Numerical Results and Source-to-Result Reconciliation}",
    sec_to_sub(s8_clean, "Coherence Visibility, Reference Overlaps, and Resource Boundaries").replace("\\subsection{Coherence and Path Information}", "\\subsubsection{Coherence and Path Information}").replace("\\subsection{Reference-Preserving Transfer}", "\\subsubsection{Reference-Preserving Transfer}").replace("\\subsection{Resources and Boundaries}", "\\subsubsection{Resources and Boundaries}"),
    sec_to_sub(sec14_grid, "Complete Restricted-Noise Grid and Fault-Path Precision"),
    sec_to_sub(sec15_end, "Retained Analytical Statements Versus Unestablished Claims"),
])

sec8_merged = "\n\n".join([
    "\\section{Discussion, Limitations, and Conclusion}",
    sec_disc.replace("\\section{Discussion and Limitations}", "\\subsection{Implications and Evidence Boundaries}"),
    sec_conc.replace("\\section{Conclusion}", "\\subsection{Conclusion}"),
])

declarations = """\\section*{Declarations}
Authors' contributions: Nguyen Minh Tuan and Bui Phi Hung contributed conceptualization, theoretical derivations, circuit verification, figure generation, and manuscript preparation.\\\\
Availability of data and materials: Source circuit specifications, recorded numerical CSV/JSON artifacts, figure scripts, and SHA-256 provenance records are available at \\url{https://github.com/Thien-y1502/coherent-codespace-conv-artifact}.\\\\
Competing interests: The authors declare no competing interests.\\\\
Funding: This study is supported by Posts and Telecommunications Institute of Technology, Viet Nam.\\\\
Ethical approval and consent declarations: Not applicable.

\\FloatBarrier"""

body = "\n\n".join([
    preamble,
    abs_intro_rel_phys,
    tier_bound,
    sec4_merged,
    sec5_merged,
    sec6_merged,
    sec7_merged,
    sec8_merged,
    declarations,
    bib_block,
])

# Fix figures, captions, table caption, and references
body = body.replace("figures/coherent_transfer_model.pdf", "fig1.pdf")
body = body.replace("figures/which_path.pdf", "fig2.pdf")
body = body.replace("figures/restricted_noise.pdf", "fig3.pdf")
body = body.replace("figures/estimated_gate_cost.pdf", "fig4.pdf")
body = body.replace("figures/evidence_boundary.pdf", "fig5.pdf")
body = body.replace("figures/diagnostic_gate_counts.pdf", "fig6.pdf")

# Capitalize Table III caption & enhance Table VI (tab:allnoise) with p - p_L(p) column cleanly
body = body.replace("\\caption{recorded ideal six-qubit diagnostics.", "\\caption{Recorded ideal six-qubit diagnostics.")
old_tab_allnoise = """\\begin{table}[t]\\centering\\footnotesize
\\caption{Full fixed restricted-X grid. $\\Delta_{\\mathrm{mat}}$ is the numerical trace-distance difference between two evaluations of the stipulated model, not an experimentally observed hardware error.}
\\label{tab:allnoise}
\\begin{tabular}{rrr}\\toprule
Physical $p$ & Logical $p_L$ & $\\Delta_{\\mathrm{mat}}$\\\\\\midrule
0.000 & 0.000000000 & $2.22\\times10^{-16}$\\\\
0.001 & 0.000002998 & $2.78\\times10^{-16}$\\\\
0.005 & 0.000074750 & $2.78\\times10^{-16}$\\\\
0.010 & 0.000298000 & $1.67\\times10^{-16}$\\\\
0.030 & 0.002646000 & $2.23\\times10^{-16}$\\\\
0.050 & 0.007250000 & $1.13\\times10^{-16}$\\\\
0.100 & 0.028000000 & $3.42\\times10^{-16}$\\\\
0.200 & 0.104000000 & $4.16\\times10^{-16}$\\\\
0.300 & 0.216000000 & $1.80\\times10^{-16}$\\\\
0.500 & 0.500000000 & $2.22\\times10^{-16}$\\\\
1.000 & 1.000000000 & $2.22\\times10^{-16}$\\\\\\bottomrule
\\end{tabular}\\end{table}"""

new_tab_allnoise = """\\begin{table}[ht!]\\centering\\footnotesize\\setlength{\\tabcolsep}{4pt}
\\caption{Full eleven-point restricted independent-$X$ noise grid and CPTP matrix verification. Values denote stipulated model probabilities and double-precision matrix discrepancies $\\Delta_{\\mathrm{mat}}$, not hardware fault frequencies.}
\\label{tab:allnoise}
\\begin{tabular}{rrrrl}\\toprule
$p$ & $p_L(p)$ & $p - p_L(p)$ & $\\Delta_{\\mathrm{mat}}$ & Regime\\\\\\midrule
0.000 & 0.000000000 & 0.000000000 & $2.22\\times10^{-16}$ & exact\\\\
0.001 & 0.000002998 & 0.000997002 & $2.78\\times10^{-16}$ & quadratic\\\\
0.005 & 0.000074750 & 0.004925250 & $2.78\\times10^{-16}$ & quadratic\\\\
0.010 & 0.000298000 & 0.009702000 & $1.67\\times10^{-16}$ & quadratic\\\\
0.030 & 0.002646000 & 0.027354000 & $2.23\\times10^{-16}$ & quadratic\\\\
0.050 & 0.007250000 & 0.042750000 & $1.13\\times10^{-16}$ & quadratic\\\\
0.100 & 0.028000000 & 0.072000000 & $3.42\\times10^{-16}$ & nonlinear\\\\
0.200 & 0.104000000 & 0.096000000 & $4.16\\times10^{-16}$ & nonlinear\\\\
0.300 & 0.216000000 & 0.084000000 & $1.80\\times10^{-16}$ & nonlinear\\\\
0.500 & 0.500000000 & 0.000000000 & $2.22\\times10^{-16}$ & crossing\\\\
1.000 & 1.000000000 & 0.000000000 & $2.22\\times10^{-16}$ & deterministic\\\\\\bottomrule
\\end{tabular}\\end{table}"""
assert old_tab_allnoise in body
body = body.replace(old_tab_allnoise, new_tab_allnoise)

# Ensure explicit Table~\ref{tab:stages}, Figure~\ref{...} cross-references & [ht!] floats
body = body.replace(
    "The recorded execution data explicitly record zero provider submissions;",
    "Table~\\ref{tab:stages} summarizes the six-stage circuit and shot accounting, and the recorded execution data explicitly document zero provider submissions;"
)
body = body.replace("the recorded results contains fifteen six-qubit", "The recorded results contain fifteen six-qubit")
body = body.replace("\\begin{figure}[t]", "\\begin{figure}[ht!]")
body = body.replace("\\begin{figure*}[t]", "\\begin{figure*}[ht!]")
body = body.replace("\\begin{table}[t]", "\\begin{table}[ht!]")
body = body.replace("\\begin{table*}[t]", "\\begin{table*}[ht!]")
body = body.replace("Comparing a *hardware* channel", "Comparing a hardware channel")
body = body.replace("Shor\\&apos;s", "Shor's")

# Remove \emph in bibliography & replace N. M. Tuan -> Nguyen Minh Tuan
body = body.replace("\\emph{Cambridge University Press}", "Cambridge University Press")
body = body.replace("\\emph{Proceedings of OSDI 2025, pp. 429--447}", "Proceedings of OSDI 2025, pp. 429--447")
body = body.replace("N. M. Tuan", "Nguyen Minh Tuan")

# Fix all 17 it/its/itself occurrences cleanly
prose_fixes = [
    ("retaining only computational-basis data is therefore insufficient.", "retaining only computational-basis data is therefore insufficient for general payloads."),
    ("address its interference", "address branch interference"),
    ("without altering the correctness of either classical branch.", "without altering the correctness of either classical branch."),
    ("It does not mean that the syndrome can always be erased", "That amplitude independence does not mean the syndrome can always be erased"),
    ("The marker gate itself is reversible.", "The marker gate is reversible."),
    ("preserves it", "preserves that state"),
    ("returns it", "returns that encoded state"),
    ("It does not determine the off-diagonal operator", "That branch measurement does not determine the off-diagonal operator"),
    ("Each operator is unitary because its two branches are unitary", "Each operator is unitary because both address branches are unitary"),
    ("leaving its reduced state", "leaving the reduced state"),
    ("without losing its coherence", "without losing coherence"),
    ("preserves its entanglement", "preserves entanglement"),
    ("its von Neumann entropy is therefore", "the von Neumann entropy is therefore"),
    ("Its von Neumann entropy is therefore", "The resulting von Neumann entropy is therefore"),
    ("between the address and its environment,", "between the address and the marker environment,"),
    ("its interference test succeeds.", "the interference test succeeds."),
    ("the original source's complete three-qubit amplitudes in the destination, not merely the same computational-basis bit string.", "the complete three-qubit source amplitudes in the destination, rather than merely a computational-basis bit string."),
    ("its ideal inverse", "the ideal inverse"),
    ("its inverse", "the corresponding inverse"),
    ("its own inverse", "self-inverse"),
    ("its two branches", "both branches"),
    ("its logical input", "the logical input"),
    ("its noise", "the corresponding noise"),
    ("its action", "the channel action"),
    ("its support", "that support"),
    ("its syndrome", "that syndrome"),
    ("its fidelity", "that fidelity"),
    ("its behavior", "that behavior"),
    ("its value", "that value"),
    ("its interpretation", "that interpretation"),
    ("its operation", "that operation"),
    ("its input", "the input"),
    ("its output", "the output"),
    ("its state", "the state"),
    ("its phase", "the phase"),
    ("its register", "the register"),
    ("its physical", "the physical"),
    ("its error", "the error"),
    ("its ideal", "the ideal"),
    ("its source", "the source"),
    ("its expected", "the expected"),
    ("its recorded", "the recorded"),
    ("its intended", "the intended"),
    ("its target", "the target"),
    ("its environment", "the environment"),
    ("its code", "the code"),
    ("its data", "the data"),
    ("its logical", "the logical"),
    ("its effect", "the effect"),
    ("its result", "the result"),
    ("its proof", "the proof"),
    ("its channel", "the channel"),
    ("its model", "the model"),
    ("its construction", "the construction"),
    ("CPTP by its Kraus decomposition", "CPTP by the Kraus decomposition"),
    ("neither $\\gamma$ nor its dependence on gate depth", "neither $\\gamma$ nor the dependence of $\\gamma$ on gate depth"),
    ("restores the environment to its initial state.", "restores the environment to the initial state."),
    ("preserve the encoded logical state with its external reference", "preserve the encoded logical state with the external reference"),
    ("the logical error it diagnoses", "the diagnosed logical error"),
    ("and return it under the exact inverse.", "and return the encoded payload under the exact inverse."),
    ("its role", "that role"),
    ("itself", ""),
    ("in itself", "by construction"),
]
for old, new in prose_fixes:
    body = body.replace(old, new)

# Check remaining it/its/itself strictly and fix exact phrases if any remain
rem = []
for idx, l in enumerate(body.splitlines(), 1):
    if re.search(r"\b(it|its|itself)\b", l, re.I):
        rem.append((idx, l))
if rem:
    print("Remaining it/its/itself lines:")
    for idx, l in rem:
        print(f"  L{idx}: {l}")

body = re.sub(r"\n{3,}", "\n\n", body)
(p19 / "overleaf_package" / "main.tex").write_text(body, encoding="utf-8")
print("Wrote 19_J42 main.tex, chars:", len(body))
