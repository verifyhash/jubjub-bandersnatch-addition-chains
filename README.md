# Embedded ZK Curves (`Jubjub`, `Bandersnatch`, `BabyJubjub`) — Constant-Time Scalar Field Addition Chains

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25050189.svg)](https://doi.org/10.5281/zenodo.25050189)

Author: **VerifyHash** (<https://verifyhash.com>)  
Date: 2026

Verified, constant-time addition chains for scalar-field (`Fr`) inversion and square root across the three flagship SNARK-friendly embedded twisted Edwards curves:
- **Jubjub** (**Zcash Sapling**, `zkcrypto/jubjub`) — base field is `BLS12-381 Fr`
- **Bandersnatch** (**Ethereum Verkle Trees / EIP-6800**, `arkworks`, `gnark-crypto`) — base field is `BLS12-381 Fr`
- **BabyJubjub** (**EIP-2494**, Circom `circomlib`) — base field is `BN254 Fr`

*(Note: Optimized base-field chains for `BLS12-381 Fr` and `BN254 Fr` are published in [`verifyhash/bls12-381-addition-chains`](https://github.com/verifyhash/bls12-381-addition-chains) and [`verifyhash/bn254-addition-chains`](https://github.com/verifyhash/bn254-addition-chains).)*

## Summary & Comparison vs Live Production Code

Jubjub baselines are counted from [`zkcrypto/jubjub` `src/fr.rs`](https://github.com/zkcrypto/jubjub/blob/0cabeca668d89f9e8edbb3cbccdefeffdf21f651/src/fr.rs) (commit `0cabeca`): `Fr::invert` is a fixed addition chain (`302 = 248S + 54M`), and `Fr::sqrt` calls the generic square-and-multiply `pow_vartime` with `(r + 1)/4` (`256S + 115M`). For Bandersnatch and BabyJubjub, which have no fixed chain in these libraries, the baseline is [`mmcloughlin/addchain`](https://github.com/mmcloughlin/addchain) v0.4.0 run on the same exponent (plain binary exponentiation in brackets).

| Operation | Chain File | **Ops (`S + M`)** | `0.80S+M` | `0.92S+M` | Regs | Upstream Baseline | Margin |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| Jubjub Fr inv (r-2) | `jubjub_fr_inv_250s_41m.acc` | **`291` (`250S + 41M`)** | `241.00` | `271.00` | 11 | zkcrypto/jubjub `302` (`248S+54M`) | **`-11` ops (`+2S`, `-13M`, `-11.40M` @ 0.80)** |
| Jubjub Fr sqrt (r+1)/4 | `jubjub_fr_sqrt_247s_42m.acc` | **`289` (`247S + 42M`)** | `239.60` | `269.24` | 11 | zkcrypto/jubjub `371` (`256S+115M`, pow_vartime) | **`-82` ops (`-9S`, `-73M`)** |
| Bandersnatch Fr inv (r-2) | `bandersnatch_fr_inv_251s_42m.acc` | **`293` (`251S + 42M`)** | `242.80` | `272.92` | 10 | addchain `302` (`248S+54M`) · binary `376` | `-9` vs addchain (`+3S, -12M`) |
| Bandersnatch Fr sqrt (t-1)/2 | `bandersnatch_fr_sqrt_245s_40m.acc` | **`285` (`245S + 40M`)** | `236.00` | `265.40` | 11 | addchain `296` (`241S+55M`) · binary `365` | `-11` vs addchain (`+4S, -15M`) |
| BabyJubjub Fr inv (r-2) | `babyjubjub_fr_inv_246s_45m.acc` | **`291` (`246S + 45M`)** | `241.80` | `271.32` | 13 | addchain `301` (`245S+56M`) · binary `366` | `-10` vs addchain (`+1S, -11M`) |
| BabyJubjub Fr sqrt (t-1)/2 | `babyjubjub_fr_sqrt_242s_42m.acc` | **`284` (`242S + 42M`)** | `235.60` | `264.64` | 13 | addchain `295` (`240S+55M`) · binary `357` | `-11` vs addchain (`+2S, -13M`) |

None of these chains is proved optimal.

## Scalar Field Orders

```text
Jubjub Fr       (252-bit): 0x0e7db4ea6533afa906673b0101343b00a6682093ccc81082d0970e5ed6f72cb7
Bandersnatch Fr (253-bit): 13108968793781547619861935127046491459309155893440570251786403306729687672801
BabyJubjub Fr   (251-bit): 2736030358979909402780800718157159386076813972158567259200215660948447373041
```

## Quick Verification

```bash
python3 verify.py
```

Checks all 6 `.acc` schedules and explicit `_steps.txt` chains from `{1}`, exact `(S, M)` counts, peak live registers, and 100 random modular exponentiations per chain (`600/600` total) with zero external dependencies.

## Cite

VerifyHash (2026). *Jubjub, Bandersnatch and BabyJubjub: constant-time addition chains for scalar-field inversion and square root.* Zenodo. <https://doi.org/10.5281/zenodo.25050189>

## License

MIT License — free for use in cryptographic libraries with attribution.
