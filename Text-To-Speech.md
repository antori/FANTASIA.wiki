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
* ID: the ID to store the synthesized audio for later retrieval (useful for pre-synthesis).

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

- `A2Fpointer` (UACEAudioCurveSourceComponent) -- Reference to the ACE Audio Curve Source component
- `EmotionParameters` (FAudio2FaceEmotion) -- Emotion parameters for facial animation
- `A2FParameters` (UAudio2FaceParameters) -- Audio2Face animation configuration
- `A2FProvider` (FName) -- Named provider identifier

## Functions

Inherits the shared **TTS Start**, **Get Sound**, and **Get Raw Sound** functions described above.

## Events

Fires the shared **SynthesisReady** and **PartialSynthesisReady** events described above.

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

<p align="center">
  <img src="https://github.com/user-attachments/assets/3c20507b-fede-425c-986a-0fa0586d9d0d"/>
</p>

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

<p align="center">
  <img src="https://github.com/user-attachments/assets/f994b116-8803-43e4-96d3-d28d5bc0344a"/>
</p>

The configuration section of the component has the following fields:

* Voice: the identifier of the voice to use during synthesis;
* Voice type: either Neural or Standard, depending on the voice used;
* Access key: the access key provided by Amazon to access the service;
* Secret access key: the secret access key provided by Amazon to access the service.

## Functions

<p align="center">
  <img src="https://github.com/user-attachments/assets/9d5b78bb-0461-4adc-be0e-57212e583a64"/>
</p>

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
