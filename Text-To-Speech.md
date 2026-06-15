# Shared content

The FANTASIA components for Text-to-Speech (TTS) audio share a set of basic functions to make it easy to switch between one another. The **RESTTTSComponent** serves as the base class that all TTS components inherit from.

## Data types

### TTSTimedStruct

This structure holds timing information for synthesized speech segments, like word start times (in seconds). Its fields are:

* Time: the time start of the segment;
* Data: a string representing the segment (e.g. a word).

## Functions

<p align="center">
  <img src="images/tts_functions.png"/>
</p>

### TTS Start (TTSSynthesize)

This function starts the synthesis process with the TTS service of choice. The C++ function name is `TTSSynthesize`; its Blueprint Display Name is "TTS Start".

Input:

* Target: the component through which to obtain the synthesis;
* Text: the content to be synthesized. You can either send a simple sentence or use SSML tags to control the synthesis;
* ID: the ID to store the synthesized audio for later retrieval (useful for pre-synthesis);
* B End Turn (default: `false`): if `true`, marks this call as the **last** sentence of the current turn -- the consumer closes the Audio2Face session cleanly when this buffer drains and the **PlaybackComplete** event fires. If `false`, the stream stays open and the next `TTS Start` continues it. The typical wiring is to feed this pin from `IncomingLangGraphSentenceResponse`'s `End Stream` (or `IncomingGPTStreamResponse`'s `End Stream`) so a single `TTS Start` node handles both streamed sentences and the last-sentence signal without a Branch.

The explicit end-of-turn signal is needed because streamed synthesis (e.g. ElevenLabs) usually completes faster than the upstream LLM produces the next sentence, so an empty playback queue isn't a reliable "turn over" signal -- inferring it would close the ACE session mid-turn.

### TTS End Turn (EndTurn)

Signals end-of-turn without synthesizing any new text. The common case is to use `TTS Start` with `B End Turn = true` instead (which folds the signal into the final sentence call); this standalone variant is for edge cases where you need to close the stream without a final sentence -- for example, the LLM produced no final message but you still want the avatar to reset.

Input:

* Target: the component on which to signal end-of-turn.

### Get Sound (TTSGetSound)

This function returns the synthesized audio associated with the specified ID as a `USoundWaveProcedural`.

Input:

* Target: the component through which to obtain the synthesized audio;
* ID: the ID of the synthesized audio to retrieve.

### Get Raw Sound (TTSGetRawSound)

This function returns the synthesized audio associated with the specified ID as a raw byte array (`TArray<uint8>`). This is mainly intended for integration with Audio2Face or other audio processing pipelines.

Input:

* Target: the component through which to obtain the synthesized audio;
* ID: the ID of the synthesized audio to retrieve.

## Events

<p align="center">
  <img src="images/tts_events.png"/>
</p>

### SynthesisReady

This event fires as soon as the complete synthesized audio is received from the chosen service.

Data:

* ID: a string representing the ID of the requested synthesis.

### PartialSynthesisReady

This event fires when a partial chunk of audio is available during streaming synthesis.

Data:

* ID: a string representing the ID of the requested synthesis.

### PlaybackComplete

This event fires when a request's audio has finished **playing** (i.e. been drained into Audio2Face). It is a **separate** signal from `SynthesisReady`, which only tells you the HTTP response has arrived. Bind to this event when you need "agent finished speaking sentence N" semantics -- for example, to unmute the Whisper capture component after the agent's turn is over.

Data:

* ID: the caller-assigned ID passed to `TTS Start`.

# REST TTS (Generic)

The **RESTTTSComponent** is a generic, configurable REST-based TTS component that can communicate with any HTTP TTS endpoint. It serves as the base class for specialized TTS components (like ElevenLabs) and can also be used directly with custom endpoints by configuring the URL, headers, and body template.

It includes automatic WAV header detection and 16 kHz resampling. The core component is **ACE-agnostic** -- it has no knowledge of NVIDIA Audio2Face and loads on any system. Lip-sync animation is provided by the optional **FANTASIAACE** companion plugin (see [Audio2Face lip-sync](#audio2face-lip-sync) below).

<p align="center">
  <img src="images/rest_tts_config.png"/>
</p>

## Configuration

- `URL` (FString) -- The base TTS endpoint URL (`Config`-backed)
- `Headers` (map of FString to FString) -- HTTP headers to include in requests (e.g. authorization, content type)
- `BodyTemplate` (FString, multiline) -- JSON body template for the HTTP request. Use `{text}` as the placeholder for the synthesis text. If empty, a GET request is made with `{text}` URL-encoded into the URL (`Config`-backed).
- `SampleRate` (int32) -- Expected sample rate of the returned audio, used when no WAV header is present (default: 16000)
- `bStreaming` (bool) -- Enable streaming mode for chunked audio delivery (default: false)

## Functions

Inherits the shared **TTS Start**, **TTS End Turn**, **Get Sound**, and **Get Raw Sound** functions described above.

## Events

Fires the shared **SynthesisReady**, **PartialSynthesisReady**, and **PlaybackComplete** events described above. With the bare core component (no playback consumer attached), **PlaybackComplete** fires immediately after synthesis completes.

## Subclassing

RESTTTSComponent is designed to be subclassed. Override these protected virtual methods to customize behavior:

- `BuildSynthesisRequest` -- Customize how the HTTP request is built from the text and ID
- `ProcessResponse` -- Customize how the raw HTTP response is parsed into audio data
- `WakeConsumer` -- Hook called after each audio chunk lands; a subclass consumer overrides it to drain the per-call playback buffers
- `EndTurn` -- Virtual; a subclass overrides it to implement end-of-turn finalization

# Audio2Face lip-sync

Audio2Face lip-sync animation is provided by the optional **FANTASIAACE** companion plugin. As of FANTASIA 2.0, lip-sync is a pluggable extension rather than a build flag baked into the core plugin:

- The core **FANTASIA** plugin has no ACE knowledge and loads on any system.
- The **FANTASIAACE** plugin hard-depends on FANTASIA and on NVIDIA's `NV_ACE_Reference` plugin. Install it only when you want lip-sync.

FANTASIAACE adds the **UACERESTTTSComponent**, a subclass of `URESTTTSComponent` that animates a Metahuman face from the synthesized audio. Use this component in place of a plain `RESTTTSComponent` (or `ElevenLabsTTSComponent`) when you want lip-sync. It inherits all TTS functions and events and adds the following Audio2Face properties:

- `A2Fpointer` (`UACEAudioCurveSourceComponent`) -- The ACE audio-curve-source component that receives the animation.
- `A2FParameters` (`UAudio2FaceParameters`) -- Audio2Face animation configuration object.
- `A2FProvider` (`FName`) -- Named provider for the Audio2Face animation pipeline.
- `EmotionParameters` (`FAudio2FaceEmotion`) -- Emotion parameters passed to Audio2Face during streaming (the real ACE struct).

Because these are exposed by the companion plugin, they are strongly typed -- no `UObject*` indirection. The component also overrides `EndTurn()` so that, when `TTS Start` is called with `B End Turn = true`, the Audio2Face stream closes cleanly on the last sentence and the **PlaybackComplete** event fires once playback has fully drained.

See the [Animation](https://github.com/antori82/FANTASIA/wiki/Animation) page and the [Installation](https://github.com/antori82/FANTASIA/wiki#installation) page for setup details.

# ElevenLabs

The ElevenLabs component provides access to the TTS service provided by [ElevenLabs](https://elevenlabs.io/). It inherits from **RESTTTSComponent** and automatically handles endpoint URL construction, authentication, and response parsing.

<p align="center">
  <img src="images/elevenlabs_config.png"/>
</p>

## Configuration

- `VoiceID` (FString) -- The ID of the ElevenLabs voice to use
- `ModelID` (FString) -- The ID of the specific model to use
- `Key` (FString) -- The secret key to access the ElevenLabs service

## Voice Settings

Fine-tune the voice characteristics:

- `stability` (float, range: 0.0-1.0) -- Controls voice stability/consistency
- `similarity_boost` (float, range: 0.0-1.0) -- Controls similarity to the original voice
- `style` (float, range: 0.0-1.0) -- Controls style exaggeration
- `use_speaker_boost` (bool) -- Enable speaker boost for clarity

## Functions

Inherits all functions from **RESTTTSComponent** (TTS Start, TTS End Turn, Get Sound, Get Raw Sound).

## Events

Inherits all events from **RESTTTSComponent** (SynthesisReady, PartialSynthesisReady, PlaybackComplete).

> For ElevenLabs **with** Audio2Face lip-sync, use the dedicated `UACEElevenLabsTTSComponent` from the FANTASIAACE companion plugin. It is a `UACERESTTTSComponent` subclass that targets the ElevenLabs streaming API directly and exposes the same `VoiceID` / `ModelID` / `Key` / voice-settings properties as `UElevenLabsTTSComponent`, with the A2F integration plumbed in. See the [Animation](https://github.com/antori82/FANTASIA/wiki/Animation) page.
