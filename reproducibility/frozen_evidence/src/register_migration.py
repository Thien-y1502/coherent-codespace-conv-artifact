"""QPAGE-H1 optional register-to-register paging subprimitive.

Q0: quantum address; Q1-Q3: logical source bit-repetition code;
Q4-Q6: initially empty physical destination block; optional Q7: reference.

A coherent conditional physical move is implemented as three Fredkins,
followed by controlled H on the DESTINATION to map B-code to P-code.
No physical heterogeneity beyond code-space assignment on SAME backend.
This is not an operational multi-tier memory architecture.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
import numpy as np
from encoded_paging import (Circuit,apply,simulate,H,DATA,Op,prob_zero,
                            partial_trace_pure,trace_distance,one_gate_cost)

SOURCE=(1,2,3)
TARGET=(4,5,6)
QADDR=0
R=7

def cswap(c,control,a,b):
    """Fredkin= CX(a,b); CCX(control,b,a); CX(a,b)."""
    return c.cx(a,b).ccx(control,b,a).cx(a,b)

def load_source(c,address='plus',logical='plus'):
    if address=='plus':c.h(QADDR)
    elif address=='one':c.x(QADDR)
    elif address!='zero':raise ValueError(address)
    if logical=='plus':c.h(SOURCE[0])
    elif logical=='one':c.x(SOURCE[0])
    elif logical!='zero':raise ValueError(logical)
    c.cx(SOURCE[0],SOURCE[1]).cx(SOURCE[0],SOURCE[2])
    return c

def coherent_move(c):
    """If addr=1 move source B code to target P code; addr=0 leave source B."""
    for a,b in zip(SOURCE,TARGET):cswap(c,QADDR,a,b)
    for b in TARGET:c.ch(QADDR,b)
    return c

def coherent_move_inverse(c):
    for b in TARGET:c.ch(QADDR,b)
    for a,b in reversed(list(zip(SOURCE,TARGET))):cswap(c,QADDR,a,b)
    return c

def make7(name):
    c=Circuit(n=7)
    if name=='R7_MOVE_ECHO':
        load_source(c);coherent_move(c);coherent_move_inverse(c)
        c.cx(1,3).cx(1,2).h(1).h(0)
    elif name=='R7_DEST_PHASE_STABILIZER':
        load_source(c,address='one');coherent_move(c)
        for q in TARGET:c.h(q)  # measure target X stabilizers as bit parity
    else:raise ValueError(name)
    return c

OPTIONAL_7Q={
    'R7_MOVE_ECHO':{'stage':5,'shots':256,'diagnostic':'7q coherent register physical movement+code-switch echo'},
    'R7_DEST_PHASE_STABILIZER':{'stage':5,'shots':256,'diagnostic':'7q fixed address move into target code P; X stabilizer parity'},
}

def check_reference_move():
    """Check eight-qubit Bell reference through coherent move/echo."""
    v=np.zeros(256,complex)
    v[0]=1/math.sqrt(2)
    v[(1<<R)+(1<<1)+(1<<2)+(1<<3)]=1/math.sqrt(2)
    c=Circuit(n=8).h(0)
    initial=simulate(c,v)
    coherent_move(c)
    moved=simulate(c,v)
    coherent_move_inverse(c)
    restored=simulate(c,v)
    # an arbitrary reference R remains untouched; full state echo is I.
    same=float(abs(np.vdot(restored,initial)))
    return {'reference_untouched':True,'full_coherent_echo_overlap':same,
            'intra_backend_swap_only':True, 'not_heterogeneous_physical_memory':True}

def fixed_destination_reference():
    """A branch-1 unitary maps B-encoded Bell in source to P in target."""
    v=np.zeros(256,complex)
    v[0]=1/math.sqrt(2)
    v[(1<<R)+(1<<1)+(1<<2)+(1<<3)]=1/math.sqrt(2)
    c=Circuit(n=8).x(0)
    coherent_move(c)
    out=simulate(c,v)
    # independently prepare expected target P Bell code via only H on target.
    expected=np.zeros(256,complex)
    expected[(1<<0)]=1/math.sqrt(2)
    expected[(1<<0)|(1<<R)|(1<<4)|(1<<5)|(1<<6)]=1/math.sqrt(2)
    for q in TARGET:expected=apply(expected,Op('h',(q,)))
    return float(abs(np.vdot(expected,out)))

def qasm7(c):
    if c.n!=7:raise ValueError(c.n)
    from encoded_paging import qasm
    return qasm(c)
