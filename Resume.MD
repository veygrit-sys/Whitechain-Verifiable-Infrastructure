# Resume a payment after a crash

**If the process stops before the customer sees a receipt, will retrying charge them twice?** Run the repository's [SQLite payment code](benchmarks/restart.py) at three interruption points and inspect the recovered ledger.

[日本語の手順](#日本語の手順) · [SDK example](#try-the-whitechain-sdk-offline) · [Research results](research/restart.md)

## Run locally

Use a checkout of this private repository or extract **Code → Download ZIP**. Open a terminal in the folder containing this file. The demo uses Python 3.12 with the standard `sqlite3` module. No package install, RPC endpoint, wallet, API key or funds are required.

```sh
python3 benchmarks/resume_demo.py
```

On Windows with the Python launcher, use `py -3.12 benchmarks/resume_demo.py`.

```text
Offline SQLite demo | initial 10 | A pays 4 | synthetic units
stop     recovered  resend    final  payments
record          10  accepted      6         1
debit           10  accepted      6         1
commit           6  retry         6         1
PASS | A charged once | conflict and insufficient funds rejected
```

Each row starts a fresh temporary database with **10 units**. A child process handles request A for **4 units** and deliberately exits with code 73. The parent reopens the database, resends A and checks the ledger again after a second reopen.

| Child stops immediately after | What persists | Why the retry is safe in this test |
|---|---|---|
| Inserting A | No payment | The transaction was still open. |
| Debiting 4 | No payment | The record and debit roll back together. |
| Committing, before responding | A and a balance of 6 | A is already recorded, so the retry leaves the balance alone. |

The demo also checks that changing A to 5 returns `conflict` and requesting 7 with a balance of 6 returns `insufficient`. Neither changes the ledger. Temporary databases are removed on normal completion.

### Reproduce just the lost response

```sh
python3 benchmarks/resume_demo.py --stop commit --json
```

Look for `"resend": "retry"`, `"final": 6` and `"payments": 1`. Substitute `record` or `debit` for a pre-commit interruption. The script exits nonzero on a failed check.

### Run the broader regression test

```sh
python3 benchmarks/restart.py
```

The original test reports 3 child exits, 1,024 sequences and 5,120 steps. The SQLite version varies. Use a local writable temporary folder that supports SQLite WAL and permits child processes. If Python reports `Assertions required`, unset `PYTHONOPTIMIZE` and run without `-O`.

## Try the Whitechain SDK offline

With Node.js 24, run this separate [SDK example](sdk/resume.ts). It uses the repository's [createRpc](sdk/index.ts) with an in-memory transport. No npm install is needed.

```sh
node sdk/resume.ts
```

```text
PASS | mock testnet 1874 | restarted: unverified | wrong chain and changed block rejected
PASS | mock mainnet 1875 | restarted: unverified | wrong chain and changed block rejected
```

The example starts a fresh read after a simulated interruption. It checks both network configurations, rejects a wrong chain ID and rejects a changed block. **Unverified is the expected result.** The mock does not supply a valid state proof. For proof verification with pinned external dependencies, follow the [full SDK setup](sdk/README.md).

## Continuous verification

See the [eight-workstream improvement plan](research/continuous-improvement.md) and [current status ledger](research/continuous-improvement.tsv). The existing hourly research checks this demo's reproducibility, prerequisites and expected output; only verified changes update these instructions. An offline mock or a passing finite regression is not a finality or production readiness result.

## Scope

These are two independent local checks. The SQLite test covers abrupt process exit for sequential requests against a single-asset database. The SDK test covers observation handling. Neither sends a transaction, establishes L1 finality, tests a power failure or guarantees exactly-once settlement across external systems.

## 日本語の手順

リポジトリを取得またはZIPで展開し、このファイルと同じ階層で次のコマンドを実行します。Python 3.12の標準機能だけで試せます。

```sh
python3 benchmarks/resume_demo.py
```

初期残高10から4を支払う途中で子プロセスを停止し、同じ依頼を再送します。記録直後と減算直後は未確定なので、復旧後に初めて受理されます。確定直後に応答だけが失われた場合は、再送として扱われます。**3行すべてで最終残高6、決済記録1件、最後にPASS** と表示されれば成功です。

Node.js 24 がある場合は `node sdk/resume.ts` でSDKの模擬通信も試せます。実際のWhitechainへの接続や送金は行いません。表示される `unverified` は、取得した情報の証明が未検証という意味です。
