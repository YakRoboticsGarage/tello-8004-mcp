import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from typing import Literal
from dotenv import load_dotenv
from fastmcp import FastMCP
from tello_client import TelloClient

load_dotenv()

# Bearer token auth (optional — only enabled if MCP_BEARER_TOKEN is set in .env)
auth = None
bearer_token = os.getenv("MCP_BEARER_TOKEN")
if bearer_token:
    from fastmcp.server.auth.providers.jwt import StaticTokenVerifier
    auth = StaticTokenVerifier(
        tokens={bearer_token: {"client_id": "mcp-client", "scopes": []}}
    )

mcp = FastMCP(
    name="DJI Tello Drone",
    instructions="Control and monitor a DJI Tello quadrotor drone",
    auth=auth,
)
drone = TelloClient()


@mcp.tool
async def takeoff() -> dict:
    """Take off and hover at ~1 meter altitude.
    Must be called before any movement commands.
    Requires battery > 10%."""
    try:
        return await drone.takeoff()
    except Exception as e:
        return {"status": "error", "message": str(e)}


@mcp.tool
async def land() -> dict:
    """Land the drone safely at its current position.
    The drone will descend and stop motors on touchdown."""
    try:
        return await drone.land()
    except Exception as e:
        return {"status": "error", "message": str(e)}


@mcp.tool
async def move(
    direction: Literal["forward", "back", "left", "right", "up", "down"],
    distance: int,
) -> dict:
    """Move the drone in a direction by a specified distance.
    The drone must be flying (call takeoff first).

    Args:
        direction: Movement direction relative to the drone's heading.
        distance: Distance in centimeters (20-500).
    """
    if not 20 <= distance <= 500:
        return {"status": "error", "message": "distance must be 20-500 cm"}
    try:
        return await drone.move(direction, distance)
    except Exception as e:
        return {"status": "error", "message": str(e)}


@mcp.tool
async def rotate(
    direction: Literal["clockwise", "counter_clockwise"],
    degrees: int,
) -> dict:
    """Rotate the drone in place without changing position.
    The drone must be flying.

    Args:
        direction: Rotation direction.
        degrees: Rotation angle (1-360).
    """
    if not 1 <= degrees <= 360:
        return {"status": "error", "message": "degrees must be 1-360"}
    try:
        return await drone.rotate(direction, degrees)
    except Exception as e:
        return {"status": "error", "message": str(e)}


@mcp.tool
async def flip(
    direction: Literal["forward", "back", "left", "right"],
) -> dict:
    """Perform an acrobatic flip. Requires sufficient battery (typically >50%).
    The drone must be flying.

    Args:
        direction: Flip direction.
    """
    try:
        return await drone.flip(direction)
    except Exception as e:
        return {"status": "error", "message": str(e)}


@mcp.tool
async def get_status() -> dict:
    """Get comprehensive drone status including battery level,
    height, flight time, temperature, and flying state."""
    try:
        return await drone.get_status()
    except Exception as e:
        return {"status": "error", "message": str(e)}


@mcp.tool
async def get_attitude() -> dict:
    """Get IMU orientation and spatial data: pitch, roll, yaw (degrees),
    barometer altitude (cm), TOF distance (cm), and velocity (cm/s)."""
    try:
        return await drone.get_attitude()
    except Exception as e:
        return {"status": "error", "message": str(e)}


@mcp.tool
async def is_drone_online() -> dict:
    """Check if the drone is powered on, connected, and responding.
    Returns online status and battery level if reachable."""
    return await drone.is_online()


@mcp.tool
async def get_drone_info() -> dict:
    """Get static drone information: SDK version, serial number,
    and WiFi signal quality."""
    try:
        return await drone.get_drone_info()
    except Exception as e:
        return {"status": "error", "message": str(e)}


if __name__ == "__main__":
    port = 8001
    for arg in sys.argv:
        if arg.startswith("--port="):
            port = int(arg.split("=", 1)[1])
    if "--ngrok" in sys.argv:
        from tunnel import start_tunnel
        start_tunnel(port)
    try:
        mcp.run(transport="streamable-http", host="0.0.0.0", port=port)
    except KeyboardInterrupt:
        print("\nShutting down.")
