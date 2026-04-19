# Shared content

The FANTASIA approach to Probabilistic Graphical Models (PGMs) is built upon the [aGrUM](https://agrum.gitlab.io/) library. Shared data structures and functions allows easy switching among models. In FANTASIA, PGMs are implemented as Object variable types. Some functions and attributes are shared among objects while others are model-specific.

## Data types

### BayesianNodeTypeEnum

This enum type lists all the possible types of node in a Bayesian Network. Values are:

* NORMAL: indicates a generic aGrUM random variable;
* AMPLITUDE: indicates an aGrUM AMPLITUDE aggregator;
* AND: indicates an aGrUM AND aggregator;
* COUNT: indicates an aGrUM COUNT aggregator;
* EXISTS: indicates an aGrUM EXISTS aggregator;
* FORALL: indicates an aGrUM FORALL aggregator;
* MAX: indicates an aGrUM MAX aggregator;
* MEDIAN: indicates an aGrUM MEDIAN aggregator;
* MIN: indicates an aGrUM MIN aggregator. 

### InfluenceNodeTypeEnum

This enum type lists the possible types of node in an Influence Diagram. Values are:

* CHANCE: a chance (random) node;
* UTILITY: a utility (value) node;
* DECISION: a decision node.

### InferenceAlgsEnum

This enum type lists all the possible inference methods that can be used for Bayesian Networks. Values are:

* Lazy Propagation
* Shafer Shenoy Inference
* Variable Elimination

### InferenceIDAlgsEnum

This enum type lists the inference methods available for Influence Diagrams. Values are:

* ShaferShenoyLIMID

### BayesianNodeStruct

This struct hosts information about a variable node in the Bayesian network. Its fields are:

* Name: the node name;
* Variables: a list of strings representing possible variables;
* Values: a list of doubles representing the values associated to the possible variables;
* Parents: a list of strings representing the variables that are parents of the node, thus influencing it.

### BayesianArcStruct

This struct hosts information about an arc between two nodes. Its fields are:

* Tail: the id of the node to which the arc is defined;
* Head: the id of the node from which the arc is defined.

### InfluenceDiagNodeStruct

This struct hosts information about a variable node in an Influence Diagram. Its fields are:

* Name: the node name;
* Variables: a list of strings representing possible variables;
* Values: a list of floats representing the values associated to the possible variables;
* Parents: a list of strings representing the variables that are parents of the node;
* NodeType: an InfluenceNodeTypeEnum indicating whether this is a CHANCE, UTILITY, or DECISION node.

### InfluenceDiagArcStruct

This struct hosts information about an arc in an Influence Diagram. Its fields are:

* Tail: the id of the source node;
* Head: the id of the destination node.

## Attributes

* Nodes: a list of node structs (BayesianNodeStruct or InfluenceDiagNodeStruct) representing nodes in a PGM;
* Arcs: a list of strings representing arcs in a PGM;
* Node names: a list of strings representing the names of the nodes in the PGM;
* Node descriptions: a map from strings representing node names to the corresponding descriptions.

## Functions

<p align="center">
  <img src="images/pgm_shared_functions.png"/>
</p>

### Init

This function initializes a PGM before making inference.

### MakeInference

Uses the selected inference algorithm to compute posteriors in the network. This operation runs asynchronously -- the **InferenceReady** event fires when the computation completes.

### GetPosterior

Gets the posterior distribution after inference in the specified node.

Input: 

* Variable: the node name to get the posterior distribution from;

Output:

* Return value: a map of strings to float containing the posterior probability distribution.

### GetEntropy

This function computes the entropy of the probability distribution on a specified node.

Input:

* Variable: the name of the node from which to compute entropy.

<p align="center">
  <img src="images/pgm_evidence_functions.png"/>
</p>

### EraseAllEvidence

This function erases all the applied evidence in the network.

### EraseEvidence

This function erases evidence applied on a node in the network.

Input:

* Variable: the name of the node to erase evidence from.

<p align="center">
  <img src="images/pgm_construction_functions.png"/>
</p>

### AddDiscretizedVariable

This function adds a discretized variable node in the PGM, representing an approximation of continuous ranges of floating point values.

Input: 

* Variable: the name of the node;
* Description: the description of the node;
* MinTick: the minimum value for the discretized scale;
* MaxTick: the maximum value for the discretized scale;
* NPoints: the number of points in which to discretize the defined space;
* NodeType: the node type enum (BayesianNodeTypeEnum for BNs, InfluenceNodeTypeEnum for IDs).

### AddLabelizedVariable

This function adds a labelized variable node in the PGM.

Input:

* Variable: the name of the node;
* Description: the description of the node;
* Labels: a list of strings representing possible label values that the variable can take;
* NodeType (Influence Diagrams only): the InfluenceNodeTypeEnum for the node.

### AddArc

This function adds an arc between two nodes in the PGM.

Input:

* Parent: the name of the parent node;
* Child: the name of the child node.

### FillWith (Bayesian Networks only)

This function fills a probability distribution in a specified node with the same value. This function is only available on Bayesian Networks, not on Influence Diagrams.

Input:

* Variable: the name of the node;
* Value: the float value to fill the distribution with.

### FillCPT

This function explicitly sets the Conditional Probability Table values for a node.

Input:

* Variable: the name of the node;
* Values: an array of floats representing the CPT values in row-major order.

### Erase

This functions removes a node from the network.

Input:

* Variable: the name of the node.

### IdFromName

This function returns the internal aGrUM node ID for a named variable.

Input:

* Variable: the name of the node.

Output:

* Return value: an integer representing the internal node ID.

## Events

<p align="center">
  <img src="images/pgm_events.png"/>
</p>

### InferenceReady

This event fires when an asynchronous MakeInference call completes. Bind to this event to be notified when posteriors are available for querying.

# Objects

## Bayesian Networks

The Bayesian Network object supports all the shared attributes and functions above, plus the following model-specific features.

Check out the [video](https://www.youtube.com/watch?v=9yT9V3cxz4M&list=PLghj5cIn1M62KXmk0u8Gk5FBgu99zuH1a&ab_channel=FANTASIA) for an advanced example of how to combine PGMs with the AI system of the Unreal Engine using Behaviour Trees.

### Attributes

* InferenceAlgorithm: an InferenceAlgsEnum representing the algorithm used during inference (default: ShaferShenoy).

### Functions

<p align="center">
  <img src="images/bn_functions.png"/>
</p>

#### SetBN

Loads a Bayesian Network structure from a BIF file.

Input:

* Filename: the path to the BIF file to load.

#### SetEvidence

This function sets soft evidence on a variable node. Note: this replaces the previous `AddEvidence` function.

Input:

* Variable: the name of the node to apply evidence to;
* Data: a list of floats representing the probability distribution to apply as evidence for the node.

#### GetMarkovBlanketNodes

This function returns the nodes composing the Markov Blanket of a node in the PGM.

Input:

* Variable: the name of the node.

Output:

* Return value: an array of strings representing the names of the nodes in the Markov Blanket.

#### WriteBIF

Exports the Bayesian Network to a BIF file.

Input:

* File: the file path to write to.

## Influence Diagrams

Influence Diagrams are an extension of Bayesian Networks for decision making, even in sequential decision problems. They add model-specific functions to handle decision and utility nodes. Check out the [video](https://www.youtube.com/watch?v=bR-XuCOLLbA&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=8&ab_channel=FANTASIA) for an example.

### Functions

<p align="center">
  <img src="images/id_functions.png"/>
</p>

#### AddEvidence

This function adds evidence to a variable node in the Influence Diagram.

Input:

* Variable: the name of the node to apply evidence to;
* Data: a list of floats representing the probability distribution to apply as evidence.

#### FillUtility

This function fills the utility table of a utility node.

Input:

* Variable: the name of the utility node;
* Values: an array of floats representing the utility values.

#### GetPosteriorUtility

Gets the expected utility distribution for a node after inference.

Input:

* Variable: the node name.

Output:

* Return value: a map of strings to float containing the expected utility for each value.

#### GetMEU

Gets the Maximum Expected Utility across the diagram.

Output:

* Return value: a map of strings to float representing the MEU results.

#### OptimalDecision

Gets the optimal decision for a decision node after inference.

Input:

* Variable: the name of the decision node.

Output:

* Return value: a map of strings to FArrayFloat representing the optimal decision policy.

#### DecisionOrderExists

Checks whether a valid temporal ordering of decisions exists in the diagram.

Output:

* Return value: a boolean.

#### DecisionOrder

Returns the temporal ordering of decision nodes.

Output:

* Return value: an array of integers representing the node IDs in decision order.

#### WriteBIFXML

Exports the Influence Diagram to a BIFXML file.

Input:

* File: the file path to write to.
