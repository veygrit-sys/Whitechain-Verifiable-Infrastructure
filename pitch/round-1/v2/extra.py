# Bilingual added slides. Executed in the shared generator namespace.
def panel_rows(title,sub,items,foot,source,section=None):
 page(section or loc('Technical appendix','技術補足'),title,sub,source)
 n=len(items); h=235/n
 for i,(a,b) in enumerate(items):
  y=185+i*h
  rect(46,y,868,h-5,PAPER if i%2==0 else WHITE)
  rect(46,y,4,h-5,GREEN)
  tx(60,y+7,218,a,16,INK,True,maxh=h-8)
  tx(290,y+7,609,b,14,MUTED,maxh=h-8)
 note(foot)
def twin(title,sub,a,b,foot,source,section=None):
 page(section or loc('Technical appendix','技術補足'),title,sub,source)
 for i,(head,body) in enumerate([a,b]):
  x=46+i*440
  rect(x,185,428,240,PAPER)
  rect(x,185,428,5,GREEN)
  tx(x+15,201,398,head,20,INK,True,maxh=52)
  tx(x+15,260,398,body,15,MUTED,maxh=155)
 note(foot)
def proposed():return loc('Proposal assumptions · Notion Round 1 · not measured','Notion第1回・提案上の前提（未実測）')
def extra_main():
 # 18: strategic fit
 panel_rows(loc('A Whitechain pilot has a specific purpose','Whitechain固有の実証を優先'),loc('Proposed priorities for technical discussion; no official roadmap or partner commitment claimed.','技術協議に向けた提案。公式ロードマップ・提携確約とは区別。'),[
 (loc('OP Stack transition','OP Stack移行'),loc('Bind state proofs to authenticated L1/L2 commitments and document bridge and migration boundaries.','状態証明を認証済L1/L2コミットメントに結び、ブリッジ・移行の境界を文書化。')),
 (loc('WhiteBIT ecosystem','WhiteBITエコシステム'),loc('Evaluate read-only WBT reconciliation and wallet evidence. No transfers or access to exchange systems.','WBT照合・ウォレット証拠を読取専用で評価。送金や取引所内部への接続は行わない。')),
 (loc('Competitive position','技術競争力'),loc('Offer a chain-specific reproducible kit. Compare equivalent EVM baselines before claiming superiority.','チェーン専用再現キットを提示。同条件のEVM基準と比較し、優位性を検証する。')),
 (loc('Why now','今取り組む理由'),loc('The alpha and R5 evidence can be reviewed immediately; agree a held-out pilot before broad integration.','alphaとR5は現時点で審査可能。広範導入前に未使用データの実証を合意。'))],loc('No comparative market ranking, confirmed adoption or official endorsement.','市場順位・確定導入・公式支持は主張しない。'),src('README.md · sdk/AUDIT.md'),loc('Main proposal','本編'))
 # 19: cost
 page(loc('Main proposal / economics','本編 / 経済性'),loc('Translate packet savings into a cost model','パケット削減を費用モデルへ'),loc('Illustrative monthly scenario: 1M eligible active-case pairs; $0.10 per GB assumed.','月間100万件の変動群相当ペア、1 GB当たり$0.10と仮定した例。'),src(R5+'active.log')+loc(' · illustrative rates',' · 仮定単価'))
 full=3462738/780;delta=687000/780
 bars(46,190,868,[(loc('Full P payload','全量P容量'),full/1000,SLATE),(loc('Delta P payload','差分P容量'),delta/1000,TEAL)],5,' GB',65,240)
 tx(46,333,868,loc(f'Illustrative bytes saved: {(full-delta)/1000:.2f} GB/month; transfer charge difference ≈ $0.36/month.',f'参考削減量：月{(full-delta)/1000:.2f} GB、転送料差は約$0.36/月。'),19,TEAL,True,maxh=60)
 tx(46,400,868,loc('Compute, request charges, cache maintenance and integration labor may dominate. Get partner tariffs and traffic before forecasting ROI.','計算・リクエスト料金、キャッシュ維持、導入工数の影響も大きい。ROI算定前に実料金・利用量を確認。'),14,MUTED,maxh=45)
 note(loc('P bytes only; preloaded cache. No measured cost, revenue or customer traffic claim.','P容量のみ、事前キャッシュあり。実費・売上・顧客利用量の実績ではない。'))
 # 20: implementation support
 twin(loc('Reduce integration work through one SDK','共通SDKで導入負担を減らす'),loc('A pilot measures developer time against the same integration acceptance criteria.','同じ導入受入基準で開発者工数を比較する実証案。'),(loc('Existing integration pattern','既存の個別実装'),loc('Teams must independently integrate RPC, root selection, proof codecs, recovery, failure handling and tests.\n\nBaseline: record actual hours for each work item.','RPC、ルート選択、証明codec、復帰、異常処理、試験を個別統合。\n\n基準：各作業の実工数を記録。')),(loc('Proposed SDK pilot','SDK導入の実証案'),loc('Use versioned APIs, fixtures, examples and typed errors.\n\nIllustrative scenario only: 40 hours vs 24 hours would save 16 hours (40%).','版管理API、fixture、サンプル、型付きエラーを活用。\n\n仮定例：40時間から24時間なら16時間（40%）削減。')),loc('No measured integration-time savings. Agree roles and timed acceptance tasks before the pilot.','導入時間の削減は未実測。実証前に担当・計測作業・受入基準を合意。'),proposed(),loc('Main proposal / adoption','本編 / 導入'))

def extra_tech():
 # 21
 panel_rows(loc('SDK capability and baseline comparison','SDK機能と既存基準の比較'),loc('Feature scope based on audited local code; external maintained SDK coverage is not yet benchmarked.','監査済ローカル実装に基づく機能範囲。外部SDKの機能・性能比較は未完了。'),[
 (loc('Python reference','Python基準'),loc('P packet encoder / decoder, supplied-root validation; existing source of truth.','Pパケット符号化・復号、指定ルート検証。既存の基準実装。')),
 (loc('R4 / R5 Rust','R4 / R5 Rust'),loc('Native decoder; R5 retains immutable-node digests. Limited native input profile.','native復号器。R5は不変ノードのダイジェストを保持。入力プロファイルに制限。')),
 (loc('Scalar / SIMD WASM','Scalar / SIMD WASM'),loc('Compiled and tested under Node; startup dominates small jobs. Browser/mobile untested.','Nodeでビルド・試験済。小規模処理は起動が支配的。ブラウザ・端末未試験。')),
 (loc('TypeScript alpha','TypeScript alpha'),loc('Read-only RPC wrapper, pack/decode and recovery. Runtime tests pass; type checking and persistent worker pending.','読取専用RPC、pack/decode、復帰。実行試験済。静的型検査・常駐化は未完了。'))],loc('Use a maintained native competitor and identical security contract in the next comparison.','次回は保守中のnative競合実装と同じ安全性契約で比較。'),src('sdk/AUDIT.md · '+R5+'README.md'))
 #22
 page(loc('Technical appendix','技術補足'),loc('Measured median and maximum latency','遅延の中央値と観測最大値を比較'),loc('R5 active ×10: seven fresh-process observations per engine; ms, includes startup and I/O.','R5変動×10：エンジン別7回の新規プロセス計測。ms、起動・I/O込み。'),src(R5+'active.jsonl'))
 obj=json.loads((D/'r5-active.jsonl').read_text().splitlines()[1]); samples=obj['samples']
 for i,(eng,lab) in enumerate([('python','Python'),('rust','Rust R4'),('fast','Rust R5'),('fw','WASM scalar'),('fs','WASM SIMD')]):
  vv=sorted(x[0] for x in samples[eng]);y=184+i*43
  tx(46,y,150,lab,14,INK,True);rect(200,y+7,500,16,PAPER)
  rect(200,y+7,500*statistics.median(vv)/max(100,max(vv)),16,TEAL if eng=='fast' else SLATE)
  tx(715,y,198,f'{statistics.median(vv):.2f} / {max(vv):.2f} ms',13,INK,True)
 tx(46,405,868,loc('Labels: median / observed maximum. With n=7, nearest-rank p95 and p99 both equal the maximum.','表示：中央値 / 観測最大値。n=7のnearest-rank p95・p99はともに最大値。'),15,INK,True,maxh=41)
 note(loc('No stable tail claim. Pre-register ≥1000 timed samples per condition for p95/p99.','安定した裾遅延は未実証。p95/p99は条件別1,000回以上の計測を事前登録する。'))
 #23
 page(loc('Technical appendix','技術補足'),loc('Keep benchmark conditions separate','性能比較は条件を分けて提示'),loc('R5 median decoder elapsed time (ms); quiet and active use different corpus sizes.','R5復号経過時間中央値（ms）。静穏・変動群のデータ数は異なる。'),src(R5+'bench.jsonl · active.jsonl'))
 for idx,(co,rep) in enumerate([('quiet',1),('quiet',10),('active',1),('active',10)]):
  ar=[x for x in raw if x['cohort']==co and x['repeat']==rep]
  py,old,new=[next(x['ms'] for x in ar if x['engine']==e) for e in ['python','rust','fast']]
  y=185+idx*58
  tx(46,y,178,f'{co} ×{rep}',14,INK,True);rect(230,y+3,480*py/90,9,SLATE);rect(230,y+16,480*old/90,9,MID);rect(230,y+29,480*new/90,9,TEAL)
  tx(730,y,184,f'{py:.2f} / {old:.2f} / {new:.2f}',12,INK,True)
 tx(46,420,868,loc('Order: Python / optimized Rust R4 / Rust R5. R5 gains vary by input and repeat.','順序：Python / 最適化Rust R4 / Rust R5。R5の改善倍率は入力と反復に依存。'),13,MUTED)
 note(loc('Do not mix these medians with the earlier two-root alpha ×100 benchmark.','従来alphaの2ルート×100計測とは混在させない。'))
 #24
 page(loc('Technical appendix','技術補足'),loc('Scale tests distinguish replay from live data','規模試験はリプレイと実データを分離'),loc('R5 deterministic 1M logical requests, 140 immutable keys, uniform workload.','R5の決定的100万論理要求、140固定キー、一様負荷。'),src(R5+'replay.log · README.md'))
 bars(46,192,868,[(loc('Capacity 1','容量1'),992816,SLATE),(loc('Capacity 16','容量16'),885043,SLATE),(loc('Capacity 140','容量140'),140,TEAL)],1000000,'',62,220)
 tx(46,397,868,loc('Misses decrease only because all 140 historical keys fit. Measure variable working sets and cold starts separately.','140の履歴キーが全て収まるためミスが減少。変動する作業集合・冷起動は別に測定する。'),15,INK,True,maxh=42)
 note(loc('Logical cache simulation only. No live RPC load, mobile throughput or rate-limit claim.','論理キャッシュのシミュレーションのみ。実RPC負荷・端末性能・制限緩和の実績ではない。'))
 #25
 twin(loc('Test real mobile constraints before deployment','実端末の制約は導入前に検証'),loc('Proposed low-end device matrix. No actual phone validation recorded.','低性能端末の試験計画。実端末の検証記録はない。'),(loc('Device and network','端末と通信'),loc('Android low-memory reference device; desktop control; browser WASM.\n\nCold start, offline/reconnect, packet loss, throttled bandwidth and battery measurement.','低メモリAndroid基準端末、PC対照、ブラウザWASM。\n\n冷起動、オフライン復帰、パケット損失、低帯域、電池測定。')),(loc('Acceptance evidence','受入証拠'),loc('Exact output equality, no stale acceptance, p50/p95/p99, peak RSS, JS heap, bytes and energy.\n\nUse emulation for screening, then repeat on physical devices.','出力一致、古い応答拒否、p50/p95/p99、RSS、JSヒープ、通信量、電力。\n\n模擬環境で予備試験後、実端末で再測定。')),loc('Device performance depends on hardware and runtime; no claimed 20× mobile speedup.','端末性能はハード・実行系に依存。端末20倍速は未実証。'),proposed())
 #26
 panel_rows(loc('Cryptographic validity has a trust boundary','暗号検証と確定性の信頼境界'),loc('A valid Merkle proof binds data to a root. It does not authenticate the source of that root.','有効なMerkle証明はデータをルートに結び付けるが、ルートの由来は別途認証が必要。'),[
 (loc('RPC observation','RPC観測'),loc('Chain ID, explicit block and repeat header check; provider response is unverified.','chain ID、指定ブロック、再取得ヘッダー確認。提供元応答は未認証。')),
 (loc('Proof verification','証明検証'),loc('Caller root, canonical panel, immutable cached node and expected pointer checks.','呼出側ルート、正規化パネル、不変キャッシュノード、期待ポインタを検査。')),
 (loc('External trust','外部信頼'),loc('Require authenticated finalized header and committed checkpoint. Withhold if missing.','認証済確定ヘッダーとコミット済チェックポイントが必要。なければ保留。')),
 (loc('Application action','アプリ側判断'),loc('Persist chain/revision/root, reject stale responses, do not sign or broadcast.','chain・revision・rootを永続化し、古い応答を拒否。署名・送信なし。'))],loc('Independent L1 authentication, durable storage, parser refinement and external audit remain open.','独立L1認証、永続化、パーサー対応証明、外部監査は未完了。'),src('sdk/README.md · '+R5+'README.md'))
 #27
 panel_rows(loc('Formal results are scoped to four invariants','形式証明は4つの性質を対象'),loc('R5 five declarations; R6 adds 12 declarations and ten finite receipt checks, not implementation proof.','R5宣言5件。R6は宣言12件と有限手数料照合10件。実装全体証明ではない。'),[
 ('refreshValid',loc('Updating or retaining a valid immutable node preserves digest validity.','不変ノードの更新・保持によりダイジェスト妥当性を維持。')),
 ('refine',loc('Cached and recomputed decisions agree on arbitrary finite single-node histories, under initial validity.','初期妥当性の下、任意有限の単一ノード履歴でキャッシュ判断と再計算が一致。')),
 ('charge / receipts',loc('Natural-number fee decomposition and all 20 projected receipt totals checked.','自然数の手数料分解と投影済み20件の合計を照合。')),
 ('recover',loc('Fallback equals the target if the supplied full packet and optional delta satisfy equality hypotheses.','全量と任意差分が一致仮定を満たす場合、復帰結果は対象に一致。'))],loc('No new mathematical novelty claim. Full Rust/Lean refinement and parsing are outside the proof.','学術的新規性は未確定。Rust/Lean全体対応、パース処理は証明範囲外。'),src6('Batch.lean · Scope.lean · Instances.lean'))
 #28
 page(loc('Technical appendix / research ledger','技術補足 / 研究台帳'),loc('600 research tasks remain a tracked agenda','600研究課題は追跡可能な研究計画'),loc('R6 links 68 tasks; R5 linked 86. No blanket promotion or addition.','R6で68件、R5で86件を関連付け。一括昇格・単純加算なし。'),src6('coverage.tsv · README.md'))
 kpi(46,187,278,'600',loc('Research tasks','研究課題'),loc('Candidates, not solved count','候補数・解決数ではない'))
 kpi(341,187,278,'68',loc('R6 topic links','R6関連付け行'),loc('Not unique solved tasks','個別解決数ではない'))
 kpi(636,187,278,'0',loc('Blanket promotions','一括昇格'),loc('No double counting','重複加算なし'))
 tx(46,355,868,loc('Review each ID for equivalence, sources, counterexamples, named theorem, implementation test and stored output before promotion.','各IDの同値性・原著・反例・定理・実装試験・保存出力を確認してから解決へ昇格。'),17,INK,True,maxh=77)
 note(loc('The 600 total must not be used as a count of original results or completed proofs.','600件を独自成果数・完全証明数として扱わない。'))
 #29
 panel_rows(loc('Reuse prior work and isolate novelty','既存研究を再利用し独自性を分離'),loc('Source reuse is documented by pinned blobs rather than broad originality claims.','広範な独自性主張ではなく固定blobで再利用を記録。'),[
 ('Ethereum',loc('Keccak/RLP, trie codec and recovery policy reused from pinned sources.','固定版Keccak/RLP、trie codec、復帰方針を再利用。')),
 ('BNB Chain',loc('Read-only RPC ID/chain guards adapted from the integration SDK; no compatibility assumption.','統合SDKの読取専用RPC ID・chainガードを応用。互換性を仮定しない。')),
 ('Whitechain R5',loc('Historical same-network P delta and immutable digest cache evaluated on two fixed cohorts.','同一チェーン履歴P差分・不変ダイジェストキャッシュを固定2群で評価。')),
 (loc('Novelty review','新規性審査'),loc('Compare against EIP-1186 proof semantics, shared trie multiproofs, memoization and OP Stack specifications; no priority claim yet.','EIP-1186、共有trie多重証明、メモ化、OP Stack仕様と原著照合。優先権主張は未確定。'))],loc('Separate reuse, empirical improvement and novel theorem before any paper or public claim.','再利用・実測改善・新規定理を分離して論文・公開資料に反映。'),src('sdk/AUDIT.md · '+R5+'README.md'))
 #30
 page(loc('Technical appendix / validation','技術補足 / 拡張実証'),loc('R6 expands evidence; trust remains bounded','R6で実証拡大、信頼境界は維持'),loc('Same-cohort earlier-to-later P packets, complete source cache; no cross-cohort pairs.','同一群の過去→将来Pパケット、送信元キャッシュ取得済。群間ペアなし。'),src6('README.md · audit.log'))
 bars(46,184,868,[(loc('Wide / 101,025 pairs','広域 / 101,025ペア'),98.23,TEAL),(loc('Mixed / 1,225 pairs','混合 / 1,225ペア'),85.56,GREEN)],100,'%',64,245)
 tx(46,332,868,loc('10,000 blocks · 11,100 paths · 102,250 pairs · 1,000 paid receipts · 100 older outputs','1万ブロック · 11,100経路 · 102,250ペア · 有料取引1,000件 · 旧出力100件'),18,INK,True,maxh=62)
 tx(46,397,868,loc('47,934? See exact changed answers: 49,734. WBT-specific count and independent finality unverified.','状態変化ペア49,734件。WBT固有の件数と独立確定性は未検証。').replace('47,934? See exact changed answers: ','Changed answers: '),14,MUTED,maxh=43)
 note(loc('Separate historical receipts/outputs; P bytes exclude acquisition, panel, RPC overhead and retries.','旧取引・出力は別群。P容量は初回取得・パネル・RPC付加量・再試行を除く。'))
 #31
 panel_rows(loc('Risk and rejection matrix','リスクと異常時の対応'),loc('Finite rejection tests are evidence of tested behavior, not a production security certification.','有限の拒否試験は対象挙動の証拠。製品セキュリティ認証ではない。'),[
 (loc('Invalid proof / parser','不正証明・パーサー'),loc('12 direct native/WASM controls reject; add fuzzing, bounded typed errors and inline-node coverage.','native/WASM異常系12件を拒否。fuzz、型付きエラー、inline node対応を追加。')),
 (loc('Cache loss / stale root','キャッシュ喪失・旧ルート'),loc('R5 preloaded recovery: 2,500 per condition. Add persisted restart, adversarial transport and stale revision tests.','事前取得R5復帰は条件別2,500件。永続再起動、敵対的通信、旧revision検査を追加。')),
 (loc('Finality / reorg','確定性・再編成'),loc('No independent finality. Authenticate commitments and fail closed if changed or missing.','独立確定性未達。コミットメント認証、変化・欠落時は安全側に停止。')),
 (loc('Capacity / data rights','運用容量・データ権利'),loc('Solo-led, review resources and third-party license permission need agreement before release.','単独主導。公開前にレビュアー・第三者ライセンス許諾を合意。'))],loc('Retain failed tests and risks in the release notes; never hide a failed milestone.','失敗試験・リスクをリリースノートに残し、未達を隠さない。'),src('sdk/AUDIT.md · '+R5+'README.md'))
 #32
 page(loc('Technical appendix / reproduction','技術補足 / 再現性'),loc('Reviewers can reproduce the alpha offline','審査者はalphaをオフライン再現可能'),loc('Actual archived example output from SDK audit; authorized pinned dependencies are required.','SDK監査の実際の保存出力。許可済み固定依存関係が必要。'),src('sdk/README.md · sdk/evidence/example.log'))
 rect(46,185,426,238,NAVY)
 tx(60,198,397,loc('Executed offline example','実行済オフライン例'),17,MINT,True)
 tx(60,236,397,'npm test\nnpm run example\n\nstatus: root-verified\naccounts: 4\npacketBytes: 8346\npanelBytes: 204',15,WHITE,maxh=179)
 tx(494,191,418,loc('Reproduce R5','R5の再現'),19,INK,True)
 tx(494,226,416,loc('Pin SDK and research commit. Set PROOF and RECOVERY paths, build cached Rust/WASM and run reproduce.sh.','SDK・研究コミットを固定。PROOF・RECOVERYの絶対パスを設定、Rust/WASMをビルドしreproduce.shを実行。'),14,MUTED,maxh=75)
 tx(494,315,416,loc('API excerpt from example.ts:','example.tsのAPI抜粋：'),13,TEAL,True)
 tx(494,340,416,"const sdk = createSdk(config);\nconst read = sdk.pack(\n  observation.block.stateRoot, observation.panel,\n  observation.accounts, 'rust');",12,INK,maxh=72)
 note(loc('Combined reproduction wrapper was syntax checked; stages executed separately. No external reviewer run recorded.','再現統合スクリプトは構文検査、個別工程は実行済。外部審査者の実行記録はない。'))

def extra_budget():
 #34
 page(loc('Funding appendix','予算補足'),loc('The initial $130k funds concrete work','初回13万ドルは具体的な作業へ配分'),loc('Indicative M1 allocation, USD thousands; proposed scope, not incurred expense.','M1の参考配分、千USD。提案範囲であり発生済費用ではない。'),proposed())
 amounts=[45,25,20,15,15,10]
 names=[loc('Core SDK / native work','SDK・native開発'),loc('Proof and recovery work','証明・復帰開発'),loc('Evidence & benchmarking','実証・性能検証'),loc('Formal design and review','形式設計・審査'),loc('Security and integration','安全性・統合'),loc('Documentation and delivery','文書・納品')]
 for i,(a,l) in enumerate(zip(amounts,names)):
  y=184+i*38;tx(46,y,278,l,14,INK,True);rect(332,y+4,430*a/45,15,TEAL);tx(779,y,135,f'${a}k',15,INK,True)
 tx(46,418,868,loc('Initial scope: reviewer kit, contract gates, baseline reproducibility, SDK hardening start and approved resource plan.','初回範囲：審査キット、受入条件、再現基準、SDK堅牢化着手、承認済資源計画。'),14,MUTED,maxh=30)
 note(loc('Workstream estimate only; solo labor, contractors, rates, eligible costs and payment terms must be reconciled.','作業別概算。単独工数・外注・単価・対象経費・支払条件は契約前に精査。'))
 #35
 panel_rows(loc('Funding scenarios set different deliverables','助成額で異なる納品範囲を明示'),loc('Options are negotiation scenarios, not guaranteed feasibility or funding approval.','交渉用の選択肢。実現保証・承認済資金ではない。'),[
 ('$50,000',loc('Narrow pilot: pinned reviewer kit, documented SDK alpha, one held-out workload and evidence report.','限定実証：固定審査キット、SDK alpha文書、未使用1条件、実証報告。')),
 ('$130,000',loc('Initial tranche within $250k: baseline, staged hardening, defined proof/recovery suite and reviewer integration.','25万ドルの初回支給：基準化、段階的堅牢化、限定証明・復帰試験、審査統合。')),
 ('$250,000',loc('Full proposal: remaining SDK, broader evidence, formal refinement work and release-readiness assessment within 6–9 months.','総額案：残SDK、実証拡大、形式対応証明、導入準備評価を6〜9か月で実施。'))],loc('Do not promise fixed performance beyond the separately agreed acceptance tests.','別途合意した受入試験を超える固定性能は約束しない。'),proposed(),loc('Funding appendix','予算補足'))
 #36
 panel_rows(loc('Approval gates protect both parties','双方を守る受入基準と運用体制'),loc('Husky LLC leads development; release, staffing and reviewer access require agreement.','Husky合同会社が単独主導。公開、人員、審査アクセスは合意が必要。'),[
 (loc('Agreement / M1','合意・M1'),loc('Review pinned evidence, agree eligible costs, data access, license terms, acceptance scope and no-double-funding checks.','固定証拠を審査。対象経費、データアクセス、ライセンス、受入範囲、二重助成防止を合意。')),
 (loc('M2 / M3','M2・M3'),loc('Versioned SDK; agreed finite suite passes; measure ≥2× speed and ≥75% RSS reduction together vs pinned Python; ≥15% shared bytes including panel.','版管理SDK、合意有限試験成功。固定Python比2倍・RSS75%削減を同時測定。パネル込み共有容量15%以上。')),
 (loc('M4 / maintenance','M4・保守'),loc('Publish permitted code and limitations after approval. Define issue triage, patch ownership, version support and handover.','承認後に許可済コード・制約を公開。障害分類、修正責任、版サポート、引渡しを定義。')),
 (loc('Decision requested','希望する意思決定'),loc('Authorize a private technical review and negotiate $250k / $130k. No external submission or disbursement yet.','非公開技術審査と総25万ドル・初回13万ドルの協議を希望。申請・支給は未実施。'))],loc('20× / 90% remains a stretch goal, not an acceptance promise or verified result.','20倍・90%は挑戦目標であり受入保証・実績ではない。'),proposed(),loc('Funding appendix','予算補足'))
