# Whisper (Local ASR)

FANTASIA provides local Automatic Speech Recognition through an integrated [whisper.cpp](https://github.com/ggerganov/whisper.cpp) engine. This allows fully offline speech-to-text without any cloud dependency. The system consists of three parts: a **WhisperSubsystem** for model management, a **WhisperCaptureComponent** for microphone-based audio capture and transcription, and a **WhisperBlueprintLibrary** of static helper functions.

The transcription engine runs on the CPU by default. On machines with an NVIDIA GPU, transcription can be moved to CUDA at runtime by setting the subsystem's `Backend` to GPU -- no plugin rebuild required (see [WhisperSubsystem](#whispersubsystem) below).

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

### EWhisperBackend

Selects which engine performs transcription:

- **CPU (built-in)** -- The static-linked CPU build that always ships with FANTASIA. Works on any machine.
- **GPU (CUDA, dropped-in DLL)** -- Loads `fantasia_whisper_cuda.dll` from the plugin's `Binaries/Win64/` folder at runtime. If the DLL is missing or cannot link, the subsystem falls back to CPU with a warning.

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

- `Backend` (EWhisperBackend) -- Which engine to use for transcription (default: `CPU`). Set this **before** calling any `LoadModel` function -- the backend choice is locked in at model load time. Selecting `GPU` loads `fantasia_whisper_cuda.dll` at runtime; if it is missing or cannot link, the subsystem falls back to CPU. This property is `Config`-backed, so it persists in `DefaultGame.ini`.
- `GPUDeviceIndex` (int32) -- CUDA device index to use; 0 = first device. Only relevant when `Backend` is `GPU` (default: 0, `Config`-backed).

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
Returns whether a GPU Whisper backend is available -- that is, whether `fantasia_whisper_cuda.dll` is present in the plugin's `Binaries/Win64/` folder. Note this does **not** verify that the CUDA runtime itself resolves; a model load with `Backend = GPU` may still fall back to CPU if the DLL cannot actually link.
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

The **Capture** category:

- `TranscriptionConfig` (FWhisperConfig) -- Whisper configuration to use for transcription
- `bStreamingMode` (bool) -- Enable streaming mode for continuous transcription (default: false)
- `StreamingIntervalSeconds` (float) -- How often to transcribe in streaming mode (range: 1.0-30.0, default: 5.0)
- `StreamingOverlapSeconds` (float) -- Overlap between streaming chunks to avoid cutting words (range: 0.0-5.0, default: 1.0)
- `MaxBufferDurationSeconds` (float) -- Maximum audio buffer size before auto-transcription (range: 1.0-300.0, default: 30.0)
- `VadEnergyThreshold` (float) -- Minimum peak amplitude to consider as speech (voice activity gate); set to 0.0 to disable VAD filtering (range: 0.0-1.0, default: 0.01)
- `bAutoDetectSpeech` (bool) -- Automatically detect speech start/end (default: true)
- `SilenceTimeoutSeconds` (float) -- Seconds of silence before auto-stopping (range: 0.3-10.0, default: 1.5)
- `AudioDeviceIndex` (int32) -- Audio input device index; -1 = system default

The **Noise** category controls signal conditioning applied to captured audio before it reaches Whisper. All of these properties are `Config`-backed (persisted in `DefaultGame.ini`):

- `bEnableHighPassFilter` (bool) -- Apply a high-pass filter to remove low-frequency rumble such as AC hum, fan noise, and breath thumps (default: true)
- `HighPassCutoffHz` (float) -- High-pass cutoff frequency; 80-120 Hz works well for speech (range: 20.0-300.0, default: 100.0)
- `bEnableNoiseGate` (bool) -- Apply a soft noise gate that attenuates audio below a multiple of the measured noise floor; run `CalibrateNoiseFloor` first for best results (default: true)
- `NoiseGateThresholdMultiplier` (float) -- Audio below this multiple of the measured noise floor is attenuated; falls back to `VadEnergyThreshold` if no calibration was done (range: 1.0-10.0, default: 1.5)
- `NoiseGateAttenuation` (float) -- How much to attenuate noise as a linear gain (0.0 = silence, 1.0 = passthrough); 0.1 ≈ -20 dB (range: 0.0-1.0, default: 0.1)
- `NoiseGateAttackMs` (float) -- Attack time in milliseconds -- how fast the gate opens for speech (range: 1.0-100.0, default: 5.0)
- `NoiseGateReleaseMs` (float) -- Release time in milliseconds -- how fast the gate closes after speech (range: 10.0-500.0, default: 100.0)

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
