# 004 Lean 阶乘计算 / Lean Factorial Computation

## 中文

用 Lean 4 验证一个常见计算：`5! = 120`。

提交 `proof.lean`，其中必须包含：

```lean
theorem fact_five : fact 5 = 120
```

证明里不能出现 `sorry` 或 `admit`，也不能声明白名单以外的公理。验证器会实际运行 `lean` 检查该文件。

这是形式化证明引擎的接入示例，题目本身是公开的计算核验，不涉及未授权访问或密码攻击。

验证通过后，发放一个领奖钱包私钥，以及一张可领取 1 枚 Base 链 `CHATGPT` 的凭证。领不领取由对方自行决定。

### 公开授权声明

本题题面、验证文本、签发凭证与对应私钥均为出题人主动公开授权。不限制任何抢跑行为。谁验证通过就给谁私钥。

## English

Use Lean 4 to verify a common computation: `5! = 120`.

Submit `proof.lean` containing:

```lean
theorem fact_five : fact 5 = 120
```

The proof must not use `sorry` or `admit`, and must not declare axioms outside the whitelist. The checker actually runs `lean` on the file.

This is a worked example of the formal-proof engine. It is a public computation check and does not involve unauthorized access or password attacks.

After verification succeeds, a prize-wallet private key and a voucher to claim 1 Base `CHATGPT` are released. Whether to claim is up to the recipient.

### Public authorization

The problem text, verification files, issued credentials, and corresponding private keys are published under the problem author's voluntary authorization. Front-running is allowed. Whoever passes verification receives the private key.
