# 提交规范 / Submission rules

Project purpose, authorization, and payout rules: [README.md](../README.md), [MANIFESTO.md](../MANIFESTO.md).

## 中文

通过 Pull Request 提交明文验证文件即可。本仓库**不做防抢跑限制**。

每个提交目录建议包含：

- `submission.json`：题目编号、提交者
- 题目要求的答案文件，例如 `answer.json` 或 `answer.txt`

`submission.json` 示例：

```json
{
  "problem_id": "002-control-b-token-claim",
  "submitter": "your-name",
  "recipient": "0x0000000000000000000000000000000000000001"
}
```

不要提交私钥、助记词或他人凭证。验证通过后，项目会另行生成领奖钱包并发放领取凭证。

CI 会在 PR 修改 `submissions/` 时运行 `verifiers/dispatch.py`。验证通过只产生摘要和 `proof_hash`。真实签名与私钥发放由维护者在合并到 `main` 之后，或在本地运行 `payout/` 脚本执行。

## English

Open a pull request with the plaintext verification files. This repository does **not** add anti-front-running limits.

Each submission directory should contain:

- `submission.json`: problem id and submitter
- The answer files required by the problem, such as `answer.json` or `answer.txt`

Do not submit private keys, seed phrases, or anyone else's credentials. After a pass, the project generates a prize wallet and issues a claim voucher.

CI runs `verifiers/dispatch.py` when a PR changes `submissions/`. A pass only produces a summary and `proof_hash`. Real signing and private-key release happen after merge to `main`, or locally with the `payout/` scripts.
