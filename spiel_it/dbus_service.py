"""D-Bus interface for controlling speech from a running Spiel It instance.

When the application runs it owns the well-known session bus name
``org.project_spiel.SpielIt`` and exports an object at
``/org/project_spiel/SpielIt``.  External tools can call ``Play``, ``Pause``,
``Stop`` and ``SpeakSelection`` on that object to drive the speech engine
without needing to know anything about the GUI.
"""

import dbus
import dbus.service

DBUS_INTERFACE = "org.project_spiel.SpielIt"
OBJECT_PATH = "/org/project_spiel/SpielIt"


class SpeechDbusService(dbus.service.Object):
    """Expose the app's speech controls on the session bus."""

    def __init__(self, app, bus=None):
        self.app = app
        if bus is None:
            bus = dbus.SessionBus()
        # Claim the well-known name so callers can address the running app.
        self.bus_name = dbus.service.BusName(DBUS_INTERFACE, bus=bus)
        dbus.service.Object.__init__(self, bus, OBJECT_PATH)

    @dbus.service.method(DBUS_INTERFACE, in_signature='', out_signature='')
    def Play(self):
        """Start speaking, or resume if currently paused."""
        speaker = self.app.speaker
        if not speaker.props.speaking:
            self.app._speak()
        elif speaker.props.paused:
            speaker.resume()

    @dbus.service.method(DBUS_INTERFACE, in_signature='', out_signature='')
    def Pause(self):
        """Pause speech if it is currently speaking."""
        speaker = self.app.speaker
        if speaker.props.speaking and not speaker.props.paused:
            speaker.pause()

    @dbus.service.method(DBUS_INTERFACE, in_signature='', out_signature='')
    def Stop(self):
        """Stop speech, clearing the current utterance."""
        self.app.speaker.cancel()

    @dbus.service.method(DBUS_INTERFACE, in_signature='', out_signature='')
    def SpeakSelection(self):
        """Read the primary clipboard (currently highlighted text), set the
        text view content to it, and start speaking it. If speech is currently
        playing, stop it instead."""
        from gi.repository import Gdk

        def on_text_read(clipboard, result):
            try:
                text = clipboard.read_text_finish(result)
            except Exception:
                return
            if text:
                self.app.buffer.set_text(text)
                self.app._speak()

        display = Gdk.Display.get_default()
        if display is None:
            return
        # Stop current speech if playing
        speaker = self.app.speaker
        if speaker.props.speaking:
            speaker.cancel()
        else:
            # The primary clipboard holds the currently highlighted text.
            clipboard = display.get_primary_clipboard()
            clipboard.read_text_async(None, on_text_read)