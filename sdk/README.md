# Whitechain verification SDK — private alpha 0.1.0-alpha.1

Independent research prototype, **not official Whitechain / WhiteBIT software**. Node 24 TypeScript (type stripping), Python reference codec, existing Whitechain Rust and WASM decoder. No wallet keys, transaction construction, signing, broadcasts, paid provider, token or external application.

## Audited dependencies (2026-12-26)

| Owner | Pinned commit / path | Reuse |
| --- | --- | --- |
| Whitechain-Verifiable-Infrastructure | ea7f4a7b6d4f3102dbb63ae63705223c954f9ccf · research/verification/wc20-r4 | Original Rust reader, scalar and SIMD WASM, C timing harness; built offline |
| Ethereum-State-Proof-Compression | 32964e1600b2d7500e137b939d75d820406e184b · benchmarks/replay/proof.py | Source-of-truth Keccak/RLP, trie walk, P packet encoder/decoder; blob checked at execution |
| Ethereum-Wallet-Recovery | 740b747e90f591010d1b160da2163d90886a0956 · wallet/recovery.mjs | Source-of-truth fail-closed recovery policy; blob checked before import |
| Ethereum-Light-Wallet-Infrastructure | b55ed7481a25af7149fcc1c10c7b454f26639528 · bnb-integration/sdk.ts | Audited chain-ID and RPC reply guards, read-only allowlist and repeated header design; adapted, not imported because registry is BNB-focused |
| Same integration repo | 53aabca03ae1bfbf23833fb22beed6a59ad7cb9b · bnb-integration/whitechain-cronos/whitechain-live/receipts | Saved mainnet and testnet proof observations; Git blob checked, no new network |

No specialist source or private receipt is duplicated. Existing research IDs and formal results remain unchanged. Permission to distribute the dependencies or share reviewer files externally has not been established.

## Offline build / installation

In authorized local sibling checkouts, obtain the pinned files with Git or an authorized download. Use Node 24, Python 3.12 with PyCryptodome Keccak, Rust 1.86 plus wasm32-unknown-unknown and cached locked crates, and a C compiler. This execution used already-installed tools/cache. Do not automatically download dependencies or start paid jobs. Set these absolute paths **before cd** into this SDK directory. Replace the checkout paths with actual ones (the external repos must be at the pinned revisions or extracted pinned paths).

```sh
export PROOF=/absolute/Ethereum-State-Proof-Compression/benchmarks/replay/proof.py
export RECOVERY=/absolute/Ethereum-Wallet-Recovery/wallet/recovery.mjs
export MAINNET=/absolute/receipt-checkout/bnb-integration/whitechain-cronos/whitechain-live/receipts/mainnet.json
export TESTNET=/absolute/receipt-checkout/bnb-integration/whitechain-cronos/whitechain-live/receipts/testnet-latest-proof.json
R4=/absolute/Whitechain-Verifiable-Infrastructure/research/verification/wc20-r4
# Verify Git blob IDs as listed below; use only trusted local build paths.
(cd "$R4" && cargo build --locked --offline --release &&
 cargo build --locked --offline --release --target wasm32-unknown-unknown &&
 RUSTFLAGS="-C target-feature=+simd128" cargo build --locked --offline --release --target wasm32-unknown-unknown --target-dir target-simd)
cc -O2 "$R4/meter.c" -o /tmp/whitechain-sdk-meter
export RUST_READER="$R4/target/release/reader"
export WASM="$R4/target/wasm32-unknown-unknown/release/wcstream.wasm"
export SIMD="$R4/target-simd/wasm32-unknown-unknown/release/wcstream.wasm"
export WASM_RUNNER="$R4/wasm.mjs"
export METER=/tmp/whitechain-sdk-meter
cd /absolute/Whitechain-Verifiable-Infrastructure/sdk
npm test
npm run example
python3 native_faults.py
python3 bench.py
node sdk-bench.ts
```

The package is private; import directly from the checkout with Node 24. No npm publication, registry installation or frontend. Static TypeScript compiler validation has not run; Node's actual execution and test runner have. Rust and WASM binaries are built from the existing R4 source, not bundled.

## API and trust boundaries

- `createRpc('mainnet'|'testnet', transport).obtain(panel, tag)`: chain IDs 1875 and 1874 from the existing research registry; default tag finalized. Checks numeric block, result addresses and slots during packing, RPC ID/version/result, repeat observed header and chain. Returns **unverified** observation; this is neither proof nor consensus.
- `httpsTransport(explicitHttpsURL)`: opt-in read-only allowlist; no redirects, retries, credentials in URL, transaction methods, or implicit network calls. Bounded request/response and timeout. Tested with mocks only; custom transport is caller responsibility.
- `createSdk({proofPath,...}).pack(expectedRoot,panel,accounts,engine)`: validates each supplied RPC proof path, values, and exact request binding against the **caller-supplied root**, then shares hashed nodes, encodes P and decodes it again. Returns `root-verified` (not independent finality), raw answer bytes and exact hexadecimal quantities. Absence is distinct from zero.
- `decode(expectedRoot,panel,Uint8Array,engine)`: independently validates P packet with an empty cache. Python is always run; selected Rust / WASM / SIMD confirmation is a second strict engine, and outputs must be byte-identical. Unsupported native profile rejects. Isolated subprocess, timeout and output cap; not a hardened untrusted internet service.
- `recovery(network,readTrust,engine)`: loads pinned Ethereum policy. Caller provides independently authenticated finalized header and committed checkpoint with matching chain, block, scheme `whitechain-p-v1`, revision and root. No trust → withheld; failed cache → fetch; stale replies ignored. Caller owns durable storage, authenticated chain selection and persistence. Recovery verifies a fresh full single-account P packet; cross-root delta sync is not enabled here.
- Panel: ordered unique lowercase 20-byte addresses (max 64) and at most 8 distinct nonnegative JS safe-integer slot indices per address; full 256-bit storage keys and missing-account storage slots are not supported in this profile. Input RPC proof size and compressed frame capped, native packets/panels <64 KiB, combined root+panel+frame <=131072. Embedded-child support is limited in R4; Python reference may accept cases native rejects. No broad chain-scale claim.

Minimal example (offline): run `npm run example` with the paths above. To integrate, import `createRpc`, `createSdk` and optionally `httpsTransport` from `index.ts`, supply explicit root and panel, and **do not use a provider root as verified finality**. The example intentionally uses archived fixtures and no new network connections.

## Reproduction record

See [audit and results](AUDIT.md) and the raw evidence files in `evidence/`. Source blob IDs can be confirmed using `git hash-object PATH`. Tested inputs were private, public-RPC archives; evidence contains aggregate metrics and test logs, not receipt copies. No independent L1 consensus or OP Stack covering commitment verified. No live RPC call, no production SDK certification, no independent security audit, no Rust↔Lean implementation refinement, no npm publish.
