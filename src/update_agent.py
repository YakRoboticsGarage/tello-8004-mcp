"""Update the existing Tello agent registration.

Loads the agent by ID, ensures MCP tools are set,
re-uploads to IPFS, and updates the on-chain tokenURI.

NOTE: Replace AGENT_ID with the actual agent ID from registration output.
"""

import os
from dotenv import load_dotenv
from agent0_sdk import SDK
from agent0_sdk.core.models import EndpointType

load_dotenv()

sdk = SDK(
    chainId=11155111,
    rpcUrl=os.environ["RPC_URL"],
    signer=os.environ["SIGNER_PVT_KEY"],
    ipfs="pinata",
    pinataJwt=os.environ["PINATA_JWT"],
)

AGENT_ID = "11155111:REPLACE_ME"  # TODO: Replace with actual agent ID after registration

print(f"Loading agent {AGENT_ID}...")
agent = sdk.loadAgent(AGENT_ID)

print(f"  Name: {agent.name}")
print(f"  MCP endpoint: {agent.mcpEndpoint}")
print(f"  Current tools: {agent.mcpTools}")

# Fix the MCP endpoint: set tools manually
ngrok_domain = os.environ["NGROK_DOMAIN"]
agent.setMCP(f"https://{ngrok_domain}/mcp", auto_fetch=False)

mcp_ep = next(ep for ep in agent.registration_file.endpoints if ep.type == EndpointType.MCP)
mcp_ep.meta["mcpTools"] = [
    "takeoff", "land", "move", "rotate", "flip",
    "get_status", "get_attitude", "is_drone_online", "get_drone_info",
]

print(f"\n  Updated tools: {mcp_ep.meta['mcpTools']}")

# Set on-chain metadata
agent.setMetadata({
    "category": "robot",
    "robot_type": "quadrotor",
    "fleet_provider": "yakrover",
    "fleet_domain": "yakrover.com/finland",
})

print("  Metadata: category=robot, robot_type=quadrotor")

# Re-upload to IPFS and update on-chain URI + metadata
print("\nSubmitting update transaction...")
tx_handle = agent.registerIPFS()
print(f"Transaction submitted: {tx_handle.tx_hash}")

print("Waiting for transaction to be mined...")
mined = tx_handle.wait_mined(timeout=120)
reg_file = mined.result

print(f"\nAgent updated!")
print(f"  Agent ID:  {reg_file.agentId}")
print(f"  Agent URI: {reg_file.agentURI}")
print(f"  MCP tools: {agent.mcpTools}")
