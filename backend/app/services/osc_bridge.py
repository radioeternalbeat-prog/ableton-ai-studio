"""OSC Bridge for real-time communication with Ableton Live 12.

Uses AbletonOSC Remote Script to expose the Live Object Model (LOM)
via Open Sound Control protocol.
"""
import asyncio
from typing import Any, Callable, Dict, List, Optional, Tuple
from pythonosc import udp_client, osc_server, dispatcher
from loguru import logger


class AbletonOSCBridge:
    """Manages bidirectional OSC communication with Ableton Live 12.

    This bridge connects to AbletonOSC Remote Script which exposes
    the entire Live Object Model (LOM) API via OSC.

    Communication:
        Send to Ableton: UDP port 11000 (default)
        Receive from Ableton: UDP port 11001 (default)
    """

    def __init__(
        self,
        host: str = "127.0.0.1",
        send_port: int = 11000,
        receive_port: int = 11001,
    ):
        self.host = host
        self.send_port = send_port
        self.receive_port = receive_port
        self._client: Optional[udp_client.SimpleUDPClient] = None
        self._server: Optional[osc_server.AsyncIOOSCUDPServer] = None
        self._dispatcher = dispatcher.Dispatcher()
        self._is_connected = False
        self._response_events: Dict[str, asyncio.Event] = {}
        self._response_data: Dict[str, Any] = {}
        self._listeners: Dict[str, List[Callable]] = {}

    @property
    def is_connected(self) -> bool:
        return self._is_connected

    async def start(self):
        """Start the OSC client and server."""
        try:
            # Client: sends messages TO Ableton
            self._client = udp_client.SimpleUDPClient(self.host, self.send_port)

            # Setup dispatcher for incoming messages
            self._dispatcher.set_default_handler(self._default_handler)

            # Server: receives messages FROM Ableton
            self._server = osc_server.AsyncIOOSCUDPServer(
                (self.host, self.receive_port),
                self._dispatcher,
                asyncio.get_event_loop(),
            )
            transport, protocol = await self._server.create_serve_endpoint()

            # Test connection
            await self._test_connection()

            logger.info(f"🎹 OSC Bridge started - Send:{self.send_port} / Receive:{self.receive_port}")
        except Exception as e:
            logger.warning(f"⚠️ OSC Bridge could not connect to Ableton: {e}")
            logger.info("💡 Make sure AbletonOSC Remote Script is installed and Ableton Live is running")

    async def stop(self):
        """Stop OSC communication."""
        self._is_connected = False
        logger.info("🛑 OSC Bridge stopped")

    async def _test_connection(self):
        """Test if Ableton is responding."""
        try:
            self.send("/live/test")
            await asyncio.sleep(0.5)
            # If no exception, mark as potentially connected
            self._is_connected = True
        except Exception:
            self._is_connected = False

    def _default_handler(self, address: str, *args):
        """Handle all incoming OSC messages from Ableton."""
        logger.debug(f"📥 OSC Received: {address} {args}")

        # Store response for awaiting queries
        if address in self._response_events:
            self._response_data[address] = args
            self._response_events[address].set()

        # Notify registered listeners
        if address in self._listeners:
            for callback in self._listeners[address]:
                try:
                    callback(address, *args)
                except Exception as e:
                    logger.error(f"Listener error for {address}: {e}")

    def send(self, address: str, *args):
        """Send an OSC message to Ableton.

        Args:
            address: OSC address (e.g., /live/song/get/tempo)
            *args: Message arguments
        """
        if self._client:
            self._client.send_message(address, list(args) if args else [])
            logger.debug(f"📤 OSC Sent: {address} {args}")

    async def query(self, address: str, *args, timeout: float = 2.0) -> Optional[Tuple]:
        """Send a query and wait for response from Ableton.

        Args:
            address: OSC address to query
            *args: Query arguments
            timeout: Response timeout in seconds

        Returns:
            Tuple of response arguments, or None if timeout
        """
        # Determine expected response address
        response_address = address.replace("/get/", "/get/").replace("/set/", "/get/")

        # Create event for this query
        event = asyncio.Event()
        self._response_events[response_address] = event

        # Send the query
        self.send(address, *args)

        # Wait for response
        try:
            await asyncio.wait_for(event.wait(), timeout=timeout)
            result = self._response_data.get(response_address)
            return result
        except asyncio.TimeoutError:
            logger.warning(f"⏰ OSC query timeout: {address}")
            return None
        finally:
            self._response_events.pop(response_address, None)
            self._response_data.pop(response_address, None)

    def register_listener(self, address: str, callback: Callable):
        """Register a listener for a specific OSC address.

        Args:
            address: OSC address pattern to listen to
            callback: Function to call when message received
        """
        if address not in self._listeners:
            self._listeners[address] = []
        self._listeners[address].append(callback)

    # ─── HIGH-LEVEL ABLETON CONTROL METHODS ────────────────────────

    async def get_tempo(self) -> Optional[float]:
        """Get current song tempo."""
        result = await self.query("/live/song/get/tempo")
        return result[0] if result else None

    async def set_tempo(self, bpm: float):
        """Set song tempo."""
        self.send("/live/song/set/tempo", bpm)

    async def play(self):
        """Start playback."""
        self.send("/live/song/start_playing")

    async def stop(self):
        """Stop playback."""
        self.send("/live/song/stop_playing")

    async def get_track_count(self) -> Optional[int]:
        """Get number of tracks."""
        result = await self.query("/live/song/get/num_tracks")
        return int(result[0]) if result else None

    async def get_track_name(self, track_index: int) -> Optional[str]:
        """Get track name."""
        result = await self.query("/live/track/get/name", track_index)
        return result[0] if result else None

    async def get_track_volume(self, track_index: int) -> Optional[float]:
        """Get track volume (0.0 to 1.0)."""
        result = await self.query("/live/track/get/volume", track_index)
        return result[0] if result else None

    async def set_track_volume(self, track_index: int, volume: float):
        """Set track volume (0.0 to 1.0)."""
        self.send("/live/track/set/volume", track_index, volume)

    async def get_track_panning(self, track_index: int) -> Optional[float]:
        """Get track panning (-1.0 to 1.0)."""
        result = await self.query("/live/track/get/panning", track_index)
        return result[0] if result else None

    async def set_track_panning(self, track_index: int, pan: float):
        """Set track panning (-1.0 to 1.0)."""
        self.send("/live/track/set/panning", track_index, pan)

    async def get_track_mute(self, track_index: int) -> Optional[bool]:
        """Get track mute state."""
        result = await self.query("/live/track/get/mute", track_index)
        return bool(result[0]) if result else None

    async def set_track_mute(self, track_index: int, mute: bool):
        """Set track mute state."""
        self.send("/live/track/set/mute", track_index, int(mute))

    async def get_track_solo(self, track_index: int) -> Optional[bool]:
        """Get track solo state."""
        result = await self.query("/live/track/get/solo", track_index)
        return bool(result[0]) if result else None

    async def set_track_solo(self, track_index: int, solo: bool):
        """Set track solo state."""
        self.send("/live/track/set/solo", track_index, int(solo))

    async def get_track_devices(self, track_index: int) -> Optional[List]:
        """Get devices on a track."""
        result = await self.query("/live/track/get/devices/name", track_index)
        return list(result) if result else None

    async def get_device_parameters(self, track_index: int, device_index: int) -> Optional[Dict]:
        """Get all parameters of a device."""
        names = await self.query("/live/device/get/parameters/name", track_index, device_index)
        values = await self.query("/live/device/get/parameters/value", track_index, device_index)
        if names and values:
            return dict(zip(names, values))
        return None

    async def set_device_parameter(
        self, track_index: int, device_index: int, param_index: int, value: float
    ):
        """Set a device parameter value."""
        self.send("/live/device/set/parameter/value", track_index, device_index, param_index, value)

    async def create_midi_clip(
        self, track_index: int, clip_slot: int, length: float = 4.0
    ):
        """Create an empty MIDI clip."""
        self.send("/live/clip_slot/create_clip", track_index, clip_slot, length)

    async def add_notes_to_clip(
        self, track_index: int, clip_slot: int, notes: List[Dict]
    ):
        """Add MIDI notes to a clip.

        Args:
            notes: List of dicts with keys: pitch, start_time, duration, velocity, mute
        """
        for note in notes:
            self.send(
                "/live/clip/add/notes",
                track_index,
                clip_slot,
                note.get("pitch", 60),
                note.get("start_time", 0.0),
                note.get("duration", 0.5),
                note.get("velocity", 100),
                note.get("mute", 0),
            )

    async def fire_clip(self, track_index: int, clip_slot: int):
        """Fire (play) a clip."""
        self.send("/live/clip/fire", track_index, clip_slot)

    async def get_session_info(self) -> Dict:
        """Get comprehensive session information."""
        tempo = await self.get_tempo()
        track_count = await self.get_track_count()

        tracks = []
        if track_count:
            for i in range(min(track_count, 32)):  # Limit to 32 tracks
                name = await self.get_track_name(i)
                volume = await self.get_track_volume(i)
                tracks.append({
                    "index": i,
                    "name": name,
                    "volume": volume,
                })

        return {
            "tempo": tempo,
            "track_count": track_count,
            "tracks": tracks,
        }
