import math
import numpy as np
import pytest
from encoded_paging import (Circuit,make,SUITE,simulate,prob_zero,prob_one,qasm,DATA,logical_bit_code,
    abstract_recovery,partial_trace_pure,trace_distance,check_reference_code_conversion,
    noise_bell_choi,independent_bit_flip_probability,apply,Op,H,logical_bit_code)
from action_bridge import summary,gate_action
from qpu_gate import wilson,parse_raw_results,frozen_protocol,analyze

@pytest.mark.parametrize('name',SUITE)
def test_valid_qasm(name):
    s=qasm(make(name))
    assert s.startswith('OPENQASM 2.0;\ninclude "qelib1.inc";')
    assert s.count('measure q[')==6
    assert 'qreg q[6]' in s
    assert 'creg c[6]' in s

def test_code_b_repetition_bell_reference():
    v=logical_bit_code(1,0,reference=True)
    assert abs(np.vdot(v,v).real-1)<1e-12
    assert abs(np.vdot(v,logical_bit_code(1,0,reference=True)).real-1)<1e-12

def test_unitary_ch_decomposition():
    for control_bit in (0,1):
        for target_bit in (0,1):
            v=np.zeros(64,complex)
            i=control_bit+(target_bit<<1);v[i]=1
            c=Circuit().ch(0,1)
            result=simulate(c,v)
            target=H[:,target_bit] if control_bit else np.eye(2)[:,target_bit]
            expected=np.zeros(64,complex)
            for b in range(2):expected[control_bit+(b<<1)]=target[b]
            assert np.linalg.norm(result-expected)<1e-12

def test_code_spaces_distinct_and_roundtrip():
    v=logical_bit_code(math.sqrt(.3),1j*math.sqrt(.7))
    c=Circuit()
    for q in DATA:c.h(q)
    vp=simulate(c,v)
    assert abs(np.vdot(v,vp))<1 or np.linalg.norm(v-vp)>0.1
    for q in DATA:c.h(q)
    assert np.linalg.norm(simulate(c,v)-v)<1e-12

def test_reference_entanglement_preserved():
    assert check_reference_code_conversion()>1-1e-12

@pytest.mark.parametrize('fault,syndrome',[ (None,(0,0)),(1,(1,0)),(2,(1,1)),(3,(0,1))])
def test_all_single_x_recovered_bell_reference(fault,syndrome):
    v=logical_bit_code(1,0,reference=True)
    w=abstract_recovery(v,fault)
    assert trace_distance(partial_trace_pure(v,[1,2,3,6]),partial_trace_pure(w,[1,2,3,6]))<1e-12
    assert abs(prob_one(w,4)-syndrome[0])<1e-12
    assert abs(prob_one(w,5)-syndrome[1])<1e-12

def test_which_path_leak_and_erase():
    assert abs(prob_zero(simulate(make('SWITCH_ECHO')),0)-1)<1e-12
    assert abs(prob_zero(simulate(make('WHICH_TIER_LEAK')),0)-.5)<1e-12
    assert abs(prob_zero(simulate(make('PATH_ERASE')),0)-1)<1e-12

def test_cross_context_address_no_signalling():
    p=[prob_zero(simulate(make(n)),0) for n in ('CTX_Z','CTX_X','CTX_Y')]
    assert max(p)-min(p)<1e-12

def test_phase_code_z_not_corrected_by_bit_code():
    v=logical_bit_code(1,0,reference=True)
    c=Circuit(n=7).z(1)
    # no syndrome for phase flip, so recovery cannot fix the logical phase
    assert trace_distance(partial_trace_pure(v,[1,2,3,6]),partial_trace_pure(simulate(c,v),[1,2,3,6]))>0.99

@pytest.mark.parametrize('p',[0,.001,.01,.05,.1,.3,.5,1])
def test_noisy_recovered_choi_exact(p):
    empirical,theory=noise_bell_choi(p)
    assert trace_distance(empirical,theory)<1e-11
    assert 0<=independent_bit_flip_probability(p)<=1

def test_syndrome_retained_after_recovery():
    w=simulate(make('RECOVER_X_MIDDLE'))
    assert abs(prob_one(w,4)-1)<1e-12 and abs(prob_one(w,5)-1)<1e-12

def test_stabilizers():
    for n in ('CODE_B_ZPARITY','CODE_P_XPARITY'):
        v=simulate(make(n)); probability=0
        for i,amp in enumerate(v):
            if ((i>>1)&1)==((i>>2)&1)==((i>>3)&1):probability+=abs(amp)**2
        assert abs(probability-1)<1e-12

def test_bridge_never_promotes_code_conversion_to_tier_move():
    s=summary()
    assert not s['physical_admissible_paging_moves']
    for n in s['action_gates']:assert not gate_action(n)

def test_frozen_bit_order_and_shots():
    raw={n:{'shots':rec['shots'],'counts':{'000000':rec['shots']}} for n,rec in SUITE.items()}
    parsed=parse_raw_results(raw)
    assert len(parsed)==len(SUITE)
    raw['CTX_X']['counts']={'00000':256}
    with pytest.raises(ValueError,match='BIT_ORDER'):parse_raw_results(raw)

def test_stage_fail_close_bad_data():
    raw={n:{'shots':rec['shots'],'counts':{'000000':rec['shots']}} for n,rec in SUITE.items()}
    x=analyze(raw)
    assert x['stages']['0']=='FAIL'
    assert not x['all_count_gates_passed']
    assert not x['hardware_provenance_complete']
    assert x['publication_gate']=='UNRESOLVED'

def test_wilson_interval():
    a,b=wilson(0,256)
    assert a==0 and b<.02
    a,b=wilson(256,256)
    assert a>.98 and b<=1

def test_all_shots_frozen():
    f=frozen_protocol()
    assert f['planned_job_count']==len(SUITE)==15
    assert f['planned_shots']==128*3+256*12

from register_migration import (cswap,make7,OPTIONAL_7Q,check_reference_move,fixed_destination_reference,coherent_move,coherent_move_inverse,qasm7)

@pytest.mark.parametrize('ctrl,a,b',[(c,a,b) for c in (0,1) for a in (0,1) for b in (0,1)])
def test_fredkin_matches_swap(ctrl,a,b):
    v=np.zeros(128,complex);v[ctrl+(a<<1)+(b<<4)]=1
    cc=Circuit(n=7)
    cswap(cc,0,1,4)
    got=simulate(cc,v)
    aa,bb=(b,a) if ctrl else (a,b)
    expected=np.zeros(128,complex);expected[ctrl+(aa<<1)+(bb<<4)]=1
    assert np.linalg.norm(got-expected)<1e-12

def test_8qubit_register_move_bell_reference():
    assert check_reference_move()['full_coherent_echo_overlap']>1-1e-11
    assert fixed_destination_reference()>1-1e-11

@pytest.mark.parametrize('name',OPTIONAL_7Q)
def test_optional_7q_qasm_has_fixed_width(name):
    q=qasm7(make7(name))
    assert 'qreg q[7];' in q and q.count('measure q[')==7

def test_optional_7q_coherent_echo_and_parity():
    v=simulate(make7('R7_MOVE_ECHO'))
    assert prob_zero(v,0)>1-1e-10 and prob_zero(v,1)>1-1e-10
    w=simulate(make7('R7_DEST_PHASE_STABILIZER'))
    s=0
    for i,amp in enumerate(w):
        if ((i>>4)&1)==((i>>5)&1)==((i>>6)&1):s+=abs(amp)**2
    assert abs(s-1)<1e-10

def test_gate_analyzer_with_ideal_distribution_is_not_hardware_claim():
    # This is a DETERMINISTIC UNIT MOCK only, not sampled hardware counts.
    from qpu_gate import analyze
    raw={}
    for name,meta in SUITE.items():
        v=simulate(make(name))
        n=meta['shots']
        probs=np.abs(v)**2
        fractional=probs*n
        allocated=np.floor(fractional).astype(int)
        remainder=n-int(allocated.sum())
        for i in np.argsort(-(fractional-allocated))[:remainder]:allocated[i]+=1
        counts={format(i,'06b'):int(c) for i,c in enumerate(allocated) if c}
        raw[name]={'shots':n,'counts':counts}
    val=analyze(raw)
    assert val['all_count_gates_passed']
    assert val['highest_consecutive_passed_stage']==4
    assert val['publication_gate']=='UNRESOLVED'
    assert not val['hardware_provenance_complete']


def test_tampered_checkpoint_is_rejected(tmp_path):
    from run_preflight import run
    root=tmp_path/'checkpoint'
    r=run(root)
    assert r['state']=='FRESH_COMPUTED'
    r2=run(root)
    assert r2['state']=='REUSED_VERIFIED'
    raw=root/'raw_results.json'
    orig=raw.read_bytes()
    raw.write_bytes(orig.replace(b'NOT_TESTED',b'TESTED_NOW',1))
    with pytest.raises(RuntimeError,match='INVALIDATED'):run(root)

def test_tampered_qasm_is_rejected(tmp_path):
    from run_preflight import run
    root=tmp_path/'checkpoint'
    run(root)
    f=root/'qasm/SWITCH_ECHO.qasm'
    f.write_text(f.read_text()+'// tamper\n')
    with pytest.raises(RuntimeError,match='INVALIDATED'):run(root)
