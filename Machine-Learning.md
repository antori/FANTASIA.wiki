# Support Vector Machines (LibSVM)

FANTASIA includes a full [LibSVM](https://www.csie.ntu.edu.tw/~cjlin/libsvm/) integration for Support Vector Machine (SVM) classification and regression, accessible from Blueprints. The **LibSVM** object supports multiple SVM types, kernel functions, and provides probability estimates for predictions.

## Data types

### LibSVMTypes

SVM formulation type:

- **C_SVC** -- C-Support Vector Classification
- **NU_SVC** -- Nu-Support Vector Classification
- **ONE_CLASS_SVM** -- One-Class SVM (novelty detection)
- **EPSILON_SVR** -- Epsilon-Support Vector Regression
- **NU_SVR** -- Nu-Support Vector Regression

### LibSVMKernels

Kernel function:

- **LINEAR** -- Linear kernel
- **POLYNOMIAL** -- Polynomial kernel
- **RBF** -- Radial Basis Function (Gaussian) kernel
- **SIGMOID** -- Sigmoid kernel

### FSVMParameters

Configuration for the SVM model:

- `SVMType` (LibSVMTypes) -- SVM formulation to use
- `KernelType` (LibSVMKernels) -- Kernel function
- `C` (double) -- Penalty parameter (for C_SVC, EPSILON_SVR, NU_SVR)
- `gamma` (double) -- Kernel coefficient (for RBF, POLYNOMIAL, SIGMOID)
- `degree` (double) -- Polynomial degree (default: 3)
- `coef0` (double) -- Independent term in POLYNOMIAL/SIGMOID kernels
- `nu` (double) -- Nu parameter (for NU_SVC, ONE_CLASS_SVM, NU_SVR)
- `svrEpsilon` (double) -- Epsilon in the loss function for SVR
- `cachesize` (double) -- Cache memory size in MB (default: 100)
- `epsilon` (double) -- Stopping criterion tolerance (default: 0.001)
- `shrinking` (bool) -- Whether to use the shrinking heuristic

### FCLFSample

A single sample for training or prediction:

- `sampleID` (FString) -- Identifier for the sample
- `CLFclass` (double) -- Numeric class label (used for training)
- `features` (array of double) -- Feature vector

### FCLFResult

Prediction result for a single sample:

- `sampleID` (FString) -- Identifier matching the input sample
- `probabilities` (array of double) -- Per-class probability estimates

<p align="center">
  <img src="images/libsvm_config.png"/>
</p>

## Attributes

- `trainingSet` (array of FCLFSample) -- The training data
- `SVMParameters` (FSVMParameters) -- Model configuration

## Functions

<p align="center">
  <img src="images/libsvm_functions.png"/>
</p>

### Train
Trains the SVM model on the current `trainingSet` using the configured `SVMParameters`.

### Predict
Classifies a set of samples using the trained model.
- **Input**: samples (array of FCLFSample)
- **Output**: array of FCLFResult -- one result per input sample with probability estimates

### Load
Loads a pre-trained SVM model from disk.
- **Input**: path (FString) -- file path to the serialized model
