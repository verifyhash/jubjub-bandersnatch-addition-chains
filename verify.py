#!/usr/bin/env python3
"""Zero-dependency verifier for Jubjub, Bandersnatch & BabyJubjub Addition Chains (VerifyHash, https://verifyhash.com)."""
import os, re, random, sys

CHAINS = [
    ('jubjub_fr_inv_250s_41m.acc', 'jubjub_fr_inv_steps.txt', 'Jubjub Fr inv (r-2)', 0xe7db4ea6533afa906673b0101343b00a6682093ccc81082d0970e5ed6f72cb7, 0xe7db4ea6533afa906673b0101343b00a6682093ccc81082d0970e5ed6f72cb5, 250, 41),
    ('jubjub_fr_sqrt_247s_42m.acc', 'jubjub_fr_sqrt_steps.txt', 'Jubjub Fr sqrt (r+1)/4', 0xe7db4ea6533afa906673b0101343b00a6682093ccc81082d0970e5ed6f72cb7, 0x39f6d3a994cebea4199cec0404d0ec0299a0824f3320420b425c397b5bdcb2e, 247, 42),
    ('bandersnatch_fr_inv_251s_42m.acc', 'bandersnatch_fr_inv_steps.txt', 'Bandersnatch Fr inv (r-2)', 0x1cfb69d4ca675f520cce760202687600ff8f87007419047174fd06b52876e7e1, 0x1cfb69d4ca675f520cce760202687600ff8f87007419047174fd06b52876e7df, 251, 42),
    ('bandersnatch_fr_sqrt_245s_40m.acc', 'bandersnatch_fr_sqrt_steps.txt', 'Bandersnatch Fr sqrt (t-1)/2', 0x1cfb69d4ca675f520cce760202687600ff8f87007419047174fd06b52876e7e1, 0x73eda753299d7d483339d80809a1d803fe3e1c01d06411c5d3f41ad4a1db9f, 245, 40),
    ('babyjubjub_fr_inv_246s_45m.acc', 'babyjubjub_fr_inv_steps.txt', 'BabyJubjub Fr inv (r-2)', 0x60c89ce5c263405370a08b6d0302b0bab3eedb83920ee0a677297dc392126f1, 0x60c89ce5c263405370a08b6d0302b0bab3eedb83920ee0a677297dc392126ef, 246, 45),
    ('babyjubjub_fr_sqrt_242s_42m.acc', 'babyjubjub_fr_sqrt_steps.txt', 'BabyJubjub Fr sqrt (t-1)/2', 0x60c89ce5c263405370a08b6d0302b0bab3eedb83920ee0a677297dc392126f1, 0x30644e72e131a029b85045b68181585d59f76dc1c90770533b94bee1c90937, 242, 42),
]

def verify_acc(path, P, E, expS, expM):
    ops = []
    ret_var = None
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('//') or line == 'x = 1': continue
            if line.startswith('return '): ret_var = line.split()[1]; continue
            lhs, rhs = [s.strip() for s in line.split('=')]
            m = re.match(r'double\((\w+)\)', rhs)
            if m: ops.append((lhs, 'dbl', m.group(1), None, 1)); continue
            m = re.match(r'shift\((\w+),\s*(\d+)\)', rhs)
            if m: ops.append((lhs, 'sh', m.group(1), None, int(m.group(2)))); continue
            m = re.match(r'add\(shift\((\w+),\s*(\d+)\),\s*(\w+)\)', rhs)
            if m: ops.append((lhs, 'shadd', m.group(1), m.group(3), int(m.group(2)))); continue
            m = re.match(r'add\((\w+),\s*(\w+)\)', rhs)
            if m: ops.append((lhs, 'add', m.group(1), m.group(2), 0)); continue
            raise ValueError(f'Unparsed: {line}')
    env = {'x': 1}; nS = 0; nM = 0
    for lhs, kind, a, b, s in ops:
        if kind == 'dbl': env[lhs] = env[a] * 2; nS += 1
        elif kind == 'sh': env[lhs] = env[a] << s; nS += s
        elif kind == 'add': env[lhs] = env[a] + env[b]; nM += 1
        elif kind == 'shadd': env[lhs] = (env[a] << s) + env[b]; nS += s; nM += 1
    assert env[ret_var] == E, f'Symbolic mismatch in {path}'
    assert nS == expS and nM == expM, f'Count mismatch in {path}: {nS}S+{nM}M != {expS}S+{expM}M'
    last_use = {}
    for idx, (lhs, kind, a, b, s) in enumerate(ops):
        last_use[a] = idx
        if b: last_use[b] = idx
    last_use[ret_var] = len(ops)
    live = {'x'}; max_live = 1
    for idx, (lhs, kind, a, b, s) in enumerate(ops):
        live.add(lhs)
        if len(live) > max_live: max_live = len(live)
        for v in list(live):
            if last_use.get(v, -1) <= idx: live.remove(v)
    rng = random.Random(20260401)
    for _ in range(100):
        base = rng.randrange(2, P - 1)
        fenv = {'x': base}
        for lhs, kind, a, b, s in ops:
            if kind == 'dbl': fenv[lhs] = (fenv[a] * fenv[a]) % P
            elif kind == 'sh':
                v = fenv[a]
                for _k in range(s): v = (v * v) % P
                fenv[lhs] = v
            elif kind == 'add': fenv[lhs] = (fenv[a] * fenv[b]) % P
            elif kind == 'shadd':
                v = fenv[a]
                for _k in range(s): v = (v * v) % P
                fenv[lhs] = (v * fenv[b]) % P
        assert fenv[ret_var] == pow(base, E, P), f'Modular check failed in {path}'
    return nS, nM, max_live

def verify_steps(path, E, expS, expM):
    vals = [1]; nS = 0; nM = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'): continue
            k, i, j = [int(x) for x in line.split()]
            assert k == len(vals) and 0 <= i < k and 0 <= j < k
            if i == j: nS += 1
            else: nM += 1
            vals.append(vals[i] + vals[j])
    assert vals[-1] == E and nS == expS and nM == expM

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for acc, steps, label, P, E, expS, expM in CHAINS:
        nS, nM, regs = verify_acc(os.path.join(base_dir, acc), P, E, expS, expM)
        verify_steps(os.path.join(base_dir, steps), E, expS, expM)
        print(f'[PASS 100/100] {label:32s}: {nS+nM:3d} ops = {nS:3d}S + {nM:2d}M | 0.80={0.8*nS+nM:6.2f} | 0.92={0.92*nS+nM:6.2f} | regs={regs}')
    print(f'\nALL {len(CHAINS)}/{len(CHAINS)} CHAINS ({len(CHAINS)*100}/{len(CHAINS)*100} modular checks) VERIFIED PASS!')

if __name__ == '__main__':
    main()
