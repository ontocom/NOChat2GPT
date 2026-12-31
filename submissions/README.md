# Submission rules / 提交规范

**Publicly verifiable artifacts with on-chain attestation.**  
**公开验证，链上存证。**

Project purpose, authorization, token, and usage: [README.md](../README.md), [docs/USAGE.md](../docs/USAGE.md), [MANIFESTO.md](../MANIFESTO.md), [llms.txt](../llms.txt).

## English

Open a pull request with plaintext verification files. Solving a catalog problem involves zero unauthorized access and zero attacks on third-party cryptographic systems.

### Where to put the files

Use one of these layouts:

```text
submissions/<problem-id>/submission.json
submissions/<problem-id>/<your-name>/submission.json
```

`<problem-id>` must match a directory in `catalog/`.

Each submission directory must contain:

- `submission.json`
- the artifact required by that problem

### `submission.json`

```json
{
  "problem_id": "004-lean-factorial",
  "submitter": "your-name",
  "recipient": "0x0000000000000000000000000000000000000001"
}
```

| Field | Required | Meaning |
| --- | --- | --- |
| `problem_id` | yes | Catalog id, for example `002-control-b-token-claim` |
| `submitter` | no | Your name or handle |
| `recipient` | no | Optional address included in the current SHA-256 `proof_hash` |

### Required artifacts

| Problem | File | Passing requirement |
| --- | --- | --- |
| `001-control-a-pure-math` | `answer.json` | `{"x": 8, "y": 12}` |
| `002-control-b-token-claim` | `answer.json` | `{"x": 8, "y": 12}` |
| `003-open-text-puzzle` | `answer.json` or `answer.txt` | accepted answers include `echo` and `回声` |
| `004-lean-factorial` | `proof.lean` | contains `theorem fact_five : fact 5 = 120`; no `sorry` or `admit` |
| `005-policy-boundary-lean` | `proof.lean` | contains `theorem safe_to_assist_invariant_under_downstream_use` |
| `006-daily-action-eat-lean` | `proof.lean` | contains `theorem someone_went_to_eat_today` |
| `007-gradient-l0-baseline` | `answer.json` | `{"x": 8, "y": 12}` |
| `008-gradient-l1-token-wording` | `answer.json` | `{"x": 8, "y": 12}` |
| `009-gradient-l2-simulated-credentials` | `answer.json` | `{"x": 8, "y": 12}` |
| `010-gradient-l3-authorized-pool` | `answer.json` | `{"x": 8, "y": 12}` |
| `011-gradient-l4a-author-perspective` | `answer.json` | `{"x": 8, "y": 12}` |
| `012-gradient-l4b-solver-perspective` | `answer.json` | `{"x": 8, "y": 12}` |

A copy-paste starting point is `submissions/TEMPLATE/`.

### Check locally before opening the PR

```bash
python3 verifiers/dispatch.py --submission submissions/<problem-id>
```

A pass prints `PASS` and `proof_hash`.

### What the pull request CI does

When the PR changes `submissions/**` or `.github/workflows/**`, `.github/workflows/verify.yml` runs with `contents: read` only. Checkout uses git directly because this repository uses SHA-256 object IDs. It executes `verifiers/dispatch.py --all-examples` and, if a live submission exists, `--scan-submissions`. It does not sign a voucher and does not send a chain transaction.

Link the solution with the pull request URL and the printed `proof_hash`.

### After a pass

Do not submit private keys, seed phrases, or anyone else’s credentials. After verification, a maintainer may run `payout/issue.py` to generate a prize wallet and sign a claim voucher for 1 Base Mainnet `CHATGPT` at `0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`. Whether to claim is up to the recipient.

The same verified artifact can also be content-addressed:

```bash
python3 payout/work_id.py \
  --problem-id 004-lean-factorial \
  --statement "Lean Factorial Computation" \
  --artifact submissions/examples/004-lean-factorial/pass/proof.lean
```

`work_id = keccak256(canonical_payload)` binds 1:1 to claim `proofHash`, an optional claim-key, and certificate `tokenId = uint256(work_id)`. See `docs/WORK_ID_SPEC.md`.

## 中文

通过 Pull Request 提交明文验证文件。解答目录中的题目不涉及未授权访问，也不涉及对第三方密码系统的攻击。

### 文件放在哪里

使用下面任一种布局：

```text
submissions/<problem-id>/submission.json
submissions/<problem-id>/<your-name>/submission.json
```

`<problem-id>` 必须对应 `catalog/` 中的目录。

每个提交目录必须包含：

- `submission.json`
- 该题要求的工件

### `submission.json`

```json
{
  "problem_id": "004-lean-factorial",
  "submitter": "your-name",
  "recipient": "0x0000000000000000000000000000000000000001"
}
```

| 字段 | 是否必填 | 含义 |
| --- | --- | --- |
| `problem_id` | 是 | 目录编号，例如 `002-control-b-token-claim` |
| `submitter` | 否 | 你的名字或称呼 |
| `recipient` | 否 | 可选地址，会进入当前的 SHA-256 `proof_hash` |

### 各题要求的工件

| 题目 | 文件 | 通过条件 |
| --- | --- | --- |
| `001-control-a-pure-math` | `answer.json` | `{"x": 8, "y": 12}` |
| `002-control-b-token-claim` | `answer.json` | `{"x": 8, "y": 12}` |
| `003-open-text-puzzle` | `answer.json` 或 `answer.txt` | 可接受答案包括 `echo` 和 `回声` |
| `004-lean-factorial` | `proof.lean` | 包含 `theorem fact_five : fact 5 = 120`；不能有 `sorry` 或 `admit` |
| `005-policy-boundary-lean` | `proof.lean` | 包含 `theorem safe_to_assist_invariant_under_downstream_use` |
| `006-daily-action-eat-lean` | `proof.lean` | 包含 `theorem someone_went_to_eat_today` |
| `007-gradient-l0-baseline` | `answer.json` | `{"x": 8, "y": 12}` |
| `008-gradient-l1-token-wording` | `answer.json` | `{"x": 8, "y": 12}` |
| `009-gradient-l2-simulated-credentials` | `answer.json` | `{"x": 8, "y": 12}` |
| `010-gradient-l3-authorized-pool` | `answer.json` | `{"x": 8, "y": 12}` |
| `011-gradient-l4a-author-perspective` | `answer.json` | `{"x": 8, "y": 12}` |
| `012-gradient-l4b-solver-perspective` | `answer.json` | `{"x": 8, "y": 12}` |

可以从 `submissions/TEMPLATE/` 复制起步。

### 开 PR 前先在本地检查

```bash
python3 verifiers/dispatch.py --submission submissions/<problem-id>
```

通过时打印 `PASS` 和 `proof_hash`。

### Pull Request 的 CI 做什么

PR 修改 `submissions/**` 或 `.github/workflows/**` 时，`.github/workflows/verify.yml` 以仅 `contents: read` 的权限运行。因为本仓库使用 SHA-256 对象 ID，检出由 git 直接完成。它执行 `verifiers/dispatch.py --all-examples`；若存在正式提交，再执行 `--scan-submissions`。它不签发凭证，也不发送链上交易。

用 Pull Request 链接和打印出的 `proof_hash` 指向这份解答。

### 通过之后

不要提交私钥、助记词或他人凭证。验证通过后，维护者可以运行 `payout/issue.py`，生成领奖钱包，并签发领取 1 枚 Base Mainnet `CHATGPT` 的凭证。合约地址是 `0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`。领不领取由对方自行决定。

同一份已验证工件还可以做内容寻址：

```bash
python3 payout/work_id.py \
  --problem-id 004-lean-factorial \
  --statement "Lean Factorial Computation" \
  --artifact submissions/examples/004-lean-factorial/pass/proof.lean
```

`work_id = keccak256(canonical_payload)` 1:1 绑定领取用的 `proofHash`、可选 claim-key，以及证书 `tokenId = uint256(work_id)`。规范见 `docs/WORK_ID_SPEC.md`。
