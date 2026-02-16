# tello-agent

Register a DJI Tello drone as an on-chain AI agent using [ERC-8004](https://eips.ethereum.org/EIPS/eip-8004) and expose its capabilities via MCP.

This project wraps a DJI Tello quadrotor drone's UDP SDK as an MCP server and registers it on Ethereum Sepolia so other agents can discover and interact with it.

## Architecture

```
Claude / AI Client
        |
        | MCP (streamable-http)
        v
  FastMCP Server (port 8000)
        |
        | ngrok tunnel
        v
  Public URL (*.ngrok-free.dev/mcp)
        |
        | registered on-chain
        v
  ERC-8004 Identity Registry (Sepolia)
        |
        | tokenURI -> IPFS
        v
  Agent Card JSON (Pinata/IPFS)
```

## Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager
- A DJI Tello drone (connected via WiFi)
- Sepolia ETH for gas (free from [faucet](https://www.alchemy.com/faucets/ethereum-sepolia))
- [Pinata](https://www.pinata.cloud/) account (free tier) for IPFS uploads
- [ngrok](https://ngrok.com/) account (free tier) for public tunnel

## Quick Start

### 1. Clone and install

```bash
git clone <repo-url>
cd tello-agent
uv sync --prerelease=allow
```

> `--prerelease=allow` is required because `agent0_sdk` depends on `ipfshttpclient>=0.8.0a2`.

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your values:

| Variable | Description |
|----------|-------------|
| `TELLO_HOST` | Drone IP address (default: `192.168.10.1` for AP mode) |
| `NGROK_AUTHTOKEN` | From [ngrok dashboard](https://dashboard.ngrok.com/get-started/your-authtoken) |
| `NGROK_DOMAIN` | Free static domain from [ngrok domains](https://dashboard.ngrok.com/domains) |
| `RPC_URL` | Ethereum Sepolia RPC (default: `https://ethereum-sepolia-rpc.publicnode.com`) |
| `WALLET_ADDRESS` | Your Ethereum address (auto-generated in step 3) |
| `SIGNER_PVT_KEY` | Private key for signing transactions (auto-generated in step 3) |
| `PINATA_JWT` | JWT token from [Pinata API Keys](https://app.pinata.cloud/developers/api-keys) |

### 3. Generate a wallet

```bash
uv run python src/generate_wallet.py --new
```

This creates an Ethereum keypair and saves it to `.env`. Fund it with Sepolia ETH from a faucet.

### 4. Start the MCP server

Connect to the Tello's WiFi hotspot (`TELLO-XXXXXX`), then:

```bash
# Local only (for testing with Claude Code)
uv run python src/server.py

# With ngrok tunnel (for public access and registration)
uv run python src/server.py --ngrok
```

The server runs on `http://localhost:8000/mcp` using MCP streamable-http transport.

### 5. Test with Claude Code

Add the MCP server to Claude Code:

```bash
claude mcp add --transport http tello http://localhost:8000/mcp
```

Then in a Claude Code session, ask Claude to check drone status, take off, move, or land.

### 6. Register on ERC-8004

With the MCP server running (with `--ngrok`):

```bash
uv run python src/register_agent.py
```

This will:
1. Create an agent with name, description, and MCP endpoint
2. Declare MCP tools: `takeoff`, `land`, `move`, `rotate`, `flip`, `get_status`, `get_attitude`, `is_drone_online`, `get_drone_info`
3. Set on-chain metadata: `category=robot`, `robot_type=quadrotor`, `fleet_provider`, `fleet_domain`
4. Upload the agent card JSON to IPFS via Pinata
5. Mint an ERC-721 NFT on the Identity Registry and set the tokenURI to the IPFS hash

### 7. Discover registered robots

```bash
uv run python src/discover_robot_agent.py
```

Searches all agents with `category=robot` metadata on Sepolia and displays their tools and fleet info.

## MCP Tools

| Tool | Parameters | Description |
|------|-----------|-------------|
| `takeoff` | — | Take off and hover at ~1m altitude |
| `land` | — | Land safely at current position |
| `move` | `direction` (forward/back/left/right/up/down), `distance` (20-500 cm) | Move in a direction |
| `rotate` | `direction` (clockwise/counter_clockwise), `degrees` (1-360) | Rotate in place |
| `flip` | `direction` (forward/back/left/right) | Acrobatic flip (needs >50% battery) |
| `get_status` | — | Battery %, height, flight time, temperature, flying state |
| `get_attitude` | — | Pitch, roll, yaw, barometer, TOF distance, velocity |
| `is_drone_online` | — | Health check with battery level |
| `get_drone_info` | — | SDK version, serial number, WiFi signal |

## WiFi Connectivity

**AP Mode (default):** The Tello creates its own WiFi hotspot (`TELLO-XXXXXX`). Connect your computer to it. The drone is at `192.168.10.1`. Note: your computer will have no internet access in this mode, so ngrok won't work.

**Station Mode (Tello EDU only):** The drone joins your existing WiFi network. Use the `station-control.py setup` script from the [fly-beyond](../fly-beyond) project to configure this. Set `TELLO_HOST` in `.env` to the drone's DHCP-assigned IP.

## Updating an Existing Registration

To update the IPFS metadata or MCP tools after registration:

```bash
uv run python src/update_agent.py
```

To fix on-chain metadata keys separately (avoids nonce issues):

```bash
uv run python src/fix_metadata.py
```

## Project Structure

```
src/
  server.py                 # FastMCP server with drone tools
  tello_client.py           # Async wrapper around djitellopy SDK
  tunnel.py                 # ngrok tunnel helper
  register_agent.py         # ERC-8004 registration (first time)
  update_agent.py           # Update existing registration
  fix_metadata.py           # Fix on-chain metadata keys
  discover_robot_agent.py   # Find registered robot agents
  generate_wallet.py        # Ethereum wallet generator
docs/
  PLAN.md                   # Architecture and implementation plan
  CHANGELOG.md              # Release notes
```

## Known Limitations

- **WiFi exclusivity**: In AP mode, the computer must be on the Tello's WiFi, losing internet access. Use station mode for simultaneous internet + drone control.
- **Auto-landing**: The Tello auto-lands after 15 seconds of no commands. The MCP server does not send keepalive packets, so the drone will land if the AI agent pauses too long between commands.
- **UDP port conflicts**: Only one process can bind to the Tello's UDP ports (8889, 8890) at a time. Don't run other Tello scripts simultaneously.
- **SDK auto-discovery broken**: The `agent0_sdk` EndpointCrawler doesn't support MCP streamable-http transport. Tools must be declared manually via `mcp_ep.meta["mcpTools"]` with `auto_fetch=False`.
- **Subgraph indexing delay**: The Graph may take time to re-index after on-chain updates. The discover script falls back to direct IPFS fetch for MCP tools.

## Links

- [ERC-8004 Specification](https://eips.ethereum.org/EIPS/eip-8004)
- [8004scan Best Practices](https://best-practices.8004scan.io)
- [agent0_sdk](https://pypi.org/project/agent0-sdk/)
- [FastMCP](https://pypi.org/project/fastmcp/)
- [MCP Specification](https://spec.modelcontextprotocol.io)
- [djitellopy](https://github.com/damiafuentes/DJITelloPy)
