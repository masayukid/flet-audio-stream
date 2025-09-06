import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';

import 'package:mp_audio_stream/mp_audio_stream.dart';
import 'package:flet/flet.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';

class AudioStreamControl extends StatefulWidget {
  final Control? parent;
  final Control control;
  final Widget? nextChild;
  final FletControlBackend backend;

  const AudioStreamControl({
    super.key,
    required this.parent,
    required this.control,
    required this.nextChild,
    required this.backend,
  });

  @override
  State<AudioStreamControl> createState() => _AudioStreamControlState();
}

class _AudioStreamControlState extends State<AudioStreamControl> with FletStoreMixin {
  AudioStream? stream;

  @override
  void initState() {
    debugPrint("AudioStream.initState($hashCode)");
    stream = widget.control.state["stream"];
    if (stream == null) {
      stream = getAudioStream();
      widget.control.state["stream"] = stream;
    }
    widget.control.onRemove.clear();
    widget.control.onRemove.add(_onRemove);
    super.initState();
  }

  @override
  void _onRemove() {
    debugPrint("AudioStream.remove($hashCode)");
    widget.control.state["stream"]?.uninit();
    widget.backend.unsubscribeMethods(widget.control.id);
  }

  @override
  Widget build(BuildContext context) {
    debugPrint("AudioStream build: ${widget.control.id} (${widget.control.hashCode})");

    int? bufferMs = widget.control.attrInt("buffer_ms", null);
    int? waitingBufferMs = widget.control.attrInt("waiting_buffer_ms", null);
    int? channels = widget.control.attrInt("channels", null);
    int? sampleRate = widget.control.attrInt("sample_rate", null);

    final int? prevBufferMs = widget.control.state["buffer_ms"];
    final int? prevWaitingBufferMs = widget.control.state["waiting_buffer_ms"];
    final int? prevChannels = widget.control.state["channels"];
    final int? prevSampleRate = widget.control.state["sample_rate"];

    final bool inited = widget.control.state["inited"] ?? false;

    return withPageArgs((context, pageArgs) {
      bool paramsChanged = false;

      if (bufferMs != null &&
          bufferMs != prevBufferMs &&
          bufferMs > 0) {
        widget.control.state["buffer_ms"] = bufferMs;
        paramsChanged = true;
      }

      if (waitingBufferMs != null &&
          waitingBufferMs != prevWaitingBufferMs &&
          waitingBufferMs > 0) {
        widget.control.state["waiting_buffer_ms"] = waitingBufferMs;
        paramsChanged = true;
      }

      if (channels != null &&
          channels != prevChannels &&
          channels > 0) {
        widget.control.state["channels"] = channels;
        paramsChanged = true;
      }
      
      if (sampleRate != null &&
          sampleRate != prevSampleRate &&
          sampleRate > 0) {
        widget.control.state["sample_rate"] = sampleRate;
        paramsChanged = true;
      }

      if (!inited || paramsChanged) {
        stream?.init(
          bufferMilliSec: widget.control.state["buffer_ms"] ?? 3000,
          waitingBufferMilliSec: widget.control.state["waiting_buffer_ms"] ?? 100,
          channels: widget.control.state["channels"] ?? 1,
          sampleRate: widget.control.state["sample_rate"] ?? 44100,
        );
        widget.control.state["inited"] = true;
      }
      
      widget.backend.subscribeMethods(widget.control.id,
          (methodName, args) async {
        switch (methodName) {
          case "resume":
            stream?.resume();
            break;
          case "push":
            final String? pcmB64 = args["pcm_b64"] as String?;
            if (pcmB64 != null) {
              final Uint8List pcmBytes = base64Decode(pcmB64);
              return stream?.push(Float32List.view(pcmBytes.buffer)).toString();
            }
            break;
        }
        return null;
      });

      return const SizedBox.shrink();
    });
  }
}
