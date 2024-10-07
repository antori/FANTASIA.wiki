# Shared content

The FANTASIA approach to Probabilistic Graphical Models (PGMs) is built upon the [aGrUM](https://agrum.gitlab.io/) library. Shared data structures and functions allows easy switching among models. In FANTASIA, PGMs are implemented as Object variable types. Some functions and attributes are shared among objects while others are model-specific.

## Data types

### BayesianNodeTypeEnum

This enum type lists all the possible types of node in a PGM. Values are:

* NORMAL: indicates a generic aGrUM random variable;
* AMPLITUDE: indicates an aGrUM AMPLITUDE aggregator;
* AND: indicates an aGrUM AND aggregator;
* COUNT: indicates an aGrUM COUNT aggregator;
* EXISTS: indicates an aGrUM EXISTS aggregator;
* FORALL:: indicates an aGrUM FORALL aggregator;
* MAX: indicates an aGrUM MAX aggregator;
* MEDIAN: indicates an aGrUM MEDIAN aggregator;
* MIN: indicates an aGrUM MIN aggregator. 

### InferenceAlgsEnum

This enum type lists all the possible inference methods that can be used in aGrUM. Values are:

* Lazy Propagation
* ShaferShenoy
* VariableElimination

### BayesianNodeStruct

This struct hosts information about a variable node in the Bayesian network. Its fields are:

* Name: the node name;
* Variables: a list of strings representing possible variables;
* Values: a list of floats representing the values associated to the possible variables;
* Parents: a list of strings representing the variables that are parents of the node, thus influencing it.

### BayesianArcStruct

This struct hosts information about an arc between two nodes. Its fields are:

* Tail: the id of the node to which the arc is defined;
* Head: the id of the node from which the arc is defined.

## Attributes

* Nodes: a list of BayesianNodeStructs representing nodes in a PGM;
* Arcs: a list of BayesianArcStructs representing arcs in a PGM;
* InferenceAlgorithm: an InferenceAlgsEnum representing the algorithm used during inference over the network;
* Node names: a list of strings representing the names of the nodes in the PGM;
* Node descriptions: a map from strings representing node names to the corresponding descriptions.

## Functions

<p align="center">
  <img src="https://github.com/user-attachments/assets/25c1555d-d3d5-4b8e-aa50-9b1e455d1f1e"/>
</p>

### Init

This function initializes a PGM before making inference.

### MakeInference

Uses the selected inference algorithm to compute posteriors in the network.

### GetPosterior

Gets the posterior distribution after inference in the specified node.

Input: 

* Variable: the node name to get the posterior distribution from;

Output:

* Return value: a map of strings to float containing the posterior probability distribution.

### AddEvidence

This function adds evidence to a variable node in the PGM.

Input:

* Variable: the name of the node to apply evidence to;
* Data: a list of floats representing the probability distribution to apply as evidence for the node.

### EraseAllEvidence

This function erases all the applied evidence in the network.

### EraseEvidence

This function erases evidence applied on a node in the network.

Input:

* Variable: the name of the node to apply evidence to.

### GetEntropy

This function computes the entropy of the probability distribution on a specified node.

Input:

* Variable: the name of the node from which to compute entropy.

### AddDiscretizedVariable

This function adds a discretized variable node in the PGM, representing an approximation of continuous ranges of floating point values.

Input: 

* Variable: the name of the node;
* Description: the description of the node;
* MinTick: the minimum value for the discretized scale;
* MaxTick: the maximum value for the discretized scale;
* NPoints: the number of points in which to discretize the defined space;
* NodeType: the BayesianNodeTypeEnum representing the node type.

### AddLabelizedVariable

This function adds a labelized variable node in the PGM.

Input:

* Variable: the name of the node;
* Description: the description of the node;
* Labels: a list of strings representing possible label values that the variable can take.

### AddArc

This function adds an arc between two nodes in the PGM.

Input:

* Parent: the name of the parent node;
* Child: the name of the child node.

### FillWith

This function fills a probability distribution in a specified node with the same value.

Input:

* Variable: the name of the node;
* Value: the float value to fill the distribution with.

### Erase

This functions removes a node from the network.

Input:

* Variable: the name of the node.

### GetMarkovBlanketNodes

This function returns the nodes composing the Markov Blanket of a node in the PGM.

Input:

* Variable: the name of the node.

Output:

* Return value: an array of strings representing the names of the nodes in the Markov Blanket.

# Objects

## Bayesian Networks

The Bayesian Network object has all the attributes and functions shared with other PGMs. It does not add anything model-specific. Check out the [video](https://www.youtube.com/watch?v=9yT9V3cxz4M&list=PLghj5cIn1M62KXmk0u8Gk5FBgu99zuH1a&ab_channel=FANTASIA) for an advanced example of how to combine PGMs with the AI system of the Unreal Engine using Behaviour Trees.

## Influence Diagrams

Influence Diagrams are an extension of Bayesian Networks for decision making, even in sequential decision problems. They add model-specific functions to handle decision and utility nodes. Check out the [video](https://www.youtube.com/watch?v=bR-XuCOLLbA&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=8&ab_channel=FANTASIA) for an example.

TO BE UPDATED AFTER OBJECT RESTRUCTURING


