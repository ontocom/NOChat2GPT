// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {ERC20} from "../lib/openzeppelin-contracts/contracts/token/ERC20/ERC20.sol";
import {Ownable} from "../lib/openzeppelin-contracts/contracts/access/Ownable.sol";
import {EIP712} from "../lib/openzeppelin-contracts/contracts/utils/cryptography/EIP712.sol";
import {ECDSA} from "../lib/openzeppelin-contracts/contracts/utils/cryptography/ECDSA.sol";

/// @title CHATGPT
/// @notice Fixed-supply Base ERC-20. A valid maintainer EIP-712 signature claims 1 token.
contract OnlyChatGTP is ERC20, Ownable, EIP712 {
    uint256 public constant CLAIM_AMOUNT = 1 * 10 ** 18;
    uint256 public constant MAX_SUPPLY = type(uint256).max;

    bytes32 public constant CLAIM_TYPEHASH = keccak256("Claim(address recipient,bytes32 proofHash)");

    address public signer;
    mapping(bytes32 => bool) public claimed;

    event SignerUpdated(address indexed previousSigner, address indexed newSigner);
    event Claimed(address indexed recipient, bytes32 indexed proofHash, uint256 amount);

    error AlreadyClaimed(bytes32 proofHash);
    error InvalidSignature();
    error ZeroAddress();

    constructor(address initialOwner, address initialSigner)
        ERC20("CHATGPT", "CHATGPT")
        Ownable(initialOwner)
        EIP712("CHATGPT", "1")
    {
        if (initialOwner == address(0) || initialSigner == address(0)) revert ZeroAddress();
        signer = initialSigner;
        _mint(address(this), MAX_SUPPLY);
    }

    function decimals() public pure override returns (uint8) {
        return 18;
    }

    function setSigner(address newSigner) external onlyOwner {
        if (newSigner == address(0)) revert ZeroAddress();
        address previous = signer;
        signer = newSigner;
        emit SignerUpdated(previous, newSigner);
    }

    function hashClaim(address recipient, bytes32 proofHash) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(CLAIM_TYPEHASH, recipient, proofHash)));
    }

    function claim(address recipient, bytes32 proofHash, bytes calldata signature) external {
        if (recipient == address(0)) revert ZeroAddress();
        if (claimed[proofHash]) revert AlreadyClaimed(proofHash);

        address recovered = ECDSA.recover(hashClaim(recipient, proofHash), signature);
        if (recovered != signer) revert InvalidSignature();

        claimed[proofHash] = true;
        _transfer(address(this), recipient, CLAIM_AMOUNT);
        emit Claimed(recipient, proofHash, CLAIM_AMOUNT);
    }
}
