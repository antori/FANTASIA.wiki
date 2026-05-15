# Animation

Facial animation (lip-sync) in FANTASIA is driven by NVIDIA Audio2Face. As of FANTASIA 2.0 this is provided by the optional **FANTASIAACE** companion plugin rather than by a component in the core plugin.

## Why a companion plugin

Before 2.0, FANTASIA shipped a single plugin that was conditionally compiled with or without ACE support depending on whether NVIDIA's `NV_ACE_Reference` plugin was detected at build time. That had two drawbacks: a Blueprint-only user with ACE installed could not get lip-sync without converting their project to C++ and recompiling, and the A2F properties had to be exposed through weakly-typed `UObject*` indirection.

FANTASIA 2.0 makes lip-sync a pluggable extension:

- The core **FANTASIA** plugin has no ACE knowledge whatsoever and loads on any system.
- The **FANTASIAACE** plugin is a separate, optional plugin that hard-depends on FANTASIA and on NVIDIA's `NV_ACE_Reference` plugin. Install it only when you want lip-sync.

## UACERESTTTSComponent

FANTASIAACE adds a single component, **UACERESTTTSComponent**, which subclasses the core `URESTTTSComponent`. It animates a Metahuman face directly from synthesized TTS audio: as the REST TTS base class produces audio buffers, the ACE subclass drains them through an async consumer task and feeds them to NVIDIA Audio2Face.

<p align="center">
  <img src="images/ace_rest_tts_config.png"/>
</p>

Use it in place of a plain `RESTTTSComponent` (or `ElevenLabsTTSComponent`) whenever you want lip-sync. It inherits all the TTS functions and events documented on the [Text To Speech](https://github.com/antori82/FANTASIA/wiki/Text-To-Speech) page, and adds strongly-typed Audio2Face properties:

- `A2Fpointer` (`UACEAudioCurveSourceComponent`) -- The ACE audio-curve-source component that receives the animation.
- `A2FParameters` (`UAudio2FaceParameters`) -- Audio2Face animation configuration object.
- `A2FProvider` (`FName`) -- Named provider for the Audio2Face animation pipeline.
- `EmotionParameters` (`FAudio2FaceEmotion`) -- Emotion parameters passed to Audio2Face during streaming.

It also overrides `EndTurn()` so that, when `TTS Start` is called with `B End Turn = true`, the Audio2Face session is finalized cleanly on the last sentence of a turn and the **PlaybackComplete** event fires once playback has fully drained -- the usual signal to, for example, unmute the [Whisper](https://github.com/antori82/FANTASIA/wiki/Automatic-Speech-Recognition) capture component.

## Installation

FANTASIAACE requires NVIDIA's official `NV_ACE_Reference` plugin. See the [Installation](https://github.com/antori82/FANTASIA/wiki#installation) page for setup steps, and NVIDIA's [ACE documentation](https://docs.nvidia.com/ace/latest/index.html) for the Audio2Face service itself.
