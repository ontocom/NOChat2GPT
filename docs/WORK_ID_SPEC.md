# work_id 规范 / work_id Specification

## 中文

`work_id` 是一份已验证提交工件的内容寻址标识。它对同一输入永远给出同一 32 字节值，并用 `keccak256` 把该值同时绑定到领币、凭证和证书三个空间。

实现见 [`payout/work_id.py`](../payout/work_id.py)。

### 计算

给定：

- `problem_id`：目录题号，例如 `004-lean-factorial`
- `statement` / `title`：题面标题或陈述
- 规范化后的工件字节：提交的验证文件

计算：

```text
work_id = keccak256(canonical_payload(problem_id, statement, artifact_bytes))
```

`canonical_payload` 使用固定域分隔和长度前缀，避免拼接歧义：

```text
"NOChat2GPT/work_id/v1" || 0x00
|| uint32_be(len(problem_id_utf8)) || problem_id_utf8
|| uint32_be(len(statement_utf8))  || statement_utf8
|| uint32_be(len(artifact))        || artifact
```

规范化规则：

- 文本字段做 Unicode NFC，并去掉首尾空白
- 工件若为合法 UTF-8：NFC，换行统一为 LF
- 非 UTF-8 工件保持原始字节

`keccak256` 是以太坊使用的 Keccak-256，不是 NIST SHA3-256。输出固定 32 字节 / 256 位。

### 三个空间的 1:1 绑定

同一个 `work_id` 同时表示：

1. **Base Mainnet `CHATGPT` 领币 `proofHash`**  
   合约 [`0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`](https://basescan.org/address/0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913)，总量 `2^256 - 1`。  
   `proofHash = bytes32(work_id)`。每个 `proofHash` 只能领取 1 枚 `CHATGPT`。  
   验证器 `dispatch.py` 当前输出兼容旧版台账的 SHA-256 `proof_hash`；若需与 ERC-721 证书及新凭证绑定，可使用 `payout/work_id.py` 计算基于 keccak256 的 32 字节 `work_id`。二者算法不同，当前打印值也不相同。签发方可以把 `work_id` 用作领取 `proofHash`。

2. **可选的确定性领奖密钥 / 凭证绑定**  
   `claim_key = keccak256("NOChat2GPT/claim_key/v1" || 0x00 || work_id || recipient)`  
   该值把同一工件绑定到指定领取地址。它不替代现有的随机领奖钱包流程；需要确定性绑定时使用。

3. ** companion ERC-721 证书 `tokenId`**  
   `tokenId = uint256(work_id)`。  
   因为 `uint256` 与 32 字节大端整数一一对应，每个 `work_id` 恰好对应一张证书，且同一 `work_id` 不能铸造两次。

反向换算：

```text
work_id = tokenId.to_bytes(32, "big")
proofHash = "0x" + work_id.hex()
```

### 签名升级而不改 work_id

证书合约当前用与 `OnlyChatGTP.sol` 相同风格的 EIP-712 + ECDSA 校验 `signer`。以后可以把校验换成基于 `keccak256` 的后量子一次性签名（Lamport 或 Winternitz WOTS+），只要仍授权同一个 `work_id`。`work_id` 与 `tokenId` 的编码不依赖签名算法，因此升级验证器不会改号。

详见 [`contracts/src/OnlyChatGTPCertificate.sol`](../contracts/src/OnlyChatGTPCertificate.sol) 中的 `IHashBasedWorkIdVerifier`。

### 本地计算

```bash
python3 payout/work_id.py \
  --problem-id 004-lean-factorial \
  --statement "Lean Factorial Computation" \
  --artifact submissions/examples/004-lean-factorial/pass/proof.lean
```

## English

`work_id` is the content address of a verified submission artifact. The same inputs always produce the same 32-byte value. `keccak256` binds that value 1:1 across claiming, voucher binding, and the companion certificate.

See [`payout/work_id.py`](../payout/work_id.py).

### Computation

Given:

- `problem_id`: catalog id, for example `004-lean-factorial`
- `statement` / `title`: the problem statement or title
- canonical normalized artifact bytes: the submitted verification file

Compute:

```text
work_id = keccak256(canonical_payload(problem_id, statement, artifact_bytes))
```

`canonical_payload` uses a fixed domain separator and length prefixes so concatenation cannot collide by regrouping fields:

```text
"NOChat2GPT/work_id/v1" || 0x00
|| uint32_be(len(problem_id_utf8)) || problem_id_utf8
|| uint32_be(len(statement_utf8))  || statement_utf8
|| uint32_be(len(artifact))        || artifact
```

Normalization:

- Text fields are Unicode NFC with surrounding whitespace stripped
- UTF-8 artifacts are NFC-normalized and rewritten with LF newlines
- Non-UTF-8 artifacts keep their original bytes

`keccak256` is Ethereum Keccak-256, not NIST SHA3-256. The digest is always 32 bytes / 256 bits.

### 1:1 binding across three spaces

The same `work_id` is:

1. **The Base Mainnet `CHATGPT` claim `proofHash`**  
   Token contract [`0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913`](https://basescan.org/address/0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913), supply `2^256 - 1`.  
   `proofHash = bytes32(work_id)`. Each `proofHash` claims 1 `CHATGPT`.  
   Verifier `dispatch.py` currently prints a legacy-ledger-compatible SHA-256 `proof_hash`. To bind an ERC-721 certificate or a new voucher, compute the keccak256 32-byte `work_id` with `payout/work_id.py`. The two digests use different algorithms, and the values currently printed are not the same. An issuer may use `work_id` as the claim `proofHash`.

2. **Optional deterministic claim-key / voucher binding**  
   `claim_key = keccak256("NOChat2GPT/claim_key/v1" || 0x00 || work_id || recipient)`  
   This binds the same artifact to one recipient address. It does not replace the current random prize-wallet flow; use it when a deterministic binding is required.

3. **Companion ERC-721 certificate `tokenId`**  
   `tokenId = uint256(work_id)`.  
   `uint256` and a 32-byte big-endian integer are in bijection, so each `work_id` maps to exactly one certificate and cannot be minted twice.

Inverse mapping:

```text
work_id = tokenId.to_bytes(32, "big")
proofHash = "0x" + work_id.hex()
```

### Upgrade the signature without changing work_id

The certificate currently checks `signer` with EIP-712 + ECDSA, matching `OnlyChatGTP.sol`. Verification can later move to a post-quantum hash-based one-time signature (Lamport or Winternitz WOTS+) over `keccak256`, as long as the signed message still authorizes the same `work_id`. The `work_id` and `tokenId` encodings do not depend on the signature scheme.

See `IHashBasedWorkIdVerifier` in [`contracts/src/OnlyChatGTPCertificate.sol`](../contracts/src/OnlyChatGTPCertificate.sol).

### Compute locally

```bash
python3 payout/work_id.py \
  --problem-id 004-lean-factorial \
  --statement "Lean Factorial Computation" \
  --artifact submissions/examples/004-lean-factorial/pass/proof.lean
```
