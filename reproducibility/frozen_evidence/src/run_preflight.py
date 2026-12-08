"""Deterministic QPAGE-H1 quantum physical-primitive preflight, offline only."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import time
import zipfile
from encoded_paging import (SUITE,get_expectations,make,qasm,noise_bell_choi,
                            independent_bit_flip_probability,trace_distance,check_reference_code_conversion)
from action_bridge import summary
from qpu_gate import frozen_protocol
from register_migration import OPTIONAL_7Q,make7,check_reference_move,fixed_destination_reference

SRC=Path(__file__).resolve().parent
RUN_ID='QPAGE-H1-PHYSICAL-PRIMITIVE-PREFLIGHT-20261020'
NOISE_GRID=(0,0.001,0.005,0.01,0.03,0.05,0.1,0.2,0.3,0.5,1)

def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(data):return hashlib.sha256(data).hexdigest()
def write_atomic(path,raw):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    t=path.parent/('.'+path.name+'.tmp')
    with open(t,'wb') as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,path)
def write_json(path,obj):write_atomic(path,json.dumps(obj,sort_keys=True,indent=2,allow_nan=False).encode()+b'\n')
def write_csv(path,rows):
    import io
    rows=list(rows)
    out=io.StringIO(newline='')
    wr=csv.DictWriter(out,fieldnames=list(rows[0]))
    wr.writeheader();wr.writerows(rows)
    write_atomic(path,out.getvalue().encode())
def source_hash():
    files=sorted(SRC.glob('*.py'))
    return sha(canonical({f.name:sha(f.read_bytes()) for f in files}))

def run(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    config={'run_id':RUN_ID,'source_hash':source_hash(),'noise_grid':list(NOISE_GRID),'shots':{k:v['shots'] for k,v in SUITE.items()},
            'optional_7q_shots':{k:v['shots'] for k,v in OPTIONAL_7Q.items()},'QPU_submit_enabled':False}
    lock=root/'science_lock.json'
    if lock.exists() and json.loads(lock.read_text())!=config:
        raise RuntimeError('INVALIDATED: source/protocol changed; do not silently reuse checkpoint')
    if not lock.exists():write_json(lock,config)
    output=root/'raw_results.json';integrity=root/'raw_results.sha256'
    if output.exists() and integrity.exists():
        raw=output.read_bytes()
        if sha(raw)!=integrity.read_text().strip():raise RuntimeError('INVALIDATED: tampered raw checkpoint')
        data=json.loads(raw)
        if data['science_lock']!=config:raise RuntimeError('INVALIDATED: raw run identity mismatch')
        resume='REUSED_VERIFIED'
    elif output.exists() or integrity.exists():
        raise RuntimeError('INVALIDATED: partial checkpoint; manual review required')
    else:
        expect=get_expectations()
        assert len(expect)==len(SUITE)
        assert check_reference_code_conversion()>1-1e-12
        assert check_reference_move()['full_coherent_echo_overlap']>1-1e-11
        assert fixed_destination_reference()>1-1e-11
        # No independent measurements are simulated or fabricated.
        noise=[]
        for p in NOISE_GRID:
            numeric,theory=noise_bell_choi(p)
            diff=trace_distance(numeric,theory)
            if diff>1e-11:raise AssertionError(('noise-to-Choi mismatch',p,diff))
            noise.append({'physical_independent_X_probability':p,
                          'analytical_logical_X_probability':independent_bit_flip_probability(p),
                          'matrix_check_trace_distance':diff,
                          'provenance':'exact_CPTP_mixture_model_NOT_QPU'})
        data={'science_lock':config,'circuit_ideal_results':expect,'logical_noise_model':noise,
              'optional_register_movement_check':{
              'reference_echo':check_reference_move(),
              'fixed_address_destination_bell_overlap':fixed_destination_reference()},
              'action_gate':summary(),'hardware_gate':'NOT_TESTED',
              'novelty_gate':'UNRESOLVED',
              'physics_scope':'3-qubit bit/phase repetition codes; code-space switch only; no tier physical transport',
              'historical_v6_reused':'NO; unresolved cross-basis discrepancy must remain recorded'}
        raw=json.dumps(data,indent=2,sort_keys=True,allow_nan=False).encode()+b'\n'
        write_atomic(output,raw);write_atomic(integrity,(sha(raw)+'\n').encode())
        resume='FRESH_COMPUTED'
    # regenerate QASM by source, never accept opaque cached QASM
    qasmdir=root/'qasm';qasmdir.mkdir(exist_ok=True)
    frozen=frozen_protocol()
    for name in SUITE:
        content=qasm(make(name)).encode()
        if sha(content)!=next(row['qasm_sha256'] for row in frozen['suite'] if row['name']==name):
            raise AssertionError('QASM source mismatch')
        f=qasmdir/(name+'.qasm')
        if f.exists() and f.read_bytes()!=content:
            raise RuntimeError('INVALIDATED: existing QASM differs')
        write_atomic(f,content)
    optional_rows=[]
    for name,meta in OPTIONAL_7Q.items():
        content=qasm(make7(name)).encode()
        f=qasmdir/(name+'.qasm')
        if f.exists() and f.read_bytes()!=content:
            raise RuntimeError('INVALIDATED: optional 7q QASM differs')
        write_atomic(f,content)
        optional_rows.append({'name':name,'shots':meta['shots'],'stage':5,
            'qasm_sha256':sha(content),'n_qubits':7,
            'status':'OPTIONAL_QUOTE_ONLY_UNTIL_NATIVE_ACCEPTANCE'})
    frozen['optional_7q_diagnostic_not_authorized']=optional_rows
    frozen['optional_7q_shots']=sum(x['shots'] for x in optional_rows)
    frozen['total_if_optional_authorized']=frozen['planned_shots']+frozen['optional_7q_shots']
    write_json(root/'hardware_frozen_protocol.json',frozen)
    write_json(root/'resource_and_claim_gate.json',data['action_gate'])
    write_csv(root/'ideal_circuit_observations.csv',[
        {'circuit':name,'stage':rec['stage'],'shots_planned_not_run':rec['shots'],
         'ideal_p0_address_measured':rec['address_measured_zero_probability'],
         'ideal_p0_logical_measured':rec['logical_measured_zero_probability'],
         'ideal_s0_one':rec['syndrome_s0_one_probability'],
         'ideal_s1_one':rec['syndrome_s1_one_probability'],
         'estimated_CZ_before_routing':rec['resources']['estimated_CZ_before_routing'],
         'logical_CCX':rec['resources']['logical_CCX'],'status':'EXACT_STATEVECTOR_NOT_QPU'}
         for name,rec in data['circuit_ideal_results'].items()])
    write_csv(root/'analytical_x_noise.csv',data['logical_noise_model'])
    write_json(root/'execution.json',{'python':sys.version,'platform':platform.platform(),
            'numpy_version':__import__('numpy').__version__,'run_state':resume,
            'sdk_connected':False,'qpu_jobs_submitted':0,'spark_used_here':0,
            'method_state':'MODEL_AND_CIRCUIT_QA_ONLY'})
    file_hashes={str(f.relative_to(root)):sha(f.read_bytes()) for f in sorted(root.rglob('*')) if f.is_file() and f.name not in ('file_hashes.json','results.zip')}
    write_json(root/'file_hashes.json',file_hashes)
    target=root/'results.zip'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for f in sorted(root.rglob('*')):
            if f.is_file() and f not in (target,):z.write(f,str(f.relative_to(root)))
    with zipfile.ZipFile(target) as z:
        if z.testzip() is not None:raise AssertionError('CRC fail')
    result={'state':resume,'circuit_count':len(SUITE),'optional_7q_count':len(OPTIONAL_7Q),
            'planned_shots':frozen['planned_shots'],'optional_shots':frozen['optional_7q_shots'],
            'offline_noise_grid':len(NOISE_GRID),'result_zip':str(target),
            'qpu_execution':'NOT_TESTED','paying_job_count':0,
            'action_status':data['action_gate']['conclusion']}
    print(json.dumps(result,indent=2));return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True)
    args=ap.parse_args();run(args.out)
if __name__=='__main__':main()
