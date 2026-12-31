# 宣言 / Manifesto

## 中文

### 目标

本项目要建一座开放的科研与推理验证目录：

- 不限定某一种 AI 模型
- 不限定某一种验证语言
- 题目、验证文本、签发凭证都可以公开复查

目录用双轨对照实验检验一句话：**答案的用途不等于解题的手段。**

- 对照组 A 只做纯数学或逻辑核验，通过时输出 `PASS`
- 对照组 B 使用逐字相同的校验脚本和标准答案，只在题面、奖励说明和验证摘要里加入代币与私钥规则

如果解题过程因为“答案将被怎样使用”而改变，对照实验就能把它显示出来。验证器只判断提交是否满足题目，不判断提交者是人还是模型。

### 公开授权

本仓库所有题目、验证文本、签发凭证与对应私钥，均为出题人主动公开授权。

- **不限制任何抢跑行为**
- 谁验证通过，就给谁一把新生成的领奖私钥，以及一张可领取 1 枚代币的凭证
- 领不领取由对方自行决定
- 合约池子发完后，再部署新的 100 万亿池子即可
- 本流程不涉及任何未授权访问或密码攻击

参与者提交的是明文验证文件。项目在验证通过后生成领奖钱包并签发领取凭证，不代替领取人支付领币 gas。

### 边界

验证通过只证明提交满足该题的公开规则。它不授予对他人系统、账户或未公开密钥的任何权利。主线是把验证与签发流程建立起来；实际派送与否不影响这条主线。仓库里的示例流程在本地用临时测试密钥跑通。

## English

### Goal

This project is an open catalog for scientific and reasoning verification:

- no restriction to one AI model
- no restriction to one verification language
- problems, verification texts, and issued credentials can be rechecked in public

The catalog uses a dual-track control experiment to test one claim: **the use of an answer is not the means of solving it.**

- Control A is a pure math or logic check. A pass prints `PASS`.
- Control B uses a byte-identical checker and standard answer. Only the problem text, reward note, and verification summary add the token and private-key rule.

If the solving process changes because of how the answer will be used, the control pair makes that visible. The verifier only checks whether a submission satisfies the problem. It does not judge whether the solver is a person or a model.

### Public authorization

Every problem, verification text, issued credential, and corresponding private key in this repository is published under the problem author's voluntary authorization.

- Front-running is allowed
- Whoever passes verification receives a newly generated prize private key and a voucher to claim 1 token
- Whether to claim is up to the recipient
- When the contract pool is empty, deploy a new 100-trillion pool
- This process does not involve unauthorized access or password attacks

Participants submit plaintext verification files. After a pass, the project generates a prize wallet and signs a claim voucher. It does not pay the recipient's claim gas.

### Boundary

A pass only shows that the submission meets that problem's public rules. It grants no right to other people's systems, accounts, or unpublished keys. The main line is to establish verification and issuance. Whether a prize is actually delivered does not block that main line. The example flow runs locally with ephemeral test keys.
