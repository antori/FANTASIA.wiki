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



## Events

# Objects

## Bayesian Networks



## Influence Diagrams




