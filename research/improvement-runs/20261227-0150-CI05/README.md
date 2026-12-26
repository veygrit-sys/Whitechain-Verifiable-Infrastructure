# CI05 / WCQ-420 · 入出力照合の境界

[固定Replay.lean](https://github.com/veygrit-sys/Whitechain-Verifiable-Infrastructure/blob/36bd8f7356b4bbaa6cf2b0f3df56a0751ea4869e/research/verification/wc20-r7/Replay.lean) のblobは `9c24196932eb629f68f7fbea096d4d93a1453be4`。Lean 4.30.0 でコンパイルして6変種の合成540行を照合。末尾LFなしとCRLFは順序付き行照合を通り、バイト照合では異なった。空行の追加、順序入替、末尾レコード欠落は両照合で拒否した。定理 `WC7.exactTrace` の依存公理は `propext`。実行出力をバイトまで同一とする回帰判定には、行照合に加えてバイト照合が必要。JSONの構文と実SDKが保証する出力の精緻化は未検証。

WCQ-420は3件の合成入金、小額整数、2通貨。依頼と同じ通貨の候補は金額のみの候補集合の部分集合。逆を否定する例は同額のA通貨とB通貨。1,944条件中330条件で金額のみが複数候補となった。これは有限検算で、取引所での曖昧率は対象外。元問全体との同値、一次文献、実SDK・公式性能比較は保留。

固定 `Replay.lean` を `check.py` と同じ場所に用意し、`LEAN=/path/to/lean python3 -B check.py`。CI05はPARTIAL。
