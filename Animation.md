# Animation

The standalone Audio2Face component has been removed from FANTASIA. NVidia now provides its own official plugin for Audio2Face / ACE integration with Unreal Engine.

Audio2Face lip-sync streaming is still available through the **RESTTTSComponent** (see [Text To Speech](https://github.com/antori82/FANTASIA/wiki/Text-To-Speech#rest-tts-generic)), which can stream synthesized audio directly to Audio2Face during TTS synthesis via the A2F integration properties (A2Fpointer, EmotionParameters, A2FParameters, A2FProvider).

For standalone Audio2Face setup, please refer to NVidia's official [ACE documentation](https://docs.nvidia.com/ace/latest/index.html).
