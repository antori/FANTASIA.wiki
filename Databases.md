# Neo4j

This component provides access to a remote instance of the Neo4j graph database using the native Bolt binary protocol. Two transport options are supported -- plain TCP (the framing native Neo4j drivers use; recommended) and WebSocket (for browser-derived clients or HTTP-proxied environments) -- and TLS encryption can be applied to either, yielding the same connection matrix as official Neo4j drivers. Connections to Neo4j Aura or other clustered deployments are handled transparently via Bolt routing discovery.

Check out the [video](https://www.youtube.com/watch?v=3WzHU4pFIPo&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=3&ab_channel=FANTASIA) for an example.

## Configuration

<p align="center">
  <img src="images/neo4j_config.png"/>
</p>

The configuration section of the component has the following fields:

* **Endpoint**: the hostname or full Bolt URL of the Neo4j instance. Accepts plain hostnames (e.g. `localhost`) as well as Bolt URL schemes:
  * `bolt://` and `bolt+s://` -- direct connection (the `+s` variant auto-enables `UseSSL`).
  * `neo4j://` and `neo4j+s://` -- routing-aware (used by clusters and Neo4j Aura); the component performs a routing discovery handshake and reconnects to the appropriate backend automatically.
* **Port**: the Neo4j Bolt listener port (Default: `7687`).
* **User**: the Neo4j authentication username.
* **Password**: the Neo4j authentication password.
* **Transport**: the Bolt framing to use (Default: `Plain TCP (recommended)`). Native Neo4j drivers and `cypher-shell` use plain TCP, and that is the right choice for Aura, local Neo4j, and almost every production deployment. Choose `WebSocket (browser/legacy)` only when connecting to a browser-style HTTP-Upgrade endpoint.
* **UseSSL**: when enabled, the connection is encrypted (TLS over plain TCP via OpenSSL, or WSS for the WebSocket transport). Auto-enabled for `bolt+s://` and `neo4j+s://` endpoint schemes (Default: `false`).

> `Transport` and `UseSSL` are **orthogonal**: you can run plain TCP with or without TLS, and WebSocket with or without TLS, for a total of four valid combinations. The defaults (Plain TCP, no SSL) are the right choice for a local Neo4j instance; for Neo4j Aura you typically use a `neo4j+s://` endpoint, which leaves Transport on Plain TCP and turns UseSSL on automatically.

## Data types

### Neo4jOperationEnum

This enum type defines the query modes available when submitting queries to Neo4j. Values are:

* SINGLE_REQUEST: Send and commit a query. The transaction is automatically opened and committed;
* BEGIN_TRANSACTION: Open a transaction and execute a query in it without committing the transaction;
* COMMIT_TRANSACTION: Send a query in a specified transaction and commit the transaction;
* ROLLBACK_TRANSACTION: Send a query in a specified transaction and roll it back;
* ADD_TO_TRANSACTION: Add a query to an open transaction and do not commit it.

### Neo4jResponse

This object contains the table result of a query returned by the Neo4j component. It contains the following properties:

* TransactionID (String): the ID of the transaction the response refers to;
* Headers (Array of strings): the list of column names in the response table;
* Rows (Array of Neo4jResultRows): the list of rows composing the response table. Each row is represented by a Neo4jResultRow object.

### Neo4jResultRow

This object contains a single row of the results table. It contains the following properties:

* Cells: A Map using, as keys, the column names of the results table. The Map values are the results returned by Neo4j, represented by Neo4jResultCell objects.

### Neo4jResultCell

This object represents a cell in a results row from the table returned by Neo4j. It is an abstract class grouping all the different kinds of results that Neo4j can return: Neo4jResultCellNode, Neo4jResultCellRelationship and Neo4jResultCellSimple

### Neo4jResultCellNode

This object represents a results cell containing a Neo4j node. It contains the following properties:

* Labels: A list of strings representing the Neo4j node labels;
* ID: An integer representing the node ID (to be converted in the new elementID string used by more recent versions of Neo4j);
* Properties: A Map using, as keys, the property names of the represented node. The Map values are the corresponding property values in Neo4j.

### Neo4jResultCellRelationship

This object represents a results cell containing a Neo4j relationship. It contains the following properties:

* Label: A string representing the Neo4j relationship label;
* ID: An integer representing the node ID (to be converted in the new elementID string used by more recent versions of Neo4j);
* Properties: A Map using, as keys, the property names of the represented node. The Map values are the corresponding property values in Neo4j.


### Neo4jResultCellSimple

This object represents a results cell containing a Neo4j value. It contains the following properties:

* Value: A string representing the value returned by Neo4j;

## Functions

<p align="center">
  <img src="images/neo4j_functions.png"/>
</p>

### Submit query

This function sends a query to the Neo4j database with the specified configuration.

Input:

* Target: the Neo4j Component to send the query through;
* Query: the Cypher query to send;
* Operation: the operation type to use (among the Neo4jOperationEnum values);
* Transaction ID (Optional): the transaction ID to execute the query in. Will be returned by the event reporting the Neo4j result;
* Parameters (Optional): A Map using, as keys, the parameter names in the Neo4j query and, as values, the values corresponding to the parameters;
* Database: The database name on which to execute the query.

## Events

<p align="center">
  <img src="images/neo4j_events.png"/>
</p>

### Incoming Response

This event fires when the Neo4j result to a submitted query is available.

Data:

* Response transaction ID: the transaction ID corresponding to the submitted query;
* Neo4j response headers: the list of column names in the results table;
* Neo4j response rows: the list of rows in the results table.

## Attributes

In addition to the configuration fields above, the component exposes one Blueprint-readable runtime attribute:

* **Response** (`FString`, BlueprintReadOnly): raw text of the most recent server response. Intended for debugging -- the structured result is delivered via the **Incoming Response** event.