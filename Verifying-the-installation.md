# Verifying the installation

FANTASIA ships with a test surface that lets you sanity-check that every component is wired correctly before you build anything on top of it. There are two complementary entry points:

- The **`AFANTASIATestActor`** -- a Blueprint-spawnable actor that exercises every major component end-to-end (LLM, Neo4j, Prolog, Bayesian Network, Influence Diagram, SVM, KDE, Whisper, REST TTS, ElevenLabs, LangGraph). Drop it in a level, fill in credentials in the Details panel, and click **Run All Tests**.
- The **`FANTASIATests`** automation module -- C++ unit tests runnable from UE's **Session Frontend → Automation** tab. Pure offline; ideal for CI and for catching regressions when you recompile.

Two prebuilt DLLs ship in `Plugins/FANTASIA/FANTASIA/Binaries/Win64/` (`UnrealEditor-FANTASIATests.dll` + the DebugGame variant) so the automation tests are available out of the box, no recompile required.

## Quick check: the test actor

1. In the Content Browser, search for **FANTASIA Test Actor** and drag it into any level (any project will do -- a default Empty Level is fine).
2. With the actor selected, open the **Details** panel. The `FANTASIA Tests` category groups everything by component (`|LLM`, `|Neo4j`, `|TTS`, `|ElevenLabs`, `|Whisper`, `|LangGraph`). Fill in the entries for the components you want to test online; leave the rest blank to skip them.
3. From a Level Blueprint, an editor utility, or the actor's own event graph, call **Run All Tests**.
4. Watch the on-screen messages and bind to **OnTestCompleted** / **OnAllTestsCompleted** if you want the results in a UI.

### Offline tests (always run)

These need no credentials and no external services -- they're sanity checks on the in-process components:

| Function | What it exercises |
| --- | --- |
| **Test Bayesian Network** | Build a BN, run inference, verify posteriors |
| **Test Influence Diag** | Build an Influence Diagram, run inference, verify MEU |
| **Test SVM** | Train LibSVM on separable data, predict, verify results |
| **Test KDE** | Set KDE data, evaluate density, verify PDF normalization |
| **Test Prolog Helpers** | Create Prolog terms (atoms, compounds, lists), verify properties |
| **Test Whisper Formatting** | Exercise Whisper SRT/VTT formatting and model-name parsing |
| **Test Whisper Capture** | Enumerate audio input devices (verifies the audio subsystem is functional) |

### Online tests (skipped when credentials are blank)

These need real services or local servers. Each is skipped quietly if you don't fill in the matching properties.

| Function | Required properties | What it does |
| --- | --- | --- |
| **Test LLM** | `LLMProvider`, `LLMAPIKey` (and `LLMCustomURL` if `Provider = Custom`) | Send a chat completion, verify response arrives |
| **Test Neo4j** | `Neo4jEndpoint`, `Neo4jPort` (default 7687), `Neo4jUser`, `Neo4jPassword`, `Neo4jDatabase` (optional) | Submit `RETURN 1 AS n`, verify response |
| **Test Prolog** | -- | Consult Prolog code and query for solutions (uses the embedded SWI-Prolog engine; no external service) |
| **Test Whisper Model** | `WhisperModelPath` -- absolute path or a bare filename the subsystem will search (defaults to `ggml-large-v3-turbo.bin`, which is what the bootstrap fetches) | Load the model and check status |
| **Test TTS** | `TTSEndpoint`, `TTSBody` | Synthesize text via the generic REST TTS endpoint |
| **Test ElevenLabs TTS** | `ElevenLabsKey`, `ElevenLabsVoiceID` (defaults to Rachel), `ElevenLabsModelID` (defaults to `eleven_multilingual_v2`) | Synthesize text via the ElevenLabs API |
| **Test LangGraph** | `LangGraphEndpoint`, `LangGraphPort` (default 2024), `LangGraphTestThreadID` (a fresh UUID is generated if blank) | Create a LangGraph thread, verify the ID comes back |

### Result delegates

- **OnTestCompleted** (`TestName: FString`, `bSuccess: bool`, `Message: FString`) -- fires once per individual test.
- **OnAllTestsCompleted** (`Passed: int32`, `Failed: int32`) -- fires once at the end of `RunAllTests`.

Bind these in any Blueprint to surface results into a HUD, a log file, an automated CI run, etc.

## Full automation pass

The plugin's `FANTASIATests` module is a C++ unit-test suite that runs under UE's automation framework. It does not need any external service or credentials.

1. **Window → Developer Tools → Session Frontend**.
2. Switch to the **Automation** tab.
3. Type `FANTASIA` into the filter -- all FANTASIA tests sit under the `FANTASIA.*` namespace.
4. Tick the suites you want and click **Start Tests**.

Results show in the same window, with green ticks / red crosses per test.

### Suites and what they cover

| Filter | Component | Examples of what's tested |
| --- | --- | --- |
| `FANTASIA.BayesianNetwork.*` | Bayesian Networks | Variable add, ID lookup, duplicate-arc rejection |
| `FANTASIA.InfluenceDiag.*` | Influence Diagrams | Node add, duplicate-node rejection, arc handling |
| `FANTASIA.LibSVM.*` | LibSVM | Predict-with-no-model behaviour, train+predict round-trip, empty samples |
| `FANTASIA.MathUtilities.*` | MathUtilities | `Linspace` edge cases (2/3/5 points) |
| `FANTASIA.BoltPackStream.*` | Neo4j Bolt protocol | `FBoltValue::Make*` constructors (Null, Bool, Int, ...) |
| `FANTASIA.OpenAICompatible.*` | OpenAI-Compatible LLM | Provider presets (OpenAI, Groq, Ollama, ...) |
| `FANTASIA.ElevenLabs.*` | ElevenLabs protocol | WordsFromCharacters, pronunciation application, offline payload parsing |
| `FANTASIA.Pcm16StreamDecoder.*` | TTS audio decoding | Basic decode, odd-byte carry, empty feed |
| `FANTASIA.WhisperBlueprintLibrary.*` | Whisper helper library | `GetFullText`, `GetSegmentCount`, `GetSegment` |
| `FANTASIA.Types.*` | Shared types | Default values for `FChatTurn`, `FSVMParameters`, `FWhisperConfig` |

## Component-to-test reference

Quick lookup when you're debugging one specific component and want to find the right tests:

| Wiki page | Test actor function | Automation test filter |
| --- | --- | --- |
| [Automatic Speech Recognition](https://github.com/antori82/FANTASIA/wiki/Automatic-Speech-Recognition) | `Test Whisper Capture`, `Test Whisper Formatting`, `Test Whisper Model` | `FANTASIA.WhisperBlueprintLibrary.*` |
| [Large Language Models](https://github.com/antori82/FANTASIA/wiki/Large-Language-Models) | `Test LLM` | `FANTASIA.OpenAICompatible.*` |
| LangGraph (on the LLM page) | `Test LangGraph` | -- |
| [Text To Speech](https://github.com/antori82/FANTASIA/wiki/Text-To-Speech) | `Test TTS`, `Test ElevenLabs TTS` | `FANTASIA.ElevenLabs.*`, `FANTASIA.Pcm16StreamDecoder.*` |
| [Probabilistic Graphical Models](https://github.com/antori82/FANTASIA/wiki/Probabilistic-Graphical-Models) | `Test Bayesian Network`, `Test Influence Diag` | `FANTASIA.BayesianNetwork.*`, `FANTASIA.InfluenceDiag.*` |
| [Machine Learning](https://github.com/antori82/FANTASIA/wiki/Machine-Learning) | `Test SVM` | `FANTASIA.LibSVM.*` |
| [Utilities](https://github.com/antori82/FANTASIA/wiki/Utilities) (KDE) | `Test KDE` | `FANTASIA.MathUtilities.*` |
| [Logic Programming](https://github.com/antori82/FANTASIA/wiki/Logic-Programming) | `Test Prolog`, `Test Prolog Helpers` | -- |
| [Databases](https://github.com/antori82/FANTASIA/wiki/Databases) | `Test Neo4j` | `FANTASIA.BoltPackStream.*` |
| Shared types (across pages) | -- | `FANTASIA.Types.*` |
