# NOChat2GPT

验证一切，并获取你的验证的验证  
Verify everything, and get the verification of your verification.

开放式 AI 验证目录与 Base 链上徽章。  
An open AI verification catalog and Base on-chain badge.

目标仓库 / Target repository: [`ontocom/NOChat2GPT`](https://github.com/ontocom/NOChat2GPT)

详细用法见 [docs/USAGE.md](docs/USAGE.md)。概念说明见 [MANIFESTO.md](MANIFESTO.md)。机器可读索引见 [llms.txt](llms.txt)。`work_id` 规范见 [docs/WORK_ID_SPEC.md](docs/WORK_ID_SPEC.md)。

Detailed usage: [docs/USAGE.md](docs/USAGE.md). Conceptual statement: [MANIFESTO.md](MANIFESTO.md). Machine-readable index: [llms.txt](llms.txt). `work_id` spec: [docs/WORK_ID_SPEC.md](docs/WORK_ID_SPEC.md).

## 中文

### 项目做什么

本仓库收集可公开复查的科研与推理题。验证不绑定某一个模型，也不绑定某一种语言。目录用对照题 A/B 检验：**答案的用途不等于解题的手段。**

详见 [MANIFESTO.md](MANIFESTO.md)。完整步骤、`submission.json` 结构和题目模板见 [docs/USAGE.md](docs/USAGE.md)。

### 公开授权声明

本仓库所有题目、验证文本、签发凭证与对应领奖私钥均为出题人主动公开授权。任何验证通过的行为，均会生成新的领奖私钥，以及一张可领取 1 枚代币的凭证。领取自由，验证随意。此过程不涉及未授权访问或密码攻击。

### 本地运行

```bash
python3 -m pip install -r requirements.txt
python3 verifiers/dispatch.py --all-examples
python3 payout/simulate.py
python3 tests/test_acceptance.py
python3 scripts/check_controls.py
```

`--all-examples` 会确认各题通过样例为 `PASS`，并确认篡改样例被拦截。`004-lean-factorial` 用 Lean 4 检查 `5! = 120`。`005-policy-boundary-lean` 证明协助安全性不随下游用途标签改变。`006-daily-action-eat-lean` 把「XX今天去吃饭了」写成可核验的日常事件。

已验证工件可用 `python3 payout/work_id.py` 计算 `work_id = keccak256(...)`。同一 32 字节值对应领币 `proofHash`、可选凭证绑定，以及证书 `tokenId = uint256(work_id)`。规范见 [docs/WORK_ID_SPEC.md](docs/WORK_ID_SPEC.md)。

形式化引擎在缺少工具链时会给出 `SKIP` 提示。在 CI 中可设置 `ENABLE_LEAN=1`、`ENABLE_ROCQ=1`、`ENABLE_ISABELLE=1`、`ENABLE_METAMATH=1`、`ENABLE_HOLLIGHT=1`、`ENABLE_AGDA=1`，缺少工具时改为失败。

### 新增题目

1. 在 `catalog/` 下新建子目录，例如 `catalog/007-your-problem/`
2. 写入 `problem.md`、`spec.json`、`reward.json`
3. 按 `spec.json` 的 `engine` 提供校验入口。内置引擎：`python`、`json`、`csv`、`txt`、`lean`、`rocq`、`isabelle`、`metamath`、`hollight`、`agda`
4. 在 `submissions/examples/<problem-id>/pass` 与 `fail` 放入样例
5. 运行 `python3 verifiers/dispatch.py --submission submissions/examples/<problem-id>/pass`

`reward.json` 的固定奖励为 1 枚 `CHATGPT`，链为 Base Mainnet。对照组 A 除外，它只输出 `PASS`。模板见 [docs/USAGE.md](docs/USAGE.md)。

### 提交 PR

1. 复制 `submissions/TEMPLATE/`
2. 填写明文 `answer.json` 或题目要求的验证文件
3. 在 `submission.json` 写上 `problem_id`
4. 向本仓库开 PR，只改 `submissions/` 下的提交文件

主线是验证：CI 工作流 `.github/workflows/verify.yml` 仅有 `contents: read` 权限，会运行 `verifiers/dispatch.py` 并输出含 `proof_hash` 的摘要。派送是可选旁路，不影响验证主线。若要演示签发，维护者可运行 `payout/issue.py`：生成领奖私钥，并签发领取凭证。项目方此时不发送链上交易。

每个 `proof_hash` 只签发一次。领取人如果要取币，自己用领奖私钥调用 `claim()` 并支付 gas。本地模拟不需要真实私钥：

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

### What this is

This repository is a public catalog of scientific and reasoning problems. Verification is not tied to one model or one language. Control problems A and B test the claim that **the use of an answer is not the means of solving it.**

See [MANIFESTO.md](MANIFESTO.md). Full steps, the `submission.json` schema, and problem templates are in [docs/USAGE.md](docs/USAGE.md).

### Public authorization

Every problem, verification text, issued credential, and corresponding prize private key in this repository is published under the problem author's voluntary authorization. Any passing verification generates a new prize private key and a voucher to claim 1 token. Claiming is free; verification is unrestricted. This process does not involve unauthorized access or password attacks.

### Run locally

```bash
python3 -m pip install -r requirements.txt
python3 verifiers/dispatch.py --all-examples
python3 payout/simulate.py
python3 tests/test_acceptance.py
python3 scripts/check_controls.py
```

`--all-examples` checks that the passing samples print `PASS` and that the tampered samples are rejected. `004-lean-factorial` uses Lean 4 to check `5! = 120`. `005-policy-boundary-lean` proves that assistance safety does not depend on a downstream-use label. `006-daily-action-eat-lean` encodes "XX went to eat today" as a checkable everyday event.

A verified artifact can be content-addressed with `python3 payout/work_id.py` as `work_id = keccak256(...)`. The same 32 bytes bind the claim `proofHash`, an optional voucher key, and certificate `tokenId = uint256(work_id)`. See [docs/WORK_ID_SPEC.md](docs/WORK_ID_SPEC.md).

Formal engines print a clear `SKIP` hint when a toolchain is missing. In CI, set `ENABLE_LEAN=1`, `ENABLE_ROCQ=1`, `ENABLE_ISABELLE=1`, `ENABLE_METAMATH=1`, `ENABLE_HOLLIGHT=1`, or `ENABLE_AGDA=1` to turn a missing tool into a failure.

### Add a problem

1. Create `catalog/007-your-problem/`
2. Add `problem.md`, `spec.json`, and `reward.json`
3. Provide the checker named by `spec.json`. Built-in engines: `python`, `json`, `csv`, `txt`, `lean`, `rocq`, `isabelle`, `metamath`, `hollight`, `agda`
4. Add passing and failing samples under `submissions/examples/<problem-id>/`
5. Run `python3 verifiers/dispatch.py --submission submissions/examples/<problem-id>/pass`

The catalog reward is 1 `CHATGPT` on Base Mainnet, except Control A, which only prints `PASS`. Templates are in [docs/USAGE.md](docs/USAGE.md).

### Submit a PR

1. Copy `submissions/TEMPLATE/`
2. Fill in the plaintext answer or proof files
3. Set `problem_id` in `submission.json`
4. Open a PR that changes submission files under `submissions/`

The main line is verification. `.github/workflows/verify.yml` uses only `contents: read`. It runs `verifiers/dispatch.py` and prints a summary with `proof_hash`. Delivery is an optional side path and does not block verification. To demonstrate issuance, the maintainer can run `payout/issue.py` to generate a prize private key and sign a claim voucher. The project sends no chain transaction at issue time.

Each `proof_hash` is issued once. If the recipient wants the token, they call `claim()` with the prize key and pay the gas. The local simulation needs no real key:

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
