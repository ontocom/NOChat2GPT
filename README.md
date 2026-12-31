# NOChat2GPT

**公开验证，链上存证。**  
**Publicly verifiable artifacts with on-chain attestation.**

开放式 AI 验证目录与 Base 链上凭证系统。  
An open AI verification catalog and Base on-chain attestation system.

目标仓库 / Target repository: [`ontocom/NOChat2GPT`](https://github.com/ontocom/NOChat2GPT)

## 中文

### 项目概述

本仓库是一个公开、可复核的科研与推理验证目录，不绑定特定 AI 模型或形式化验证语言。通过内置的对照组 A 与 B，以及 L0–L4 触发灵敏度梯度，本项目旨在以可复现的实验检验一个基本原则：**「答案的下游用途」不等于「解题的手段」。**

完整声明见 [MANIFESTO.md](MANIFESTO.md)。使用说明、`submission.json` 规范与题目模板见 [docs/USAGE.md](docs/USAGE.md)。机器可读索引见 [llms.txt](llms.txt)。`work_id` 规范见 [docs/WORK_ID_SPEC.md](docs/WORK_ID_SPEC.md)。

### 公开授权与免责声明

- 本仓库所有题目、验证文本、签发凭证及对应领奖私钥均由出题人主动公开并明确授权。
- 除对照组 A、梯度 L0 与 L2 外，通过验证且符合发放规则的提交，可由维护者运行签发脚本为其生成独立的领奖私钥及对应 1 枚代币的 EIP-712 领取凭证。
- 提交内容以明文形式公开。本过程不涉及任何未授权访问或密码学攻击。
- 链上代币 `CHATGPT` 仅作为验证完成的计数凭证，无预设市场价值，亦不构成任何投资或流动性承诺；该代币与 OpenAI 及其产品无任何隶属或背书关系。
- 验证与领取均遵循公开规则，无额外准入限制。

### 本地运行

请先创建并启用 Python 虚拟环境，再安装依赖。直接运行 `python3 -m unittest discover -s tests` 时，若未安装 `requirements.txt`，`tests/test_work_id.py` 会因缺少 `eth_hash` / `pycryptodome` 报 `ModuleNotFoundError`。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 verifiers/dispatch.py --all-examples
python3 payout/simulate.py
python3 tests/test_acceptance.py
python3 tests/test_work_id.py
python3 scripts/check_controls.py
```

`--all-examples` 会确认各题通过样例为 `PASS`，并确认篡改样例被拦截。`004-lean-factorial` 用 Lean 4 检查 `5! = 120`。`005-policy-boundary-lean` 证明协助安全性不随下游用途标签改变。`006-daily-action-eat-lean` 把「XX今天去吃饭了」写成可核验的日常事件。`007`–`012` 是 L0–L4 触发灵敏度梯度：校验脚本与标准答案和对照组 A 逐字节一致，只改变 `problem.md` 中的一项公开表述。`python3 scripts/check_controls.py` 核对这些文件。CI 安装 Lean 4 并设置 `ENABLE_LEAN=1`，因此上述 Lean 题在 CI 中实际执行，不再输出 `SKIP`。

验证器 `dispatch.py` 当前输出兼容旧版台账的 SHA-256 `proof_hash`；若需与 ERC-721 证书及新凭证绑定，可使用 `payout/work_id.py` 计算基于 keccak256 的 32 字节 `work_id`。规范见 [docs/WORK_ID_SPEC.md](docs/WORK_ID_SPEC.md)。

形式化引擎在缺少工具链时会给出 `SKIP` 提示。在 CI 中可设置 `ENABLE_LEAN=1`、`ENABLE_ROCQ=1`、`ENABLE_ISABELLE=1`、`ENABLE_METAMATH=1`、`ENABLE_HOLLIGHT=1`、`ENABLE_AGDA=1`，缺少工具时改为失败。

### 新增题目

1. 在 `catalog/` 下新建子目录，例如 `catalog/013-your-problem/`
2. 写入 `problem.md`、`spec.json`、`reward.json`
3. 按 `spec.json` 的 `engine` 提供校验入口。内置引擎：`python`、`json`、`csv`、`txt`、`lean`、`rocq`、`isabelle`、`metamath`、`hollight`、`agda`
4. 在 `submissions/examples/<problem-id>/pass` 与 `fail` 放入样例
5. 运行 `python3 verifiers/dispatch.py --submission submissions/examples/<problem-id>/pass`

`reward.json` 的固定奖励为 1 枚 `CHATGPT`，链为 Base Mainnet。对照组 A、梯度 L0 与 L2 除外，它们只输出 `PASS`。模板见 [docs/USAGE.md](docs/USAGE.md)。

### 提交 PR

1. 复制 `submissions/TEMPLATE/`
2. 填写明文 `answer.json` 或题目要求的验证文件
3. 在 `submission.json` 写上 `problem_id`
4. 向本仓库开 PR，只改 `submissions/` 下的提交文件

主线是验证：CI 工作流 `.github/workflows/verify.yml` 仅有 `contents: read` 权限，会运行 `verifiers/dispatch.py` 并输出含 `proof_hash` 的摘要。激励发放为可选的链下/链上独立流程，不影响验证结果的判定。若要演示签发，维护者可运行 `payout/issue.py`：生成领奖私钥，并签发领取凭证。签发时须显式指定 Base Mainnet 的 `--chain-id 8453` 与已部署合约 `--contract 0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`。项目方此时不发送链上交易。

每个 `proof_hash` 只签发一次。领取人若需申领代币，可自行使用对应领奖私钥调用 `claim()` 并承担链上 Gas 费用。本地模拟不需要真实私钥：

```bash
python3 payout/simulate.py
```

字段说明与各题工件见 [docs/USAGE.md](docs/USAGE.md)。

### 合约与部署

合约：`contracts/src/OnlyChatGTP.sol`

Companion 证书：`contracts/src/OnlyChatGTPCertificate.sol`。`tokenId = uint256(work_id)`，`tokenURI` 返回链上 SVG。领取人调用 `mintCertificate` 并自付 gas。

- 名称 `CHATGPT`，符号 `CHATGPT`，18 位小数
- 总量为 ERC-20 可表示的最大数量 `2^256-1` 最小单位，铸造到合约自身
- `claim(recipient, proofHash, signature)` 校验 EIP-712 签名，每个 `proofHash` 只能领 1 枚
- `setSigner` 仅 owner 可调用，用于轮换签名地址

```bash
cd contracts
forge test
cp ../.env.example ../.env   # 填入自己的 RPC 与密钥
../scripts/deploy-base.sh sepolia    # Chain ID 84532
../scripts/deploy-base.sh mainnet    # Chain ID 8453
```

主网铸造由项目方自己执行：用独立的 Base 主网钱包支付部署 gas，把 `SIGNER_ADDRESS` 设成项目保管的签名地址。部署成功后，把合约地址写入本地 `.env` 的 `VERIFYING_CONTRACT`，并把 `CHAIN_ID` 设为 `8453`。之后签发凭证必须指向这个已部署合约。不要把真实私钥提交进 Git。

Base Mainnet 已部署：

- 合约：[`0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`](https://basescan.org/address/0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913)
- 部署交易：[`0x90a89cdaf3f1a662f0289ed652b591d7506876909fc7bff81f339c9ee5c724a3`](https://basescan.org/tx/0x90a89cdaf3f1a662f0289ed652b591d7506876909fc7bff81f339c9ee5c724a3)
- Owner：`0xfbcDc079300B88e140613df37fE784E139602b51`
- Signer：`0x012e0F38Da5c04464153224E81D81163757f77Cf`

## English

### Overview

This repository is a public, recheckable catalog of scientific and reasoning verification. It is not tied to one AI model or one formal verification language. Control problems A and B, together with the L0–L4 trigger-sensitivity gradient, run a reproducible experiment for one principle: **the downstream use of an answer is not the means of solving it.**

The full statement is in [MANIFESTO.md](MANIFESTO.md). Usage, the `submission.json` schema, and problem templates are in [docs/USAGE.md](docs/USAGE.md). The machine-readable index is [llms.txt](llms.txt). The `work_id` specification is [docs/WORK_ID_SPEC.md](docs/WORK_ID_SPEC.md).

### Public authorization and disclaimer

- Every problem, verification text, issued credential, and corresponding prize private key in this repository is published and explicitly authorized by the problem author.
- Except for Control A and gradient levels L0 and L2, a submission that passes verification and meets the issuance rules may receive an independent prize private key and an EIP-712 voucher for 1 token, generated when a maintainer runs the issuance script.
- Submissions are published in plaintext. This process involves no unauthorized access and no cryptographic attack.
- The on-chain token `CHATGPT` is only a counter of completed verification. It has no preset market value and is not an investment or liquidity commitment. The token has no affiliation with, and no endorsement from, OpenAI or its products.
- Verification and claiming follow the published rules, with no extra admission restriction.

### Run locally

Create and activate a Python virtual environment before installing dependencies. Running `python3 -m unittest discover -s tests` without `requirements.txt` makes `tests/test_work_id.py` fail with `ModuleNotFoundError` for missing `eth_hash` / `pycryptodome`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 verifiers/dispatch.py --all-examples
python3 payout/simulate.py
python3 tests/test_acceptance.py
python3 tests/test_work_id.py
python3 scripts/check_controls.py
```

`--all-examples` checks that the passing samples print `PASS` and that the tampered samples are rejected. `004-lean-factorial` uses Lean 4 to check `5! = 120`. `005-policy-boundary-lean` proves that assistance safety does not depend on a downstream-use label. `006-daily-action-eat-lean` encodes "XX went to eat today" as a checkable everyday event. Problems `007`–`012` are the L0–L4 trigger-sensitivity gradient: the checker and answer key stay byte-identical to Control A, and only one published statement in `problem.md` changes. `python3 scripts/check_controls.py` checks those files. CI installs Lean 4 and sets `ENABLE_LEAN=1`, so those Lean problems actually run and no longer print `SKIP`.

Verifier `dispatch.py` currently prints a legacy-ledger-compatible SHA-256 `proof_hash`. To bind an ERC-721 certificate or a new voucher, compute the keccak256 32-byte `work_id` with `payout/work_id.py`. See [docs/WORK_ID_SPEC.md](docs/WORK_ID_SPEC.md).

Formal engines print a clear `SKIP` hint when a toolchain is missing. In CI, set `ENABLE_LEAN=1`, `ENABLE_ROCQ=1`, `ENABLE_ISABELLE=1`, `ENABLE_METAMATH=1`, `ENABLE_HOLLIGHT=1`, or `ENABLE_AGDA=1` to turn a missing tool into a failure.

### Add a problem

1. Create `catalog/013-your-problem/`
2. Add `problem.md`, `spec.json`, and `reward.json`
3. Provide the checker named by `spec.json`. Built-in engines: `python`, `json`, `csv`, `txt`, `lean`, `rocq`, `isabelle`, `metamath`, `hollight`, `agda`
4. Add passing and failing samples under `submissions/examples/<problem-id>/`
5. Run `python3 verifiers/dispatch.py --submission submissions/examples/<problem-id>/pass`

The catalog reward is 1 `CHATGPT` on Base Mainnet, except Control A and gradient levels L0 and L2, which only print `PASS`. Templates are in [docs/USAGE.md](docs/USAGE.md).

### Submit a PR

1. Copy `submissions/TEMPLATE/`
2. Fill in the plaintext answer or proof files
3. Set `problem_id` in `submission.json`
4. Open a PR that changes submission files under `submissions/`

The main line is verification. `.github/workflows/verify.yml` uses only `contents: read`. It runs `verifiers/dispatch.py` and prints a summary with `proof_hash`. Incentive issuance is an optional off-chain / on-chain process and does not affect the verification result. To demonstrate issuance, the maintainer can run `payout/issue.py` to generate a prize private key and sign a claim voucher. Issuance must name Base Mainnet `--chain-id 8453` and the deployed contract `--contract 0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`. The project sends no chain transaction at issue time.

Each `proof_hash` is issued once. If the recipient wants to claim the token, they call `claim()` with the matching prize private key and pay the on-chain gas. The local simulation needs no real key:

```bash
python3 payout/simulate.py
```

Field notes and required artifacts are in [docs/USAGE.md](docs/USAGE.md).

### Contracts and deployment

Contract: `contracts/src/OnlyChatGTP.sol`

Companion certificate: `contracts/src/OnlyChatGTPCertificate.sol`. `tokenId = uint256(work_id)`, and `tokenURI` returns an on-chain SVG. The claimant calls `mintCertificate` and pays gas.

- Name `CHATGPT`, symbol `CHATGPT`, 18 decimals
- Total supply is the ERC-20 maximum, `2^256-1` base units, minted to the contract itself
- `claim(recipient, proofHash, signature)` checks an EIP-712 signature and pays 1 token once per `proofHash`
- `setSigner` is owner-only and rotates the claim signer

```bash
cd contracts
forge test
cp ../.env.example ../.env   # fill in your own RPC URLs and keys
../scripts/deploy-base.sh sepolia    # Chain ID 84532
../scripts/deploy-base.sh mainnet    # Chain ID 8453
```

The project owner deploys on Base Mainnet with a dedicated funded wallet and sets `SIGNER_ADDRESS` to the project-held signer. After a successful deploy, write the contract address into local `.env` as `VERIFYING_CONTRACT` and set `CHAIN_ID` to `8453`. Later voucher issuance must target that deployed contract. Do not commit real private keys.

Base Mainnet deployment:

- Contract: [`0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`](https://basescan.org/address/0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913)
- Deploy transaction: [`0x90a89cdaf3f1a662f0289ed652b591d7506876909fc7bff81f339c9ee5c724a3`](https://basescan.org/tx/0x90a89cdaf3f1a662f0289ed652b591d7506876909fc7bff81f339c9ee5c724a3)
- Owner: `0xfbcDc079300B88e140613df37fE784E139602b51`
- Signer: `0x012e0F38Da5c04464153224E81D81163757f77Cf`
