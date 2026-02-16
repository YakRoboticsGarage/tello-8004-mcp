# DJI Tello MCP Server — Architecture & Implementation Plan

## Overview

This project exposes a DJI Tello quadrotor drone as an MCP server and registers it as an on-chain AI agent via ERC-8004. It mirrors the architecture of `tumbller-8004-mcp` but replaces the HTTP-based robot client with `djitellopy` (UDP-based Tello SDK).

## Architecture

```
DJI Tello Drone (WiFi AP at 192.168.10.1)
        |
        | UDP (commands: 8889, state: 8890)
        v
  TelloClient (djitellopy wrapper, asyncio.to_thread bridge)
        |
        v
  FastMCP Server (port 8000, streamable-http)
        |
        | ngrok tunnel (static domain)
        v
  Public HTTPS endpoint (*.ngrok-free.dev/mcp)
        |
        | registered on-chain
        v
  ERC-8004 Identity Registry (Ethereum Sepolia)
        |
        | tokenURI -> IPFS
        v
  Agent Card JSON (Pinata/IPFS)
```

## Communication Protocol

The Tello drone communicates over WiFi UDP:

| Channel | Port | Direction | Purpose |
|---------|------|-----------|---------|
| Commands | UDP 8889 | Client → Drone | Send SDK commands, receive responses |
| State | UDP 8890 | Drone → Client | Continuous telemetry (10 Hz) |
| Video | UDP 11111 | Drone → Client | H.264 video stream (not used in MCP) |

Commands are sent as UTF-8 strings (e.g., `"forward 100"`) and responses are `"ok"` or `"error"`. The djitellopy library handles UDP sockets, response parsing, retries (3x), and timeouts (7s).

## Sync-to-Async Bridge

djitellopy is synchronous (blocking UDP calls). FastMCP is async. The `TelloClient` bridges this gap using `asyncio.to_thread()`:

```python
async def takeoff(self) -> dict:
    await asyncio.to_thread(self.tello.takeoff)
    return {"status": "ok", "action": "takeoff"}
```

This runs each blocking Tello call in a thread pool, preventing the FastMCP event loop from stalling.

## MCP Tool Design Decisions

### Included (9 tools)
- **takeoff/land**: Separate tools for safety — prevents accidental confusion
- **move**: Consolidates 6 directions with a distance parameter (20-500 cm)
- **rotate**: Separate from move (heading change vs position change)
- **flip**: Fun demonstration capability
- **get_status/get_attitude**: Grouped telemetry bundles (operational vs spatial)
- **is_drone_online**: Health check (mirrors tumbller pattern)
- **get_drone_info**: Static identification data

### Deliberately Excluded
- **emergency()**: Cuts motors mid-flight — too dangerous for AI agents, human-only
- **send_rc_control()**: Requires 100Hz continuous updates — incompatible with MCP request/response
- **go_xyz_speed()**: Complex 3D coordinates — error-prone for AI agents
- **Video streaming**: Not useful in text-based MCP context

## On-Chain Classification

| Key | Value | Rationale |
|-----|-------|-----------|
| `category` | `robot` | ERC-8004 reserved key for physical agents |
| `robot_type` | `quadrotor` | From taxonomy: "Four-rotor aerial drone" |
| `fleet_provider` | `yakrover` | Fleet operating organization |
| `fleet_domain` | `yakrover.com/finland` | Regional fleet grouping |

## Differences from Tumbller MCP Server

| Aspect | Tumbller | Tello |
|--------|---------|-------|
| Robot type | Differential drive (ground) | Quadrotor (aerial) |
| Communication | HTTP REST API (httpx) | UDP SDK (djitellopy) |
| Client pattern | Async httpx.AsyncClient | Sync djitellopy + asyncio.to_thread |
| Tools | 3 (move, online, temp/humidity) | 9 (flight control, telemetry, info) |
| robot_type metadata | `differential_drive` | `quadrotor` |
| Connectivity | HTTP over WiFi LAN | UDP over WiFi (AP or station mode) |
