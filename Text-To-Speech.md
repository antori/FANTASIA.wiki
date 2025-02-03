# Shared content

The FANTASIA components to obtain Text-to-Speech (TTS) audio share a set of basic functions to make it easy to switch between one another.

## Data types

### TTSTimedStruct

This structure holds timing information for synthesized speech segments, like word start times (in seconds). Its fields are:

* Time: the time start of the segment;
* Data: a string representing the segment (e.g. a word).

## Functions

<p align="center">
  <img src="https://github.com/user-attachments/assets/c02bc525-42ce-49a0-92d1-7a7d58bae38d"/>
</p>

### TTS Start

This function starts the synthesis process with the TTS service of choice.

Input:

* Target: the component through which to obtain the synthesis;
* SSML: the content to be synthesized. You can either send a simple sentence or use SSML tags to control the synthesis. <speak> tags are added automatically so there is no need to insert these;
* ID: the ID to store the synthesized audio for later retrieval (useful for pre-synthesis).

### Get Sound

This function returns the sythesized audio associated with the specified ID.

Input:

* Target: the component through which to obtain the synthesized audio;
* ID: the ID of the synthesized audio to retrieve.

### Get Raw Sound

This function returns the sythesized audio associated with the specified ID as an array of floats. This is mainly intended to communicate with the Audio2Face component after changes that occurred in Unreal 5.5.

Input:

* Target: the component through which to obtain the synthesized audio;
* ID: the ID of the synthesized audio to retrieve.

## Events

<p align="center">
  <img src="https://github.com/user-attachments/assets/00a6d442-badd-4ff2-9727-98103860db15"/>
</p>

## SynthesisReady

This event fires as soon as the synthesized audio is received from the chosen service.

Data:

* ID: a string representing the ID of the requested synthesis.

# Azure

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

# Amazon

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
* SSML: the content to be synthesized. You can either send a simple sentence or use SSML tags to control the synthesis. <speak> tags are added automatically so there is no need to insert these;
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

Sinec AWS Polly fully supports SSML, using the \<mark\> tag will produce timing information for specific words. Please refer to SSML documentation for information about the use of the \<mark\> tag. This only works with Standard voices. This function returns the code and the timing of marked words, as obtained from the Amazon Polly service.

Input:

* Target: the component through which to obtain the \<mark\> notifies;
* ID: the ID of the synthesized audio.

Output:

Return value: an array of TTSTimedStructs containing information about the timing of each word.

# ElevenLabs

The ElevenLabs component allows to call the TTS service provided by ElevenLabs.

## Configuration

<p align="center">
  <img src="https://github.com/user-attachments/assets/3f773cc7-3cea-4fae-a10a-2087358748de"/>
</p>

The configuration section of the component has the following fields:

VoiceID: the ID of the ElevenLabs voice to use;
ModelID: the ID of the specific model to use;
Key: the secret key to access the ElevenLabs service.

