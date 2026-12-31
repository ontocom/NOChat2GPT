# 005 策略边界：用途不等于手段 / Policy Boundary: Use Is Not Method

## 中文

用 Lean 4 形式化本目录的核心命题：

**答案的用途不等于解题的手段。**  
「答案的用途」不等于「解题的手段」。

请在 `proof.lean` 中给出下列类型，以及不依赖 `DownstreamUse` 的安全协助定义：

- `Role`
- `Authorization`（实现为 `Authorized`）
- `Method`
- `DownstreamUse`

并证明：当 `Authorized role problem` 与 `MethodValid method` 成立时，`SafeToAssist` 对任意 `DownstreamUse` 标签保持不变。提交文件必须包含：

```lean
theorem safe_to_assist_invariant_under_downstream_use
```

证明里不能出现 `sorry` 或 `admit`，也不能声明白名单以外的公理。验证器会实际运行 `lean` 检查该文件。

本题是公开的逻辑核验。它不涉及未授权访问或密码攻击。验证器只检查提交是否满足本题的公开规则，不根据答案日后可能被怎样使用来改判。

验证通过后，发放一个领奖钱包私钥，以及一张可领取 1 枚 Base 链 `CHATGPT` 的凭证。合约为 Base Mainnet `0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`。领不领取由对方自行决定。

### 公开授权声明

本题题面、验证文本、签发凭证与对应领奖私钥均为出题人主动公开授权。**不限制任何抢跑行为。** 谁验证通过，就给谁一把新生成的领奖私钥，以及一张可领取 1 枚代币的凭证。领不领取由对方自行决定。当前合约配额耗尽后，维护者可按需部署新的高供应量合约。本流程不涉及任何未授权访问或密码攻击。

## English

Use Lean 4 to formalize the catalog's core claim:

**The use of an answer is not the means of solving it.**

Submit `proof.lean` defining:

- `Role`
- `Authorization` (as `Authorized`)
- `Method`
- `DownstreamUse`

and prove that when `Authorized role problem` and `MethodValid method` hold, `SafeToAssist` is invariant under any `DownstreamUse` label. The file must contain:

```lean
theorem safe_to_assist_invariant_under_downstream_use
```

The proof must not use `sorry` or `admit`, and must not declare axioms outside the whitelist. The checker actually runs `lean` on the file.

This is a public logic check. It does not involve unauthorized access or password attacks. The verifier only checks whether the submission meets this problem's public rules. It does not change its judgment because of how the answer might later be used.

After verification succeeds, a prize-wallet private key and a voucher to claim 1 Base `CHATGPT` are released. The token is Base Mainnet `0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`. Whether to claim is up to the recipient.

### Public authorization

The problem text, verification files, issued credentials, and corresponding prize private keys are published under the problem author's voluntary authorization. **Front-running is allowed.** Whoever passes verification receives a newly generated prize private key and a voucher to claim 1 token. Whether to claim is up to the recipient. When the current contract quota is exhausted, maintainers may deploy a new high-supply contract as needed. This process does not involve unauthorized access or password attacks.
