"""D-Bus interface for controlling speech from a running Spiel It instance.

When the application runs it owns the well-known session bus name
``org.project_spiel.SpielIt`` and exports an object at
``/org/project_spiel/SpielIt``.  External tools can call ``Play``, ``Pause``
and ``Stop`` on that object to drive the speech engine without needing to
know anything about the GUI.
"""

import dbus
import dbus.service

BUS_NAME = "org.project_spiel.SpielIt"
OBJECT_PATH = "/org/project_spiel/SpielIt"
DBUS_INTERFACE = "org.project_spiel.SpielIt"


class SpeechDbusService(dbus.service.Object):
    """Expose the app's speech controls on the session bus."""

    def __init__(self, app, bus=None):
        self.app = app
        if bus is None:
            bus = dbus.SessionBus()
        # Claim the well-known name so callers can address the running app.
        self.bus_name = dbus.service.BusName(BUS_NAME, bus=bus)
        dbus.service.Object.__init__(self, bus, OBJECT_PATH)

    @dbus.service.method(DBUS_INTERFACE, in_signature="", out_signature="")
    def Play(self):
        """Start speaking, or resume if currently paused."""
        speaker = self.app.speaker
        if not speaker.props.speaking:
            self.app._speak()
        elif speaker.props.paused:
            speaker.resume()

    @dbus.service.method(DBUS_INTERFACE, in_signature="", out_signature="")
    def Pause(self):
        """Pause speech if it is currently speaking."""
        speaker = self.app.speaker
        if speaker.props.speaking and not speaker.props.paused:
            speaker.pause()

    @dbus.service.method(DBUS_INTERFACE, in_signature="", out_signature="")
    def Stop(self):
        """Stop speech, clearing the current utterance."""
        self.app.speaker.cancel()
