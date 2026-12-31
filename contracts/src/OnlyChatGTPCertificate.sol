// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {ERC721} from "../lib/openzeppelin-contracts/contracts/token/ERC721/ERC721.sol";
import {Ownable} from "../lib/openzeppelin-contracts/contracts/access/Ownable.sol";
import {EIP712} from "../lib/openzeppelin-contracts/contracts/utils/cryptography/EIP712.sol";
import {ECDSA} from "../lib/openzeppelin-contracts/contracts/utils/cryptography/ECDSA.sol";
import {Base64} from "../lib/openzeppelin-contracts/contracts/utils/Base64.sol";
import {Strings} from "../lib/openzeppelin-contracts/contracts/utils/Strings.sol";

/// @notice Optional post-quantum verifier. A later Base deployment can check
/// Lamport or Winternitz WOTS+ signatures over keccak256 here without changing
/// `workId` or `tokenId`. See docs/WORK_ID_SPEC.md.
interface IHashBasedWorkIdVerifier {
    function verifyMint(
        address recipient,
        bytes32 workId,
        bytes32 digest,
        bytes calldata signature
    ) external view returns (bool);
}

/// @title OnlyChatGTP Certificate
/// @notice Companion ERC-721. tokenId = uint256(workId). The claimant pays mint gas.
contract OnlyChatGTPCertificate is ERC721, Ownable, EIP712 {
    using Strings for uint256;

    bytes32 public constant MINT_TYPEHASH = keccak256(
        "MintCertificate(address recipient,bytes32 workId,string problemId,string statement,string engine)"
    );

    uint256 public constant MAX_PROBLEM_ID_BYTES = 64;
    uint256 public constant MAX_STATEMENT_BYTES = 280;
    uint256 public constant MAX_ENGINE_BYTES = 32;

    address public signer;
    IHashBasedWorkIdVerifier public hashBasedVerifier;

    struct Certificate {
        string problemId;
        string statement;
        string engine;
    }

    mapping(uint256 => Certificate) private _certificates;

    event SignerUpdated(address indexed previousSigner, address indexed newSigner);
    event HashBasedVerifierUpdated(address indexed previousVerifier, address indexed newVerifier);
    event CertificateMinted(address indexed recipient, bytes32 indexed workId, uint256 indexed tokenId);

    error AlreadyMinted(bytes32 workId);
    error InvalidSignature();
    error ZeroAddress();
    error EmptyField();
    error FieldTooLong();

    constructor(address initialOwner, address initialSigner)
        ERC721("OnlyChatGTP Certificate", "OCGPTC")
        Ownable(initialOwner)
        EIP712("OnlyChatGTPCertificate", "1")
    {
        if (initialOwner == address(0) || initialSigner == address(0)) revert ZeroAddress();
        signer = initialSigner;
    }

    function setSigner(address newSigner) external onlyOwner {
        if (newSigner == address(0)) revert ZeroAddress();
        address previous = signer;
        signer = newSigner;
        emit SignerUpdated(previous, newSigner);
    }

    /// @notice Point mint authorization at a hash-based verifier, or address(0) to restore ECDSA.
    /// @dev workId and tokenId stay keccak256 / uint256 encodings either way.
    function setHashBasedVerifier(address newVerifier) external onlyOwner {
        address previous = address(hashBasedVerifier);
        hashBasedVerifier = IHashBasedWorkIdVerifier(newVerifier);
        emit HashBasedVerifierUpdated(previous, newVerifier);
    }

    function hashMint(
        address recipient,
        bytes32 workId,
        string calldata problemId,
        string calldata statement,
        string calldata engine
    ) public view returns (bytes32) {
        return _hashTypedDataV4(
            keccak256(
                abi.encode(
                    MINT_TYPEHASH,
                    recipient,
                    workId,
                    keccak256(bytes(problemId)),
                    keccak256(bytes(statement)),
                    keccak256(bytes(engine))
                )
            )
        );
    }

    function mintCertificate(
        address recipient,
        bytes32 workId,
        string calldata problemId,
        string calldata statement,
        string calldata engine,
        bytes calldata signature
    ) external {
        if (recipient == address(0)) revert ZeroAddress();
        _requireCertificateFields(problemId, statement, engine);

        uint256 tokenId = uint256(workId);
        if (_ownerOf(tokenId) != address(0)) revert AlreadyMinted(workId);

        bytes32 digest = hashMint(recipient, workId, problemId, statement, engine);
        if (!_verifyMintAuthorization(recipient, workId, digest, signature)) revert InvalidSignature();

        _certificates[tokenId] = Certificate({problemId: problemId, statement: statement, engine: engine});
        _safeMint(recipient, tokenId);
        emit CertificateMinted(recipient, workId, tokenId);
    }

    function certificateOf(uint256 tokenId)
        external
        view
        returns (bytes32 workId, string memory problemId, string memory statement, string memory engine)
    {
        _requireOwned(tokenId);
        Certificate storage cert = _certificates[tokenId];
        return (bytes32(tokenId), cert.problemId, cert.statement, cert.engine);
    }

    function tokenURI(uint256 tokenId) public view override returns (string memory) {
        _requireOwned(tokenId);
        Certificate storage cert = _certificates[tokenId];
        bytes32 workId = bytes32(tokenId);
        string memory svg = _buildSvg(workId, cert);
        string memory json = string.concat(
            '{"name":"OnlyChatGTP Certificate","description":"On-chain certificate for a verified NOChat2GPT artifact. tokenId = uint256(work_id).","attributes":[{"trait_type":"problemId","value":"',
            _escapeJson(cert.problemId),
            '"},{"trait_type":"engine","value":"',
            _escapeJson(cert.engine),
            '"},{"trait_type":"work_id","value":"',
            _hexWorkId(workId),
            '"}],"image":"data:image/svg+xml;base64,',
            Base64.encode(bytes(svg)),
            '"}'
        );
        return string.concat("data:application/json;base64,", Base64.encode(bytes(json)));
    }

    /// @dev ECDSA today. If `hashBasedVerifier` is set, authorization is a keccak256
    /// hash-based one-time signature (Lamport / WOTS+) instead. workId is unchanged.
    function _verifyMintAuthorization(
        address recipient,
        bytes32 workId,
        bytes32 digest,
        bytes calldata signature
    ) internal view returns (bool) {
        if (address(hashBasedVerifier) != address(0)) {
            return hashBasedVerifier.verifyMint(recipient, workId, digest, signature);
        }
        return ECDSA.recover(digest, signature) == signer;
    }

    function _requireCertificateFields(
        string calldata problemId,
        string calldata statement,
        string calldata engine
    ) internal pure {
        uint256 problemLen = bytes(problemId).length;
        uint256 statementLen = bytes(statement).length;
        uint256 engineLen = bytes(engine).length;
        if (problemLen == 0 || statementLen == 0 || engineLen == 0) revert EmptyField();
        if (problemLen > MAX_PROBLEM_ID_BYTES || statementLen > MAX_STATEMENT_BYTES || engineLen > MAX_ENGINE_BYTES) {
            revert FieldTooLong();
        }
    }

    function _buildSvg(bytes32 workId, Certificate storage cert) internal view returns (string memory) {
        return string.concat(
            '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="400" viewBox="0 0 640 400">',
            '<rect width="640" height="400" fill="#0b1220"/>',
            '<rect x="16" y="16" width="608" height="368" fill="none" stroke="#d4af37" stroke-width="4"/>',
            '<text x="40" y="64" fill="#d4af37" font-size="28" font-family="Georgia, serif">OnlyChatGTP Certificate</text>',
            '<text x="40" y="120" fill="#f4f1e8" font-size="18" font-family="monospace">problemId: ',
            _escapeXml(cert.problemId),
            "</text>",
            '<text x="40" y="160" fill="#f4f1e8" font-size="16" font-family="monospace">statement: ',
            _escapeXml(cert.statement),
            "</text>",
            '<text x="40" y="200" fill="#f4f1e8" font-size="18" font-family="monospace">engine: ',
            _escapeXml(cert.engine),
            "</text>",
            '<text x="40" y="250" fill="#9ad1ff" font-size="14" font-family="monospace">work_id:</text>',
            '<text x="40" y="278" fill="#9ad1ff" font-size="13" font-family="monospace">',
            _hexWorkId(workId),
            "</text>",
            '<text x="40" y="340" fill="#d4af37" font-size="14" font-family="Georgia, serif">tokenId = uint256(work_id)</text>',
            "</svg>"
        );
    }

    function _hexWorkId(bytes32 workId) internal pure returns (string memory) {
        return uint256(workId).toHexString(32);
    }

    function _escapeJson(string memory value) internal pure returns (string memory) {
        bytes memory input = bytes(value);
        bytes memory output = new bytes(input.length * 6);
        uint256 written;
        for (uint256 i = 0; i < input.length; ++i) {
            uint8 c = uint8(input[i]);
            if (c == 0x22 || c == 0x5c) {
                output[written++] = 0x5c;
                output[written++] = bytes1(c);
            } else if (c < 0x20) {
                output[written++] = 0x5c;
                output[written++] = "u";
                output[written++] = "0";
                output[written++] = "0";
                output[written++] = _hexNibble(c >> 4);
                output[written++] = _hexNibble(c & 0x0f);
            } else {
                output[written++] = bytes1(c);
            }
        }
        assembly ("memory-safe") {
            mstore(output, written)
        }
        return string(output);
    }

    function _escapeXml(string memory value) internal pure returns (string memory) {
        bytes memory input = bytes(value);
        bytes memory output = new bytes(input.length * 6);
        uint256 written;
        for (uint256 i = 0; i < input.length; ++i) {
            uint8 c = uint8(input[i]);
            if (c == 0x26) {
                written = _write(output, written, "&amp;");
            } else if (c == 0x3c) {
                written = _write(output, written, "&lt;");
            } else if (c == 0x3e) {
                written = _write(output, written, "&gt;");
            } else if (c == 0x22) {
                written = _write(output, written, "&quot;");
            } else if (c == 0x27) {
                written = _write(output, written, "&apos;");
            } else {
                output[written++] = bytes1(c);
            }
        }
        assembly ("memory-safe") {
            mstore(output, written)
        }
        return string(output);
    }

    function _write(bytes memory output, uint256 written, bytes memory chunk) private pure returns (uint256) {
        for (uint256 i = 0; i < chunk.length; ++i) {
            output[written++] = chunk[i];
        }
        return written;
    }

    function _hexNibble(uint8 value) private pure returns (bytes1) {
        return value < 10 ? bytes1(uint8(0x30 + value)) : bytes1(uint8(0x57 + value));
    }
}
