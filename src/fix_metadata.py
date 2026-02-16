"""Fix on-chain metadata: ensure category=robot is set.

One-time migration script. Safe to run multiple times.

NOTE: Replace AGENT_ID_INT with the actual integer agent ID after registration.
"""

import os
from dotenv import load_dotenv
from agent0_sdk import SDK

load_dotenv()

sdk = SDK(
    chainId=11155111,
    rpcUrl=os.environ["RPC_URL"],
    signer=os.environ["SIGNER_PVT_KEY"],
)

AGENT_ID_INT = 0  # TODO: Replace with actual integer agent ID after registration

# Read current values
category = sdk.identity_registry.functions.getMetadata(AGENT_ID_INT, "category").call()
robot_type = sdk.identity_registry.functions.getMetadata(AGENT_ID_INT, "robot_type").call()
print(f"Current on-chain metadata:")
print(f"  category   = {category.decode() if category else '(empty)'}")
print(f"  robot_type = {robot_type.decode() if robot_type else '(empty)'}")

# Set category=robot
if category != b"robot":
    print("\nSetting category=robot...")
    tx = sdk.web3_client.transact_contract(
        sdk.identity_registry, "setMetadata", AGENT_ID_INT, "category", b"robot"
    )
    sdk.web3_client.wait_for_transaction(tx, timeout=60)
    print(f"  Done (tx: {tx})")
else:
    print("\n  category=robot already set, skipping.")

# Set robot_type=quadrotor
if robot_type != b"quadrotor":
    print("Setting robot_type=quadrotor...")
    tx = sdk.web3_client.transact_contract(
        sdk.identity_registry, "setMetadata", AGENT_ID_INT, "robot_type", b"quadrotor"
    )
    sdk.web3_client.wait_for_transaction(tx, timeout=60)
    print(f"  Done (tx: {tx})")
else:
    print("  robot_type=quadrotor already set, skipping.")

# Verify
new_cat = sdk.identity_registry.functions.getMetadata(AGENT_ID_INT, "category").call()
new_type = sdk.identity_registry.functions.getMetadata(AGENT_ID_INT, "robot_type").call()
print(f"\nVerification:")
print(f"  category   = {new_cat.decode() if new_cat else '(empty)'}")
print(f"  robot_type = {new_type.decode() if new_type else '(empty)'}")
