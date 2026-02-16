# Changelog

All notable changes to the tello-agent project are documented here.

## [0.1.0] - 2026-02-14

### Added
- FastMCP server (`server.py`) with streamable-http transport exposing 9 tools:
  - `takeoff` - take off and hover
  - `land` - land safely
  - `move` - fly in six directions (forward/back/left/right/up/down) by distance (20-500 cm)
  - `rotate` - rotate in place clockwise or counter-clockwise (1-360 degrees)
  - `flip` - acrobatic flip in four directions
  - `get_status` - battery, height, flight time, temperature, flying state
  - `get_attitude` - pitch, roll, yaw, barometer, TOF distance, velocity
  - `is_drone_online` - health check with battery level
  - `get_drone_info` - SDK version, serial number, WiFi signal
- Async Tello client (`tello_client.py`) wrapping djitellopy SDK with `asyncio.to_thread()` bridging
- ngrok tunnel integration (`tunnel.py`) for public MCP access via static free domain
- ERC-8004 on-chain registration (`register_agent.py`) on Ethereum Sepolia
  - IPFS metadata via Pinata
  - MCP tools declared manually (`auto_fetch=False`) due to SDK/streamable-http incompatibility
- On-chain metadata: `category=robot`, `robot_type=quadrotor`, `fleet_provider`, `fleet_domain`
- Robot agent discovery script (`discover_robot_agent.py`) with IPFS fallback for MCP tools
- Agent update script (`update_agent.py`) for modifying IPFS metadata and on-chain URI
- Metadata fix script (`fix_metadata.py`) for one-off on-chain key changes
- Ethereum wallet generator (`generate_wallet.py`) with `.env` integration
- Environment config via `.env` / `.env.example`

### Known Issues
- Tello auto-lands after 15 seconds of no commands; MCP server does not send keepalives
- In AP mode, computer loses internet access (no ngrok); use station mode for full functionality
- `agent0_sdk` EndpointCrawler does not support MCP streamable-http transport; tools must be set manually
- The Graph subgraph may lag behind on-chain state; discover script falls back to direct IPFS fetch
