// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Test} from "forge-std/Test.sol";
import {OnlyChatGTP} from "../src/OnlyChatGTP.sol";
import {Ownable} from "../lib/openzeppelin-contracts/contracts/access/Ownable.sol";

contract OnlyChatGTPTest is Test {
    OnlyChatGTP internal token;
    uint256 internal ownerPk = 0xA11CE;
    uint256 internal signerPk = 0xB0B;
    uint256 internal otherPk = 0xC0FFEE;
    address internal owner;
    address internal signer;
    address internal recipient = address(0xCAFE);

    function setUp() public {
        owner = vm.addr(ownerPk);
        signer = vm.addr(signerPk);
        token = new OnlyChatGTP(owner, signer);
    }

    function _sign(uint256 pk, address to, bytes32 proofHash) internal view returns (bytes memory) {
        bytes32 digest = token.hashClaim(to, proofHash);
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(pk, digest);
        return abi.encodePacked(r, s, v);
    }

    function test_metadataAndSupply() public view {
        assertEq(token.name(), "CHATGPT");
        assertEq(token.symbol(), "CHATGPT");
        assertEq(token.decimals(), 18);
        assertEq(token.totalSupply(), type(uint256).max);
        assertEq(token.balanceOf(address(token)), token.totalSupply());
        assertEq(token.signer(), signer);
        assertEq(token.owner(), owner);
    }

    function test_claimTransfersOneToken() public {
        bytes32 proofHash = keccak256("proof-1");
        token.claim(recipient, proofHash, _sign(signerPk, recipient, proofHash));
        assertEq(token.balanceOf(recipient), 1 * 10 ** 18);
        assertTrue(token.claimed(proofHash));
    }

    function test_duplicateProofHashReverts() public {
        bytes32 proofHash = keccak256("proof-dup");
        bytes memory signature = _sign(signerPk, recipient, proofHash);
        token.claim(recipient, proofHash, signature);
        vm.expectRevert(abi.encodeWithSelector(OnlyChatGTP.AlreadyClaimed.selector, proofHash));
        token.claim(recipient, proofHash, signature);
    }

    function test_forgedSignatureReverts() public {
        bytes32 proofHash = keccak256("proof-forge");
        bytes memory signature = _sign(otherPk, recipient, proofHash);
        vm.expectRevert(OnlyChatGTP.InvalidSignature.selector);
        token.claim(recipient, proofHash, signature);
    }

    function test_setSignerOnlyOwner() public {
        vm.prank(recipient);
        vm.expectRevert(abi.encodeWithSelector(Ownable.OwnableUnauthorizedAccount.selector, recipient));
        token.setSigner(vm.addr(otherPk));
    }

    function test_setSignerRotatesAndOldSignatureFails() public {
        address newSigner = vm.addr(otherPk);
        vm.prank(owner);
        token.setSigner(newSigner);
        assertEq(token.signer(), newSigner);

        bytes32 proofHash = keccak256("proof-rotate");
        bytes memory oldSignature = _sign(signerPk, recipient, proofHash);
        bytes memory newSignature = _sign(otherPk, recipient, proofHash);
        vm.expectRevert(OnlyChatGTP.InvalidSignature.selector);
        token.claim(recipient, proofHash, oldSignature);

        token.claim(recipient, proofHash, newSignature);
        assertEq(token.balanceOf(recipient), 1 * 10 ** 18);
    }
}
