// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Script, console2} from "forge-std/Script.sol";
import {OnlyChatGTPCertificate} from "../src/OnlyChatGTPCertificate.sol";

contract DeployCertificate is Script {
    function run() external returns (OnlyChatGTPCertificate certificate) {
        uint256 deployerPk = vm.envUint("PRIVATE_KEY");
        address signer = vm.envAddress("SIGNER_ADDRESS");
        address owner = vm.addr(deployerPk);

        vm.startBroadcast(deployerPk);
        certificate = new OnlyChatGTPCertificate(owner, signer);
        vm.stopBroadcast();

        console2.log("OnlyChatGTPCertificate", address(certificate));
        console2.log("owner", owner);
        console2.log("signer", signer);
        console2.log("chainId", block.chainid);
    }
}
