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

It includes built-in support for Audio2Face streaming integration, automatic WAV header detection, and 16 kHz resampling.

<p align="center">
  <img src="images/rest_tts_config.png"/>
</p>

## Configuration

- `URL` (FString) -- The base TTS endpoint URL
- `Headers` (map of FString to FString) -- HTTP headers to include in requests (e.g. authorization, content type)
- `BodyTemplate` (FString, multiline) -- JSON body template for the HTTP request. Use this to define the request structure your TTS endpoint expects.
- `SampleRate` (int32) -- Expected sample rate of the returned audio (default: 16000)
- `bStreaming` (bool) -- Enable streaming mode for chunked audio delivery (default: false)

## Audio2Face Integration

The component can stream synthesized audio directly to NVidia Audio2Face for real-time lip-sync animation:

- `A2Fpointer` (`UObject*`) -- Reference to an ACE `UACEAudioCurveSourceComponent`. Exposed as `UObject*` because ACE types cannot be referenced directly in `UPROPERTY` (the dependency is resolved at runtime when the ACE plugin is present); cast to the concrete ACE type in your Blueprint or C++ code.
- `EmotionParameters` (`FFantasiaAudio2FaceEmotion`) -- FANTASIA-local mirror struct for emotion parameters, used because the actual ACE struct cannot be exposed to Blueprints directly.
- `A2FParameters` (`UObject*`) -- Reference to an ACE `UAudio2FaceParameters`, also exposed as `UObject*` for the same reason as `A2Fpointer`.
- `A2FProvider` (`FName`) -- Named provider identifier.

These properties only have an effect when the plugin was compiled with NVIDIA's ACE Reference plugin available; see the [Installation](https://github.com/antori82/FANTASIA/wiki#installation) page for details.

## Functions

Inherits the shared **TTS Start**, **TTS End Turn**, **Get Sound**, and **Get Raw Sound** functions described above.

## Events

Fires the shared **SynthesisReady**, **PartialSynthesisReady**, and **PlaybackComplete** events described above.

## Subclassing

RESTTTSComponent is designed to be subclassed. Override these protected virtual methods to customize behavior:

- `BuildSynthesisRequest` -- Customize how the HTTP request is built from the text and ID
- `ProcessResponse` -- Customize how the raw HTTP response is parsed into audio data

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

Inherits all functions from **RESTTTSComponent** (TTS Start, Get Sound, Get Raw Sound).

## Events

Inherits all events from **RESTTTSComponent** (SynthesisReady, PartialSynthesisReady).

---

# Azure (Deprecated)

> **DEPRECATED**: AzureTTSComponent is deprecated and will be removed after UE 5.7. Use **RESTTTSComponent** instead for a generic, configurable TTS solution.

The AzureTTS component allows to call Microsoft Azure's service for Speech Synthesis.

## Configuration

The configuration section of the component has the following fields:

* Language: the language code in which to synthsize audio (e.g. en-US, it-IT, etc...);
* Voice: the identifier of the voice to use during synthesis;
* Key: the secret key to access the service;
* Region: the availability region of the synthetic voice service;
* Endpoint (Optional): if you are using a custom speech synthesis, you can put the endpoint here.

# Amazon (Deprecated)

> **DEPRECATED**: AWSPollyComponent is deprecated and will be removed after UE 5.7. Use **RESTTTSComponent** instead for a generic, configurable TTS solution.

The AWSPolly component allows to call Amazon Polly service for Speech Synthesis. Since Amazon Polly provides text alignment information, too, specific functions are implemented in this component. Check out the [video](https://www.youtube.com/watch?v=jHWRiIPh2f4&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=6&ab_channel=FANTASIA) for an example.

## Configuration

The configuration section of the component has the following fields:

* Voice: the identifier of the voice to use during synthesis;
* Voice type: either Neural or Standard, depending on the voice used;
* Access key: the access key provided by Amazon to access the service;
* Secret access key: the secret access key provided by Amazon to access the service.

## Functions

### TTSStart

The TTSStart function for the AWSPolly component can also be used to request lipsync information after obtaining the audio.

Input:

* Target: the component through which to obtain the synthesis;
* SSML: the content to be synthesized. You can either send a simple sentence or use SSML tags to control the synthesis. \<speak\> tags are added automatically so there is no need to insert these;
* ID: the ID to store the synthesized audio for later retrieval (useful for pre-synthesis);
* Get LipSync: a boolean value to indicate that lipsync data should be obtained, too.

### Get Lipsync

This function return aligned text information, as obtained from the Amazon Polly service.

Input:

* Target: the component through which to obtain the Lipsync;
* ID: the ID of the synthesized audio.

Output:

Return value: an array of TTSTimedStructs containing information about the start time of each phoneme.

### Get Notifies

Since AWS Polly fully supports SSML, using the \<mark\> tag will produce timing information for specific words. Please refer to SSML documentation for information about the use of the \<mark\> tag. This only works with Standard voices. This function returns the code and the timing of marked words, as obtained from the Amazon Polly service.

Input:

* Target: the component through which to obtain the \<mark\> notifies;
* ID: the ID of the synthesized audio.

Output:

Return value: an array of TTSTimedStructs containing information about the timing of each word.
