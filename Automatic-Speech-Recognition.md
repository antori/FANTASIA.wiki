# Azure

This component provides access to the Automatic Speech Recognition service from Microsoft Azure. It supports both continuous and one shot recognition in multiple languages. Check out the [video](https://www.youtube.com/watch?v=IpeoVG7D9gw&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=4&ab_channel=FANTASIA) to see how to combine ASR with database querying.

## Configuration

<p align="center">
  <img src="https://github.com/user-attachments/assets/32528598-bdf1-465e-bc39-3d33b33b5676"/>
</p>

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

<p align="center">
  <img src="https://github.com/user-attachments/assets/f6550de7-4110-4578-8201-507e95844b3c"/>
</p>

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

<p align="center">
  <img src="https://github.com/user-attachments/assets/65656681-818f-43c4-b245-48fab098dff9"/>
</p>

### Incoming Final Message

This event fires when the Azure service detects the end-of-speech, both for ASR_ONESHOT and for ASR_CONTINUOUS configurations. When ASR_CONTINUOUS is used, however, audio will keep being streamed even after this event is fired so that a new transcription can immediately start without calling the ASR_Start function again. Please consider this will cost more on the Azure service.

Data:

* Message: the audio transcription after detecting end-of-speech.

### Incoming Partial Message

This event fires every time a new word is detected by the Azure service. It only works for the ASR_CONTINUOUS configuration.

Data:

* Message: the partially transcribed audio each time a new word is available while streaming.