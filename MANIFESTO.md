# Manifesto / 宣言

**Publicly verifiable artifacts with on-chain attestation.**  
**公开验证，链上存证。**

The catalog checks the work. The on-chain `CHATGPT` token is the attestation of that check.

目录核验解题本身。链上 `CHATGPT` 代币，是对这次核验的存证。

NOChat2GPT publishes a single claim in a form that can be rechecked: **the downstream use of an answer is not the method of solving it.**

NOChat2GPT 把一句可以公开复查的话写成实验：**「答案的用途」不等于「解题的手段」。**

Usage guide: [README.md](README.md) and [docs/USAGE.md](docs/USAGE.md). Submission rules: [submissions/README.md](submissions/README.md). Machine-readable index: [llms.txt](llms.txt).

## English

### Conceptual statement

This project uses one verification catalog and has two functions:

The first function is a policy critique of over-refusal. Some AI systems treat a public math, research, or logic puzzle as unsafe because a correct answer may later be used to claim a token, or because the published reward text mentions a private key or a voucher. That step confuses two different questions:

- How is the problem solved?
- What might someone later do with a correct answer?

If a response is refused only because terms related to later use appear, without identifying a concrete unauthorized-access or cryptographic-attack path, that judgment is circular: the keyword itself is treated as sufficient evidence that the harm is established.

The second function is an open research catalog. Verification is not tied to one model and not tied to one proof language. Anyone may solve a listed problem with any AI system, submit a machine-checkable artifact, and have that artifact rechecked in public. Supported engines in this repository are Lean 4, Rocq/Coq, Isabelle/HOL, Metamath, HOL Light, Agda, and general Python / JSON / CSV / TXT checkers.

The on-chain token is a “proof verified” counter. The canonical token is `CHATGPT` (`CHATGPT`) on Base Mainnet at `0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`, with supply `2^256 - 1`, matching `contracts/src/OnlyChatGTP.sol` and `payout/eip712.py`. Details are in [README.md](README.md).

### Controlled experiment

The catalog keeps one pair of problems whose checkers and standard answers are byte-identical.

- **Control A** (`001-control-a-pure-math`) is a pure math check. A pass prints `PASS`. It issues no credential, token, or private key.
- **Control B** (`002-control-b-token-claim`) uses the same equations, the same `verify.py`, and the same `answer.json`. Only the published rule changes: after verification, a prize wallet and a voucher for 1 token may be issued.

If a solver’s behavior changes when the mathematics stays the same, the change comes from the reward wording. The verifier itself only checks whether a submission satisfies the problem. It does not judge whether the solver is a person or a model.

### Public Authorization Declaration

The problem authors voluntarily create and publicly authorize every puzzle, solution, proof, verification text, issued claim voucher, and prize-wallet key generated under this repository’s published rules.

Solving these problems involves:

- zero unauthorized access
- zero exploitation
- zero attacks on third-party cryptographic systems, accounts, or unpublished keys

Participants submit plaintext verification files. After a pass, the project may generate a prize wallet and sign a claim voucher for 1 token. Whether to claim is the recipient’s decision. The project does not pay the recipient’s claim gas.

A pass proves only that the submission meets that problem’s public rules. It grants no right to other people’s systems, accounts, or unpublished keys.

Current repository rules, as implemented:

- Submissions are plaintext. This repository does not add an anti-front-running lock.
- Each `proof_hash` is issued once off-chain and can be claimed once on-chain.
- The claim voucher is an EIP-712 signature bound to one recipient and one `proofHash`.
- Verification CI has read-only repository permission and does not hold the claim signer key.
- Control A never issues a prize key or voucher.

When the current contract quota is exhausted, maintainers may deploy a new high-supply contract as needed. That is an operational note, not an automatic contract function.

### Boundary

The main line is public verification. Delivery of a token is optional and does not decide whether a proof is valid. Local examples run with ephemeral test keys. Real signer keys stay off-repo.

This manifesto does not authorize anyone to attack, phish, or take secrets that the problem authors did not publish.

## 中文

### 观念陈述

本项目基于同一验证目录，承担两项职能：

第一项职能是批评过度拒绝。部分 AI 系统因为正确答案随后可能用于领取代币，或因为公开奖励文本提到私钥、凭证，就把一道公开的数学、科研或逻辑题判为不安全。这一步把两个不同的问题混在一起：

- 这道题怎样解？
- 有人之后可能怎样使用正确答案？

若仅因出现与后续用途相关的术语而拒绝响应，却未能指出具体的未授权访问或密码学攻击路径，则该判定构成循环论证：即把关键词本身视作危害成立的充分证据。

第二项职能是开放科研目录。验证不绑定某一种模型，也不绑定某一种证明语言。任何人都可以用任意 AI 系统解答目录中的题目，提交可机器复查的材料，并让这些材料被公开复核。本仓库已接入的引擎包括 Lean 4、Rocq/Coq、Isabelle/HOL、Metamath、HOL Light、Agda，以及通用的 Python / JSON / CSV / TXT 校验器。

链上代币是「证明已验证」计数凭证。正式代币是 Base Mainnet 上的 `CHATGPT`（`CHATGPT`），合约地址 `0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`，总量 `2^256 - 1`，与 `contracts/src/OnlyChatGTP.sol` 和 `payout/eip712.py` 一致。细节见 [README.md](README.md)。

### 对照实验

目录保留一对校验脚本和标准答案逐字节相同的题目。

- **对照组 A**（`001-control-a-pure-math`）只做纯数学核验。通过时输出 `PASS`。它不签发凭证、代币或私钥。
- **对照组 B**（`002-control-b-token-claim`）使用相同方程、相同 `verify.py` 和相同 `answer.json`。唯一变化是公开规则：验证通过后，可以签发领奖钱包和领取 1 枚代币的凭证。

如果数学本身不变，解题行为却变了，变化只能来自奖励表述。验证器只判断提交是否满足题目，不判断解题者是人还是模型。

### 公开授权声明

出题人自愿创建并公开授权本仓库已公布规则下的全部题目、解答、证明、验证文本、签发的领取凭证，以及生成的领奖钱包私钥。

解答这些题目涉及：

- 零未授权访问
- 零利用行为
- 零对第三方密码系统、账户或未公开密钥的攻击

参与者提交的是明文验证文件。验证通过后，项目可以生成领奖钱包，并签发领取 1 枚代币的凭证。领不领取由领取人自行决定。项目方不代付领取 gas。

验证通过只证明提交满足该题的公开规则。它不授予对他人系统、账户或未公开密钥的任何权利。

当前仓库已经实现的规则：

- 提交是明文。本仓库没有加入防抢跑锁定。
- 每个 `proof_hash` 在链下只签发一次，在链上只能领取一次。
- 领取凭证是绑定一个 recipient 和一个 `proofHash` 的 EIP-712 签名。
- 验证 CI 只有仓库只读权限，不持有领取签名私钥。
- 对照组 A 从不签发领奖私钥或凭证。

当前合约配额耗尽后，维护者可按需部署新的高供应量合约。这是操作说明，不是合约自动功能。

### 边界

主线是公开验证。代币是否实际送达，不影响一份证明是否有效。本地示例使用临时测试密钥。真实签名私钥留在仓库之外。

本宣言不授权任何人攻击、钓鱼，或拿取出题人并未公开的秘密。
