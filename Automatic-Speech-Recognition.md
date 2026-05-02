# Whisper (Local ASR)

FANTASIA provides local Automatic Speech Recognition through an integrated [whisper.cpp](https://github.com/ggerganov/whisper.cpp) engine. This allows fully offline speech-to-text without any cloud dependency. The system consists of three parts: a **WhisperSubsystem** for model management, a **WhisperCaptureComponent** for microphone-based audio capture and transcription, and a **WhisperBlueprintLibrary** of static helper functions.

GPU acceleration via CUDA is supported when available.

## Data types

### EWhisperLanguage

Language for transcription. Set to **Auto** for automatic language detection.

- Auto, English, Spanish, French, German, Italian, Portuguese, Russian, Chinese, Japanese, Korean, Arabic, Hindi, Dutch, Turkish, Polish, Swedish, Ukrainian

### EWhisperModelSize

Available Whisper model sizes (larger models are more accurate but slower):

- **Tiny** -- Fastest, lowest accuracy
- **Base**
- **Small**
- **Medium**
- **Large** -- Slowest, highest accuracy

### EWhisperTask

- **Transcribe** -- Transcribe audio in the source language
- **Translate** -- Transcribe and translate audio to English (displayed as "Translate to English" in Blueprints)

### EWhisperStatus

Subsystem lifecycle status:

- **Uninitialized** -- No model loaded
- **Loading** -- Model is being loaded
- **Ready** -- Model loaded, ready for transcription
- **Processing** -- Transcription in progress
- **Error** -- An error occurred

### FWhisperConfig

Configuration for a transcription request:

- `Language` (EWhisperLanguage) -- Target language (default: Auto)
- `Task` (EWhisperTask) -- Transcribe or Translate (default: Transcribe)
- `NumThreads` (int32) -- Number of CPU threads to use; 0 = auto (range: 0-32)
- `MaxSegmentLength` (int32) -- Maximum segment length; 0 = unlimited
- `bTokenTimestamps` (bool) -- Enable per-token timestamps
- `InitialPrompt` (FString) -- Optional prompt to guide the model
- `bSuppressNonSpeech` (bool) -- Suppress non-speech tokens (default: true)
- `Temperature` (float) -- Sampling temperature (range: 0.0-1.0, default: 0.0)

### FWhisperSegment

A single transcription segment:

- `StartTime` (float) -- Segment start time in seconds
- `EndTime` (float) -- Segment end time in seconds
- `Text` (FString) -- Transcribed text
- `Confidence` (float) -- Confidence score

### FWhisperResult

Complete transcription result:

- `bSuccess` (bool) -- Whether transcription succeeded
- `FullText` (FString) -- Complete transcribed text
- `Language` (FString) -- Detected language
- `Segments` (array of FWhisperSegment) -- Individual segments with timestamps
- `ProcessingTimeSeconds` (float) -- Time taken to process
- `ErrorMessage` (FString) -- Error description if bSuccess is false

### FWhisperModelInfo

Metadata about a Whisper model file:

- `FileName` (FString) -- Model file name
- `DisplayName` (FString) -- Human-readable name
- `FilePath` (FString) -- Full path to the model file
- `Size` (FString) -- Model size category (e.g. "tiny", "base", "small", "medium", "large")
- `Version` (FString) -- Model version
- `Quantization` (FString) -- Quantization tag if present (e.g. "q5_0", "q8_0"), empty for full-precision models
- `bEnglishOnly` (bool) -- Whether this is an English-only model

## WhisperSubsystem

The **UWhisperSubsystem** is a Game Instance Subsystem that manages the Whisper model lifecycle. There is one subsystem per game instance -- it handles loading/unloading models and can transcribe audio files or raw PCM data directly.

<p align="center">
  <img src="images/whisper_subsystem_config.png"/>
</p>

### Configuration

- `bUseGPU` (bool) -- Enable GPU acceleration via CUDA (default: true)
- `GPUDeviceIndex` (int32) -- GPU device to use (default: 0)

### Functions

<p align="center">
  <img src="images/whisper_subsystem_functions.png"/>
</p>

#### LoadModel
Loads a Whisper model from an explicit file path.
- **Input**: ModelFilePath (FString)

#### LoadModelBySize
Loads a model by size from the default model directory.
- **Input**: Size (EWhisperModelSize)

#### LoadModelByName
Loads a model by file name from the default model directory.
- **Input**: ModelFileName (FString)

#### UnloadModel
Unloads the current model, freeing memory.

#### IsModelLoaded
Returns whether a model is currently loaded.
- **Output**: bool

#### GetStatus
Returns the current subsystem status.
- **Output**: EWhisperStatus

#### IsGPUSupported (Static)
Returns whether CUDA GPU acceleration is available on this system.
- **Output**: bool

#### TranscribeAudioFile
Transcribes a WAV file. Results are delivered via the **OnTranscriptionComplete** event.
- **Input**: WavFilePath (FString), Config (FWhisperConfig)

#### TranscribeAudioData
Transcribes raw PCM float data. Results are delivered via the **OnTranscriptionComplete** event.
- **Input**: PCMData (array of float), Config (FWhisperConfig)

#### TranscribeSync (C++ only)
Performs a blocking (synchronous) transcription. Returns the result directly rather than via an event. **Not exposed to Blueprints** -- this method has no `UFUNCTION` macro and is intended for C++ callers that need an inline result. Use with caution as it blocks the calling thread.
- **Input**: PCMData (`TArray<float>`), Config (`FWhisperConfig`)
- **Output**: `FWhisperResult`

#### LoadWavFile
Loads a WAV file into a float array for processing.
- **Input**: WavFilePath (FString)
- **Output**: OutSamples (array of float)
- **Return**: bool (success)

#### ConvertInt16ToFloat (Static)
Converts raw 16-bit PCM data to float samples.
- **Input**: Int16Data (array of uint8)
- **Output**: OutSamples (array of float)

#### GetWhisperSampleRate (Static)
Returns the sample rate expected by Whisper (16000 Hz).
- **Output**: int32

#### LanguageToString (Static)
Converts a language enum to its string code.
- **Input**: Language (EWhisperLanguage)
- **Output**: FString

#### GetDefaultModelDirectory (Static)
Returns the default directory where model files are stored.
- **Output**: FString

### Events

<p align="center">
  <img src="images/whisper_subsystem_events.png"/>
</p>

#### OnModelLoaded
Fires when a model load operation completes.
- **Data**: bSuccess (bool)

#### OnTranscriptionComplete
Fires when transcription of audio file or data completes.
- **Data**: Result (FWhisperResult)

#### OnSegmentReady
Fires when an individual segment is ready during transcription.
- **Data**: Segment (FWhisperSegment)

#### OnStatusChanged
Fires when the subsystem status changes.
- **Data**: NewStatus (EWhisperStatus)

## WhisperCaptureComponent

The **UWhisperCaptureComponent** is an Actor Component (`BlueprintSpawnableComponent`) that captures audio from the microphone and transcribes it using the Whisper model loaded in the subsystem. It supports both one-shot and streaming transcription modes with optional Voice Activity Detection (VAD).

<p align="center">
  <img src="images/whisper_capture_config.png"/>
</p>

### Configuration

- `TranscriptionConfig` (FWhisperConfig) -- Whisper configuration to use for transcription
- `bStreamingMode` (bool) -- Enable streaming mode for continuous transcription (default: false)
- `StreamingIntervalSeconds` (float) -- How often to transcribe in streaming mode (range: 1.0-30.0, default: 5.0)
- `StreamingOverlapSeconds` (float) -- Overlap between streaming chunks to avoid cutting words (range: 0.0-5.0, default: 1.0)
- `MaxBufferDurationSeconds` (float) -- Maximum audio buffer size before auto-transcription (range: 1.0-300.0, default: 30.0)
- `VadEnergyThreshold` (float) -- Energy threshold for voice activity detection (range: 0.0-1.0, default: 0.01)
- `bAutoDetectSpeech` (bool) -- Automatically detect speech start/end (default: true)
- `SilenceTimeoutSeconds` (float) -- Seconds of silence before auto-stopping (range: 0.3-10.0, default: 1.5)
- `AudioDeviceIndex` (int32) -- Audio input device index; -1 = system default

### Functions

<p align="center">
  <img src="images/whisper_capture_functions.png"/>
</p>

#### StartCapture
Starts capturing audio from the microphone.
- **Output**: bool (success)

#### StopCapture
Stops capturing and triggers transcription of the buffered audio.

#### CancelCapture
Stops capturing and discards the buffered audio without transcribing.

#### TranscribeBuffer
Manually triggers transcription of the current audio buffer without stopping capture.

#### ClearBuffer
Clears the audio buffer without transcribing.

#### SetMuted
Mutes or unmutes the capture. While muted, incoming audio samples are discarded, the buffer is cleared, and VAD state is reset; the microphone stays open so capture resumes instantly when unmuted. Designed for TTS barge-in prevention -- mute when your agent starts speaking, unmute when it finishes, to keep the agent's own voice from being transcribed.
- **Input**: bMute (bool)

#### IsMuted
Returns whether capture is currently muted.
- **Output**: bool

#### CalibrateNoiseFloor
Samples ambient noise to automatically set the VAD energy threshold.
- **Input**: DurationSeconds (float, default: 1.0), Multiplier (float, default: 2.0)

#### GetNoiseFloor
Returns the calibrated noise floor level.
- **Output**: float

#### LogAudioDiagnostics
Logs detailed audio capture diagnostics to the output log.

#### IsCapturing
Returns whether audio capture is currently active.
- **Output**: bool

#### GetBufferDuration
Returns the duration of audio currently in the buffer.
- **Output**: float (seconds)

#### GetCurrentAudioLevel
Returns the current RMS audio input level, normalized to 0-1 range. Useful for VU meter widgets.
- **Output**: float (0.0 to 1.0)

#### GetAvailableInputDevices (Static)
Returns a list of available audio input device names.
- **Output**: array of FString

### Events

<p align="center">
  <img src="images/whisper_capture_events.png"/>
</p>

#### OnCaptureTranscriptionComplete
Fires when transcription of captured audio completes.
- **Data**: Result (FWhisperResult)

#### OnStreamingSegment
Fires when a segment is ready during streaming mode transcription.
- **Data**: Segment (FWhisperSegment)

#### OnNoiseCalibrationComplete
Fires when noise floor calibration finishes.
- **Data**: NoiseLevel (float), NewThreshold (float)

## WhisperBlueprintLibrary

Static helper functions available from any Blueprint (no component needed).

<p align="center">
  <img src="images/whisper_library_functions.png"/>
</p>

### GetFullText
Extracts the complete transcribed text from a result.
- **Input**: Result (FWhisperResult)
- **Output**: FString

### GetSegmentCount
Returns the number of segments in a result.
- **Input**: Result (FWhisperResult)
- **Output**: int32

### GetSegment
Returns a specific segment by index.
- **Input**: Result (FWhisperResult), Index (int32)
- **Output**: FWhisperSegment

### GetTotalDuration
Returns the total duration of the transcription.
- **Input**: Result (FWhisperResult)
- **Output**: float (seconds)

### FormatAsSRT
Formats the result as an SRT subtitle string.
- **Input**: Result (FWhisperResult)
- **Output**: FString

### FormatAsVTT
Formats the result as a WebVTT subtitle string.
- **Input**: Result (FWhisperResult)
- **Output**: FString

### MakeDefaultConfig
Creates a FWhisperConfig with default settings.
- **Output**: FWhisperConfig

### MakeRealtimeConfig
Creates a FWhisperConfig optimized for real-time transcription.
- **Output**: FWhisperConfig

### GetModelFileName
Returns the standard file name for a given model size.
- **Input**: Size (EWhisperModelSize), bEnglishOnly (bool, default: false)
- **Output**: FString

### DoesModelFileExist
Checks whether a model file exists at the given path.
- **Input**: FilePath (FString)
- **Output**: bool

### GetAvailableModels
Returns information about all model files found in the default directory.
- **Output**: array of FWhisperModelInfo

### ParseModelFileName
Extracts model metadata from a file path.
- **Input**: FilePath (FString)
- **Output**: FWhisperModelInfo

---

# Azure (Deprecated)

> **DEPRECATED**: AzureASRComponent is deprecated and will be removed after UE 5.7. Use **WhisperCaptureComponent** instead for local, offline speech recognition.

This component provides access to the Automatic Speech Recognition service from Microsoft Azure. It supports both continuous and one shot recognition in multiple languages. Check out the [video](https://www.youtube.com/watch?v=IpeoVG7D9gw&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=4&ab_channel=FANTASIA) to see how to combine ASR with database querying.

## Configuration

The configuration section of the component has the following fields:

* Key: specify here secret key you obtained from the Azure Speech Service. Please refer to Microsoft's [documentation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/index-speech-to-text) to set up your service;
* Region: specify here the availability region of your Microsoft service;
* Language: specify here the language code your service is set up for (e.g. en-US, it-IT, etc...)
* Endpoint [Optional]: in case you are using an Azure custom speech service, you can specify the endpoint here.


## Data types

### AzureASREnum

This enum type defines the ASR modes available with the Azure component. Values are:

* ASR_ONESHOT: represents one shot recognition for the ASR_Start function
* ASR_CONTINUOUS: represents continuous recognition for the ASR_Start function

## Functions

### ASR Start

This function starts streaming audio from the main microphone to the ASR service.

Input:

* Target: the ASR component to send audio through
* Mode: ASR_SHOT activates automatic end of speech detection. Streaming will stop as soon as two seconds of silence are detected. ASR_CONTINUOUS activates continuous recognition. Audio will keep streaming towards Azure until the service is stopped.

### ASR Stop

This function stops streaming audio from the main microphone to the ASR service. It is only needed when ASR has been started with the ASR_CONTINUOUS option.

Input:

* Target: the ASR component to send audio through

## Events

### Incoming Final Message

This event fires when the Azure service detects the end-of-speech, both for ASR_ONESHOT and for ASR_CONTINUOUS configurations. When ASR_CONTINUOUS is used, however, audio will keep being streamed even after this event is fired so that a new transcription can immediately start without calling the ASR_Start function again. Please consider this will cost more on the Azure service.

Data:

* Message: the audio transcription after detecting end-of-speech.

### Incoming Partial Message

This event fires every time a new word is detected by the Azure service. It only works for the ASR_CONTINUOUS configuration.

Data:

* Message: the partially transcribed audio each time a new word is available while streaming.
