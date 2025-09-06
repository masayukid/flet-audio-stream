import array
import base64
from typing import Any, Optional, Sequence

from flet.core.control import Control, OptionalNumber
from flet.core.ref import Ref


class AudioStream(Control):
    """
    A control to push wave data into audio stream. Works on macOS, Linux, Windows, iOS, Android and web. Based on mp_audio_stream Flutter widget (https://pub.dev/packages/mp_audio_stream).
    
    AudioStream control is non-visual and should be added to `page.overlay` list.

    Example:
    ```
    import time

    import numpy as np
    import flet as ft

    from flet_audio_stream import AudioStream


    def main(page: ft.Page):
        page.title = "Flet AudioStream demo"

        audio = AudioStream(
            buffer_ms=3000,
            waiting_buffer_ms=100,
            channels=2,
            sample_rate=44100,
        )
        page.overlay.append(audio)

        def play_tone(e):
            audio.resume()

            sr = 44100
            freqL = 440.0
            freqR = 660.0
            duration_sec = 10
            buffer_size = 2048

            total_frames = int(sr * duration_sec)

            t = np.arange(total_frames, dtype=np.float32)
            left  = np.sin(2 * np.pi * freqL * t / sr).astype(np.float32)
            right = np.sin(2 * np.pi * freqR * t / sr).astype(np.float32)

            stereo = np.empty(total_frames * 2, dtype=np.float32)
            stereo[0::2] = left
            stereo[1::2] = right

            frame_idx = 0
            frame_sec = buffer_size / sr
            deadline = time.perf_counter() + frame_sec

            while frame_idx < total_frames:
                now = time.perf_counter()
                if now < deadline:
                    time.sleep(min(1e-3, deadline - now))
                    continue
                end = min(frame_idx + buffer_size, total_frames)
                samples = stereo[2 * frame_idx:2 * end]
                audio.push(samples)
                frame_idx = end
                deadline += frame_sec

        page.add(
            ft.Text("Click the button then enjoy a 10s stereo tone."),
            ft.ElevatedButton("Play 10s tone", on_click=play_tone),
        )

    ft.app(main)
    ```

    """

    def __init__(
        self,
        buffer_ms: OptionalNumber = None,
        waiting_buffer_ms: OptionalNumber = None,
        channels: OptionalNumber = None,
        sample_rate: OptionalNumber = None,
        #
        # Control
        #
        ref: Optional[Ref] = None,
        data: Any = None,
    ):
        Control.__init__(
            self,
            ref=ref,
            data=data,
        )

        self.buffer_ms = buffer_ms
        self.waiting_buffer_ms = waiting_buffer_ms
        self.channels = channels
        self.sample_rate = sample_rate
        
    def _get_control_name(self):
        return "audio_stream"

    def resume(self):
        """
        You should call this from some user-action to activate `AudioContext`.
        Ignored on platforms other than web.

        """
        self.invoke_method("resume")
        
    def push(self, samples: Sequence[float]):
        """
        Pushes wave data (float32, -1.0 to 1.0) into audio stream.
        When buffer is full, the input is ignored.

        Parameters
        ----------
        samples : Sequence[float]
            Float32 PCM samples in shape (N * channels).
            mono: [f0, f1, ...], stereo: [L0, R0, L1, R1, ...]

        """
        pcm_bytes = array.array("f", samples).tobytes()
        pcm_b64 = base64.b64encode(pcm_bytes).decode("ascii")
        self.invoke_method("push", {"pcm_b64": pcm_b64})

    # buffer_ms
    @property
    def buffer_ms(self):
        return self._get_attr("buffer_ms")

    @buffer_ms.setter
    def buffer_ms(self, value: OptionalNumber):
        self._set_attr("buffer_ms", value)

    # waiting_buffer_ms
    @property
    def waiting_buffer_ms(self):
        return self._get_attr("waiting_buffer_ms")

    @waiting_buffer_ms.setter
    def waiting_buffer_ms(self, value: OptionalNumber):
        self._set_attr("waiting_buffer_ms", value)

    # channels
    @property
    def channels(self):
        return self._get_attr("channels")

    @channels.setter
    def channels(self, value: OptionalNumber):
        self._set_attr("channels", value)

    # sample_rate
    @property
    def sample_rate(self):
        return self._get_attr("sample_rate")

    @sample_rate.setter
    def sample_rate(self, value: OptionalNumber):
        self._set_attr("sample_rate", value)
