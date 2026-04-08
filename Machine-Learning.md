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
- `C` (float) -- Penalty parameter (for C_SVC, EPSILON_SVR, NU_SVR)
- `gamma` (float) -- Kernel coefficient (for RBF, POLYNOMIAL, SIGMOID)
- `degree` (int) -- Polynomial degree
- `coef0` (float) -- Independent term in POLYNOMIAL/SIGMOID kernels
- `nu` (float) -- Nu parameter (for NU_SVC, ONE_CLASS_SVM, NU_SVR)
- `svrEpsilon` (float) -- Epsilon in the loss function for SVR
- `cachesize` (float) -- Cache memory size in MB
- `epsilon` (float) -- Stopping criterion tolerance
- `shrinking` (bool) -- Whether to use the shrinking heuristic

### FCLFSample

A single sample for training or prediction:

- `sampleID` (FString) -- Identifier for the sample
- `CLFclass` (FString) -- Class label (used for training)
- `features` (array of float) -- Feature vector

### FCLFResult

Prediction result for a single sample:

- `sampleID` (FString) -- Identifier matching the input sample
- `probabilities` (map of FString to float) -- Per-class probability estimates

## Attributes

- `trainingSet` (array of FCLFSample) -- The training data
- `SVMParameters` (FSVMParameters) -- Model configuration

## Functions

### Train
Trains the SVM model on the current `trainingSet` using the configured `SVMParameters`.

### Predict
Classifies a set of samples using the trained model.
- **Input**: samples (array of FCLFSample)
- **Output**: array of FCLFResult -- one result per input sample with probability estimates

### Load
Loads a pre-trained SVM model from disk.
- **Input**: path (FString) -- file path to the serialized model
