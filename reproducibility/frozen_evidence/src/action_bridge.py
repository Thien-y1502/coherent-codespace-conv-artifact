"""Non-oracular bridge between physical gate checks and unified paging action set.

A code-space conversion is NOT a physical relocation between two memory tiers.
This bridge explicitly blocks accidental promotion of circuit correctness into
certified FP/PC/FC memory moves or coherent multimemory access.
"""
from __future__ import annotations
from encoded_paging import one_gate_cost,make

DEMONSTRATED_SUBTASKS={
 'coherent_code_basis_roundtrip':{'status':'IDEAL_CIRCUIT_PASS','circuit':'SWITCH_ECHO','does_not_prove':'moving a page between devices/tiers'},
 'restricted_x_syndrome':{'status':'IDEAL_CIRCUIT_PASS','circuit':'RECOVER_X_MIDDLE','does_not_prove':'general QEC under X,Y,Z, correlated noise'},
 'phase_branch_leakage':{'status':'IDEAL_CIRCUIT_PASS','circuit':'WHICH_TIER_LEAK','does_not_prove':'physical source of which-path noise'},
}
ACTION_GATES={
 'STAY':{'physical_status':'IDENTITY_ASSUMED','physical_tier_move':False},
 'CREATE':{'physical_status':'OWNER_PREPARATION_REQUIRED','physical_tier_move':False},
 'RELEASE':{'physical_status':'OWNER_AUTH_REQUIRED','physical_tier_move':False},
 'SWAP_FF':{'physical_status':'NOT_TESTED_PHYSICAL_TIER_TRANSFER','physical_tier_move':True},
 'SWAP_FP':{'physical_status':'PARTIAL_CODE_CONVERSION_ONLY_NO_TIER_MOVE','physical_tier_move':True},
 'SWAP_FC':{'physical_status':'NOT_TESTED_PHYSICAL_TIER_TRANSFER','physical_tier_move':True},
 'SWAP_PC':{'physical_status':'NOT_TESTED_PHYSICAL_TIER_TRANSFER','physical_tier_move':True},
 'COH_TWO_PAGES':{'physical_status':'NOT_TESTED_MULTI_PAGE_ADDRESS','physical_tier_move':False},
}

def gate_action(action):
    if action not in ACTION_GATES:raise ValueError(action)
    a=ACTION_GATES[action]
    return bool(a['physical_status']=='FULL_PHYSICAL_END_TO_END_CERTIFIED')

def summary():
    assert not any(gate_action(n) for n in ACTION_GATES)
    return {'project':'QPAGE_H1_UNIFIED_ONLINE_PAGING',
       'qpu_algorithm_novelty':'UNRESOLVED','full_physical_migration':'NOT_TESTED',
       'physical_admissible_paging_moves':[],
       'subtasks':DEMONSTRATED_SUBTASKS,
       'action_gates':ACTION_GATES,
       'conclusion':'PHYSICAL_SUBTASK_READY_FOR_OPTIONAL_DIAGNOSTICS; TOP_JOURNAL_ALGORITHM_QPU_NO_GO'}
