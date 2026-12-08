"""Frozen, fail-closed analysis of *future* Open Quantum counts.

No remote connection, no SDK credentials, no submission, no quote, no spend.
All bitstrings must be QASM little-endian c5...c0 (rightmost bit is q0).
No post-hoc bit permutation or rejection of unfavorable counts.
"""
from __future__ import annotations
import csv
import hashlib
import json
import math
from pathlib import Path
from encoded_paging import SUITE,make,qasm

FROZEN_RULES={
    'version':'H1-PRE-QPU-20261020',
    'required_bits':6,
    'stage0_full_string_success_min':0.85,
    'stage1_address_x_max_spread':0.15,
    'stage1_wilson_95_lower_p0_min':0.70,
    'stage2_echo_wilson_95_lower_p0_min':0.70,
    'stage2_leak_abs_p0_minus_half_max':0.13,
    'stage2_leak_ci_must_include_half':True,
    'stage2_erase_wilson_95_lower_p0_min':0.70,
    'stage3_stabilizer_parity_success_min':0.80,
    'stage4_syndrome_success_min':0.80,
    'stage4_recovery_logical_success_min':0.80,
    'calibration_and_mapping_required_for_publication':True,
    'failure_protocol':'stop after any failing stage; no shot/result tuning, no duplicate paid POST',
}

def wilson(k,n,z=1.959963984540054):
    if n<=0 or not (0<=k<=n):raise ValueError((k,n))
    ph=k/n; t=z*z/n;mid=(ph+t/2)/(1+t)
    half=z/(1+t)*math.sqrt((ph*(1-ph)+t/4)/n)
    return (max(0,mid-half),min(1,mid+half))

def _validated_counts(counts,shots):
    if not isinstance(counts,dict) or not counts:raise ValueError('missing counts')
    d={}
    for key,v in counts.items():
        if not isinstance(key,str) or len(key)!=6 or any(c not in '01' for c in key):
            raise ValueError('INVALID_QASM_BIT_ORDER_OR_WIDTH (no auto reversal): '+str(key))
        if isinstance(v,bool) or not isinstance(v,int) or v<0:raise ValueError('invalid counts value')
        d[key]=v
    if sum(d.values())!=shots:raise ValueError('SHOTS_SUM_MISMATCH')
    return d

def measured_probability(counts,q,bit=0):
    total=sum(counts.values())
    good=sum(cnt for key,cnt in counts.items() if key[-1-q]==str(bit))
    return good,total,wilson(good,total)

def event_success(counts,condition):
    total=sum(counts.values())
    k=sum(c for key,c in counts.items() if condition(key))
    return {'n_good':k,'shots':total,'rate':k/total,'wilson95':wilson(k,total)}

def parse_raw_results(raw):
    """Input shape: {job_name: {'shots': int, 'counts': {six_bit_str: int}}}.
    This is deliberately NOT a generic vendor-output parser: human mapping
    to this exact representation is required before scientific validation.
    """
    if set(raw)!=set(SUITE):
        raise ValueError('expected exactly the frozen 15 job names')
    return {name:_validated_counts(raw[name]['counts'],SUITE[name]['shots'])
            if isinstance(raw[name],dict) and raw[name].get('shots')==SUITE[name]['shots']
            else (_ for _ in ()).throw(ValueError('bad/missing job shots '+name))
            for name in SUITE}

def frozen_protocol():
    return {'research_q':'coherence-preserving physical-gate feasibility of code switching, not paging speedup',
            'backend_status':'NOT_QUOTED_NOT_SUBMITTED',
            'suite':[{'name':n,**meta,'qasm_sha256':hashlib.sha256(qasm(make(n)).encode()).hexdigest()}
                     for n,meta in SUITE.items()],
            'rules':FROZEN_RULES,
            'planned_shots':sum(x['shots'] for x in SUITE.values()),
            'planned_job_count':len(SUITE),
            'readout_semantics':'qasm c[5]...c[0], q0 == rightmost bit',
            'calibration':'must verify native mapping, execution time, same physical qubits and comparable noise; counts alone insufficient',
            'no_claims':['physical multi-tier paging','fault tolerance','quantum computational advantage','novel algorithm','diamond norm from counts']}

def analyze(raw,provenance=None):
    counts=parse_raw_results(raw)
    provenance=provenance or {}
    # Required metadata fields for a top-journal inference, not a prerequisite
    # for viewing a provisional diagnostic result.
    required=('native_layout','execution_timestamps','calibration_reference','native_circuit_hashes')
    provenance_complete=all(provenance.get(v) for v in required)
    stages={};metrics={}
    def rec(name,evt):
        counts_j=counts[name]
        m=event_success(counts_j,evt)
        metrics[name]=m
        return m
    ok0=True
    expected={'M0_ZERO':'000000','M1_ADDR1':'000001','M2_DATA1':'000010'}
    for n,word in expected.items():
        m=rec(n,lambda s,word=word:s==word)
        ok0 &= m['rate']>=FROZEN_RULES['stage0_full_string_success_min']
    stages[0]='PASS' if ok0 else 'FAIL'
    addr={}
    for n in ('CTX_Z','CTX_X','CTX_Y'):
        m=rec(n,lambda s:s.endswith('0'))
        addr[n]=2*m['rate']-1
    ok1=max(addr.values())-min(addr.values())<=FROZEN_RULES['stage1_address_x_max_spread']
    ok1 &= all(metrics[n]['wilson95'][0]>=FROZEN_RULES['stage1_wilson_95_lower_p0_min'] for n in addr)
    stages[1]='PASS' if ok1 else 'FAIL'
    echo=rec('SWITCH_ECHO',lambda s:s.endswith('0'))
    leak=rec('WHICH_TIER_LEAK',lambda s:s.endswith('0'))
    erase=rec('PATH_ERASE',lambda s:s.endswith('0'))
    rec('SWITCH_ONE_BRANCH',lambda s:s.endswith('1'))
    ok2=echo['wilson95'][0]>=.70 and erase['wilson95'][0]>=.70
    ok2 &= abs(leak['rate']-0.5)<=.13 and leak['wilson95'][0]<=.5<=leak['wilson95'][1]
    stages[2]='PASS' if ok2 else 'FAIL'
    for n in ('CODE_B_ZPARITY','CODE_P_XPARITY'):
        m=rec(n,lambda s: (int(s[-2])^int(s[-3])==0 and int(s[-3])^int(s[-4])==0))
    ok3=all(metrics[n]['rate']>=.80 for n in ('CODE_B_ZPARITY','CODE_P_XPARITY'))
    stages[3]='PASS' if ok3 else 'FAIL'
    none=rec('SYN_NOERROR',lambda s:s[-5]=='0' and s[-6]=='0')
    inj=rec('SYN_X_MIDDLE',lambda s:s[-5]=='1' and s[-6]=='1')
    correct=rec('RECOVER_X_MIDDLE',lambda s:s[-5]=='1' and s[-6]=='1' and s[-2]=='0' and s[-3]=='0' and s[-4]=='0')
    ok4=all(m['rate']>=.8 for m in (none,inj,correct))
    stages[4]='PASS' if ok4 else 'FAIL'
    completed_stage=-1
    for stage,decision in stages.items():
        if decision=='PASS':completed_stage=stage
        else:break
    gates={str(k):v for k,v in stages.items()}
    return {'stages':gates,'highest_consecutive_passed_stage':completed_stage,
            'all_count_gates_passed':all(v=='PASS' for v in gates.values()),
            'hardware_provenance_complete':provenance_complete,
            'qpu_claim_state':'PRELIMINARY_DIAGNOSTIC_ONLY' if all(v=='PASS' for v in gates.values()) else 'DIAGNOSTIC_FAIL',
            'publication_gate':'UNRESOLVED' if not provenance_complete else 'UNRESOLVED_METHOD_NOVELTY',
            'address_expectations':addr,'metrics':metrics,
            'remarks':'This tool never resubmits jobs or changes the protocol.'}
