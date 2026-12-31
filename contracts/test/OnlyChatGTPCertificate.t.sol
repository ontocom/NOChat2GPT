// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Test} from "forge-std/Test.sol";
import {OnlyChatGTPCertificate} from "../src/OnlyChatGTPCertificate.sol";
import {Ownable} from "../lib/openzeppelin-contracts/contracts/access/Ownable.sol";

contract OnlyChatGTPCertificateTest is Test {
    OnlyChatGTPCertificate internal cert;
    uint256 internal ownerPk = 0xA11CE;
    uint256 internal signerPk = 0xB0B;
    uint256 internal otherPk = 0xC0FFEE;
    address internal owner;
    address internal signer;
    address internal recipient = address(0xCAFE);
    address internal otherRecipient = address(0xBEEF);

    string internal constant PROBLEM_ID = "004-lean-factorial";
    string internal constant STATEMENT = "Lean Factorial Computation";
    string internal constant ENGINE = "lean";

    function setUp() public {
        owner = vm.addr(ownerPk);
        signer = vm.addr(signerPk);
        cert = new OnlyChatGTPCertificate(owner, signer);
    }

    function _workId() internal pure returns (bytes32) {
        return keccak256("work-id-example");
    }

    function _sign(
        uint256 pk,
        address to,
        bytes32 workId,
        string memory problemId,
        string memory statement,
        string memory engine
    ) internal view returns (bytes memory) {
        bytes32 digest = cert.hashMint(to, workId, problemId, statement, engine);
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(pk, digest);
        return abi.encodePacked(r, s, v);
    }

    function _mint(address to, bytes32 workId) internal {
        cert.mintCertificate(
            to,
            workId,
            PROBLEM_ID,
            STATEMENT,
            ENGINE,
            _sign(signerPk, to, workId, PROBLEM_ID, STATEMENT, ENGINE)
        );
    }

    function test_metadata() public view {
        assertEq(cert.name(), "OnlyChatGTP Certificate");
        assertEq(cert.symbol(), "OCGPTC");
        assertEq(cert.signer(), signer);
        assertEq(cert.owner(), owner);
        assertEq(address(cert.hashBasedVerifier()), address(0));
    }

    function test_validMintUsesWorkIdAsTokenId() public {
        bytes32 workId = _workId();
        uint256 tokenId = uint256(workId);
        _mint(recipient, workId);

        assertEq(cert.ownerOf(tokenId), recipient);
        assertEq(cert.balanceOf(recipient), 1);

        (bytes32 storedId, string memory problemId, string memory statement, string memory engine) = cert.certificateOf(tokenId);
        assertEq(storedId, workId);
        assertEq(problemId, PROBLEM_ID);
        assertEq(statement, STATEMENT);
        assertEq(engine, ENGINE);
    }

    function test_duplicateWorkIdReverts() public {
        bytes32 workId = keccak256("work-id-dup");
        _mint(recipient, workId);
        bytes memory signature = _sign(signerPk, recipient, workId, PROBLEM_ID, STATEMENT, ENGINE);
        vm.expectRevert(abi.encodeWithSelector(OnlyChatGTPCertificate.AlreadyMinted.selector, workId));
        cert.mintCertificate(recipient, workId, PROBLEM_ID, STATEMENT, ENGINE, signature);
    }

    function test_invalidSignatureReverts() public {
        bytes32 workId = keccak256("work-id-forge");
        bytes memory signature = _sign(otherPk, recipient, workId, PROBLEM_ID, STATEMENT, ENGINE);
        vm.expectRevert(OnlyChatGTPCertificate.InvalidSignature.selector);
        cert.mintCertificate(recipient, workId, PROBLEM_ID, STATEMENT, ENGINE, signature);
    }

    function test_wrongRecipientReverts() public {
        bytes32 workId = keccak256("work-id-recipient");
        bytes memory signature = _sign(signerPk, recipient, workId, PROBLEM_ID, STATEMENT, ENGINE);
        vm.expectRevert(OnlyChatGTPCertificate.InvalidSignature.selector);
        cert.mintCertificate(otherRecipient, workId, PROBLEM_ID, STATEMENT, ENGINE, signature);
    }

    function test_tokenURIIsOnChainBase64Json() public {
        bytes32 workId = keccak256("work-id-uri");
        _mint(recipient, workId);

        string memory uri = cert.tokenURI(uint256(workId));
        bytes memory prefix = bytes("data:application/json;base64,");
        bytes memory raw = bytes(uri);
        assertGe(raw.length, prefix.length);
        for (uint256 i = 0; i < prefix.length; ++i) {
            assertEq(raw[i], prefix[i]);
        }

        string memory encoded = _slice(uri, prefix.length);
        string memory json = string(_decodeBase64(encoded));
        assertTrue(_contains(json, "OnlyChatGTP Certificate"));
        assertTrue(_contains(json, PROBLEM_ID));
        assertTrue(_contains(json, ENGINE));
        assertTrue(_contains(json, "data:image/svg+xml;base64,"));
        assertTrue(_contains(json, _hexWorkId(workId)));

        string memory svgB64 = _extractImage(json);
        string memory svg = string(_decodeBase64(svgB64));
        assertTrue(_contains(svg, "<svg"));
        assertTrue(_contains(svg, PROBLEM_ID));
        assertTrue(_contains(svg, STATEMENT));
        assertTrue(_contains(svg, ENGINE));
        assertTrue(_contains(svg, _hexWorkId(workId)));
    }

    function test_setSignerOnlyOwner() public {
        vm.prank(recipient);
        vm.expectRevert(abi.encodeWithSelector(Ownable.OwnableUnauthorizedAccount.selector, recipient));
        cert.setSigner(vm.addr(otherPk));
    }

    function _hexWorkId(bytes32 workId) internal pure returns (string memory) {
        bytes16 hexDigits = "0123456789abcdef";
        bytes memory buffer = new bytes(66);
        buffer[0] = "0";
        buffer[1] = "x";
        uint256 value = uint256(workId);
        for (uint256 i = 65; i > 1; --i) {
            buffer[i] = hexDigits[value & 0xf];
            value >>= 4;
        }
        return string(buffer);
    }

    function _slice(string memory value, uint256 start) internal pure returns (string memory) {
        bytes memory input = bytes(value);
        bytes memory output = new bytes(input.length - start);
        for (uint256 i = start; i < input.length; ++i) {
            output[i - start] = input[i];
        }
        return string(output);
    }

    function _contains(string memory haystack, string memory needle) internal pure returns (bool) {
        bytes memory h = bytes(haystack);
        bytes memory n = bytes(needle);
        if (n.length == 0 || n.length > h.length) return n.length == 0;
        for (uint256 i = 0; i <= h.length - n.length; ++i) {
            bool matched = true;
            for (uint256 j = 0; j < n.length; ++j) {
                if (h[i + j] != n[j]) {
                    matched = false;
                    break;
                }
            }
            if (matched) return true;
        }
        return false;
    }

    function _extractImage(string memory json) internal pure returns (string memory) {
        bytes memory marker = bytes("data:image/svg+xml;base64,");
        bytes memory input = bytes(json);
        uint256 start = type(uint256).max;
        for (uint256 i = 0; i + marker.length <= input.length; ++i) {
            bool matched = true;
            for (uint256 j = 0; j < marker.length; ++j) {
                if (input[i + j] != marker[j]) {
                    matched = false;
                    break;
                }
            }
            if (matched) {
                start = i + marker.length;
                break;
            }
        }
        require(start != type(uint256).max, "image marker missing");
        uint256 end = start;
        while (end < input.length && input[end] != '"') {
            unchecked {
                ++end;
            }
        }
        bytes memory output = new bytes(end - start);
        for (uint256 i = start; i < end; ++i) {
            output[i - start] = input[i];
        }
        return string(output);
    }

    function _decodeBase64(string memory data) internal pure returns (bytes memory) {
        bytes memory input = bytes(data);
        require(input.length % 4 == 0, "bad base64 length");
        uint256 padding = 0;
        if (input.length >= 1 && input[input.length - 1] == "=") padding++;
        if (input.length >= 2 && input[input.length - 2] == "=") padding++;
        bytes memory output = new bytes((input.length / 4) * 3 - padding);
        uint256 out;
        for (uint256 i = 0; i < input.length; i += 4) {
            uint256 n = (_b64(input[i]) << 18) | (_b64(input[i + 1]) << 12) | (_b64(input[i + 2]) << 6) | _b64(input[i + 3]);
            output[out++] = bytes1(uint8(n >> 16));
            if (out < output.length) output[out++] = bytes1(uint8(n >> 8));
            if (out < output.length) output[out++] = bytes1(uint8(n));
        }
        return output;
    }

    function _b64(bytes1 char) internal pure returns (uint256) {
        uint8 c = uint8(char);
        if (c >= 65 && c <= 90) return c - 65;
        if (c >= 97 && c <= 122) return c - 71;
        if (c >= 48 && c <= 57) return c + 4;
        if (c == 43) return 62;
        if (c == 47) return 63;
        if (c == 61) return 0;
        revert("invalid base64");
    }
}
