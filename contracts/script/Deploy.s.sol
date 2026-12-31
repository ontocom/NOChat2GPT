// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Script, console2} from "forge-std/Script.sol";
import {OnlyChatGTP} from "../src/OnlyChatGTP.sol";

contract Deploy is Script {
    function run() external returns (OnlyChatGTP token) {
        uint256 deployerPk = vm.envUint("PRIVATE_KEY");
        address signer = vm.envAddress("SIGNER_ADDRESS");
        address owner = vm.addr(deployerPk);

        vm.startBroadcast(deployerPk);
        token = new OnlyChatGTP(owner, signer);
        vm.stopBroadcast();

        console2.log("CHATGPT", address(token));
        console2.log("owner", owner);
        console2.log("signer", signer);
        console2.log("chainId", block.chainid);
    }
}
