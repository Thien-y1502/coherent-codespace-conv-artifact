"""QPAGE-H1: explicit 6-qubit physical gate diagnostics for an online paging primitive.

Two distinct repetition code spaces on 3 physical qubits:
  B: span{|000>, |111>} correcting ONE X fault (not general Pauli noise)
  P: H^{tensor 3} B correcting ONE Z fault (not general Pauli noise)
Known reversible B<->P basis conversion is H^{tensor 3}.  Coherent
address-controlled code switching is implemented via three CH gates.

Qubit order is little-endian: q0 address; q1,q2,q3 data; q4,q5
syndrome. q6 optional untouched reference in independent CPU tests.
All hardware circuits end in measurement; no mid-circuit measurements.
The suite is a PHYSICAL-GATE microbenchmark, NOT physical memory migration.
"""
from __future__ import annotations
from dataclasses import dataclass
from collections import Counter
import math
from typing import Iterable
import numpy as np

N_HW=6
ADDR=0
DATA=(1,2,3)
SYN=(4,5)
REF=6
X=np.array([[0,1],[1,0]],dtype=complex)
H=np.array([[1,1],[1,-1]],dtype=complex)/math.sqrt(2)
Z=np.diag([1,-1]).astype(complex)
I2=np.eye(2,dtype=complex)

@dataclass(frozen=True)
class Op:
    name: str
    qubits: tuple[int,...]
    param: float | None = None

class Circuit:
    def __init__(self,n=N_HW):
        self.n=n
        self.ops: list[Op]=[]
    def _add(self,name,*q,param=None):
        if len(set(q))!=len(q) or any(x<0 or x>=self.n for x in q):
            raise ValueError((name,q,self.n))
        self.ops.append(Op(name,tuple(q),param));return self
    def h(self,q):return self._add('h',q)
    def x(self,q):return self._add('x',q)
    def z(self,q):return self._add('z',q)
    def sdg(self,q):return self._add('sdg',q)
    def ry(self,angle,q):return self._add('ry',q,param=float(angle))
    def cx(self,c,t):return self._add('cx',c,t)
    def cz(self,c,t):return self._add('cz',c,t)
    def ccx(self,a,b,t):return self._add('ccx',a,b,t)
    def ch(self,c,t):
        """Exact controlled-H: CH=CRy(pi/2) CZ (time order CZ, then CRy)."""
        self.cz(c,t)
        self.ry(math.pi/4,t)
        self.cx(c,t)
        self.ry(-math.pi/4,t)
        self.cx(c,t)
        return self
    def extend(self,other):
        self.ops.extend(other.ops);return self

def encode_bit(c):
    c.cx(1,2).cx(1,3)
    return c

def decode_bit(c):
    return c.cx(1,3).cx(1,2)

def switch_b_to_p(c):
    for d in DATA:c.h(d)
    return c

def controlled_switch(c):
    for d in DATA:c.ch(ADDR,d)
    return c

def extract_syndrome(c):
    """Coherent Z1Z2 and Z2Z3 parity extraction, without data measurement."""
    return c.cx(1,4).cx(2,4).cx(2,5).cx(3,5)

def correct_all_single_x(c):
    """Unitary correction conditioned on a retained coherent syndrome record.

    syndromes 10 -> X(q1); 11 -> X(q2); 01 -> X(q3).
    Implements a recovery on the single-X error model, not fault tolerant.
    """
    c.x(5).ccx(4,5,1).x(5)
    c.ccx(4,5,2)
    c.x(4).ccx(4,5,3).x(4)
    return c  # syndrome ancillas retain which-error information; not |00>

def prepare(c,logic='plus',address='plus'):
    if address=='plus':c.h(ADDR)
    elif address=='one':c.x(ADDR)
    elif address!='zero':raise ValueError(address)
    if logic=='plus':c.h(1)
    elif logic=='one':c.x(1)
    elif logic!='zero':raise ValueError(logic)
    return encode_bit(c)

def logical_decode_measure(c,logic='plus'):
    decode_bit(c)
    if logic=='plus':c.h(1)
    if logic not in ('plus','zero','one'):raise ValueError(logic)
    return c

def readout_address_x(c):
    return c.h(ADDR)

def make(name:str)->Circuit:
    c=Circuit()
    if name=='M0_ZERO':pass
    elif name=='M1_ADDR1':c.x(ADDR)
    elif name=='M2_DATA1':c.x(1)
    elif name.startswith('CTX_'):
        c.h(ADDR);c.h(1)
        basis=name[4:]
        if basis=='X':c.h(1)
        elif basis=='Y':c.sdg(1).h(1)
        elif basis!='Z':raise ValueError(name)
        c.h(ADDR)
    elif name in ('SWITCH_ECHO','WHICH_TIER_LEAK','PATH_ERASE','SWITCH_ONE_BRANCH'):
        prepare(c,logic='plus',address='one' if name=='SWITCH_ONE_BRANCH' else 'plus')
        controlled_switch(c)
        if name in ('WHICH_TIER_LEAK','PATH_ERASE'):
            c.cx(ADDR,4)
            if name=='PATH_ERASE':c.cx(ADDR,4)
        controlled_switch(c)  # return to same code and check logical state
        logical_decode_measure(c,'plus')
        if name!='SWITCH_ONE_BRANCH':readout_address_x(c)
    elif name in ('CODE_B_ZPARITY','CODE_P_XPARITY'):
        prepare(c,logic='plus',address='one')
        if name=='CODE_P_XPARITY':
            controlled_switch(c)
            for d in DATA:c.h(d)  # X-basis measurement for X_i X_j stabilizers
    elif name in ('SYN_NOERROR','SYN_X_MIDDLE','RECOVER_X_MIDDLE'):
        prepare(c,logic='plus',address='plus')
        controlled_switch(c)
        controlled_switch(c)
        if name!='SYN_NOERROR':c.x(2)
        extract_syndrome(c)
        if name=='RECOVER_X_MIDDLE':
            # Correct the syndrome 11 with a coherent decoder (both controls).
            c.ccx(4,5,2)
            extract_syndrome(c)
        # Syndrome-only experiments do not claim logical recovery.
        if name=='RECOVER_X_MIDDLE':logical_decode_measure(c,'plus')
        readout_address_x(c)
    else:raise ValueError(name)
    return c

SUITE={
    'M0_ZERO':{'shots':128,'stage':0},
    'M1_ADDR1':{'shots':128,'stage':0},
    'M2_DATA1':{'shots':128,'stage':0},
    'CTX_Z':{'shots':256,'stage':1},
    'CTX_X':{'shots':256,'stage':1},
    'CTX_Y':{'shots':256,'stage':1},
    'SWITCH_ECHO':{'shots':256,'stage':2},
    'WHICH_TIER_LEAK':{'shots':256,'stage':2},
    'PATH_ERASE':{'shots':256,'stage':2},
    'SWITCH_ONE_BRANCH':{'shots':256,'stage':2},
    'CODE_B_ZPARITY':{'shots':256,'stage':3},
    'CODE_P_XPARITY':{'shots':256,'stage':3},
    'SYN_NOERROR':{'shots':256,'stage':4},
    'SYN_X_MIDDLE':{'shots':256,'stage':4},
    'RECOVER_X_MIDDLE':{'shots':256,'stage':4},
}

def qasm(c):
    head=['OPENQASM 2.0;','include "qelib1.inc";',f'qreg q[{c.n}];',f'creg c[{c.n}];']
    lines=[]
    for op in c.ops:
        n=op.name
        if n=='ry':lines.append(f'ry({op.param:.16g}) q[{op.qubits[0]}];')
        else:lines.append(f"{n} "+','.join(f'q[{v}]' for v in op.qubits)+';')
    for j in range(c.n):lines.append(f'measure q[{j}] -> c[{j}];')
    return '\n'.join(head+lines)+'\n'

def one_gate(n,idx,u):
    res=np.zeros((1<<n,1<<n),complex)
    for col in range(1<<n):
        b=(col>>idx)&1
        for bit in range(2):
            row=(col&~(1<<idx)) | (bit<<idx)
            res[row,col]=u[bit,b]
    return res

def apply_one(v,q,u):
    shape=list(v.shape)
    stride=1<<q
    arr=v.copy()
    for i in range(len(v)):
        if not (i&stride):
            j=i|stride
            arr[i]=u[0,0]*v[i]+u[0,1]*v[j]
            arr[j]=u[1,0]*v[i]+u[1,1]*v[j]
    return arr

def apply_multi(v,controls,target):
    out=v.copy(); mask=1<<target
    for i in range(len(v)):
        if not i&mask and all(i&(1<<c) for c in controls):
            j=i|mask;out[i],out[j]=v[j],v[i]
    return out

def apply(v,op):
    n=op.name;q=op.qubits
    if n in ('h','x','z','sdg','ry'):
        u={'h':H,'x':X,'z':Z,'sdg':np.diag([1,-1j])}.get(n)
        if n=='ry':
            t=op.param/2;u=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]],complex)
        return apply_one(v,q[0],u)
    if n=='cx':return apply_multi(v,[q[0]],q[1])
    if n=='ccx':return apply_multi(v,[q[0],q[1]],q[2])
    if n=='cz':
        out=v.copy()
        for i in range(len(v)):
            if (i>>q[0])&1 and (i>>q[1])&1:out[i]*=-1
        return out
    raise ValueError(n)

def simulate(c,init=None):
    v=np.zeros(1<<c.n,dtype=complex) if init is None else np.asarray(init,dtype=complex).copy()
    if init is None:v[0]=1
    for op in c.ops:v=apply(v,op)
    if not np.isclose(np.vdot(v,v),1.0):raise AssertionError('not normalized')
    return v

def prob_one(v,q):
    return float(sum(abs(v[i])**2 for i in range(len(v)) if ((i>>q)&1)))

def prob_zero(v,q):return 1-prob_one(v,q)

def exp_z(v,q):return 1-2*prob_one(v,q)

def one_gate_cost(c):
    counts=Counter(x.name for x in c.ops)
    # proxy in abstract native entanglers (CZ): CNOT=one CZ plus H pulses; CCX six CX.
    return {'operations':len(c.ops),'logical_CX':counts['cx'],'logical_CZ':counts['cz'],
        'logical_CCX':counts['ccx'],'estimated_CZ_before_routing':counts['cx']+counts['cz']+6*counts['ccx'],
        'single_qubit_ops':sum(x for k,x in counts.items() if k not in ('cx','cz','ccx')),
        'n_qubits':c.n,'no_live_transpilation':True}

def get_expectations():
    results={}
    for name in SUITE:
        state=simulate(make(name))
        results[name]={
            'address_measured_zero_probability':prob_zero(state,0),
            'logical_measured_zero_probability':prob_zero(state,1),
            'syndrome_s0_one_probability':prob_one(state,4),
            'syndrome_s1_one_probability':prob_one(state,5),
            'resources':one_gate_cost(make(name)),
            'shots':SUITE[name]['shots'],
            'stage':SUITE[name]['stage'],
        }
    return results

def logical_bit_code(alpha,beta,*,reference=False):
    n=7 if reference else 6
    v=np.zeros(1<<n,dtype=complex)
    if reference:
        v[0]=math.sqrt(.5)
        v[(1<<REF)|(1<<1)|(1<<2)|(1<<3)]=math.sqrt(.5)
    else:
        v[0]=alpha
        v[(1<<1)|(1<<2)|(1<<3)]=beta
    return v

def check_reference_code_conversion():
    v=logical_bit_code(1,0,reference=True)
    cr=Circuit(n=7)
    cr.h(ADDR);controlled_switch(cr);controlled_switch(cr)
    out=simulate(cr,v)
    base=Circuit(n=7).h(ADDR)
    target=simulate(base,v)
    return float(abs(np.vdot(out,target)))

def abstract_recovery(v,error_qubit):
    c=Circuit(n=int(round(math.log2(len(v)))))
    if error_qubit is not None:c.x(error_qubit)
    extract_syndrome(c)
    correct_all_single_x(c)
    return simulate(c,v)

def partial_trace_pure(v,keep):
    n=int(round(math.log2(len(v))))
    keep=tuple(keep)
    other=tuple(q for q in range(n) if q not in keep)
    tensor=v.reshape((2,)*n,order="F")
    a=np.transpose(tensor,axes=keep+other).reshape((1<<len(keep),-1),order="F")
    return a@a.conj().T

def trace_distance(rho,sigma):
    d=(rho-sigma+rho.conj().T-sigma.conj().T)/2
    return .5*float(np.abs(np.linalg.eigvalsh(d)).sum())

def independent_bit_flip_probability(p):
    if not 0<=p<=1:raise ValueError(p)
    return 3*p*p-2*p**3


def noise_bell_choi(p):
    """Exact recovered logical Bell state under independent data-X faults."""
    if not 0<=p<=1:raise ValueError(p)
    raw=logical_bit_code(1,0,reference=True)
    rho=np.zeros((4,4),complex)  # order: logical q1 then reference q6
    for mask in range(8):
        weight=mask.bit_count()
        probability=p**weight*(1-p)**(3-weight)
        if probability==0:continue
        c=Circuit(n=7)
        for i,q in enumerate(DATA):
            if mask&(1<<i):c.x(q)
        extract_syndrome(c)
        correct_all_single_x(c)
        decode_bit(c)
        v=simulate(c,raw)
        rho+=probability*partial_trace_pure(v,[1,6])
    # Bell(00+11) and logical X displaced Bell(10+01)
    bell=np.array([1,0,0,1],complex)/math.sqrt(2)
    xb=np.array([0,1,1,0],complex)/math.sqrt(2)
    pl=independent_bit_flip_probability(p)
    theory=(1-pl)*np.outer(bell,bell.conj())+pl*np.outer(xb,xb.conj())
    return rho,theory
