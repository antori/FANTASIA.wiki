# Neo4j

This component provides access to a remote instance of the Neo4j graph database using the native Bolt binary protocol over TCP or WebSocket. This provides efficient, direct communication with Neo4j without the overhead of HTTP. Check out the [video](https://www.youtube.com/watch?v=3WzHU4pFIPo&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=3&ab_channel=FANTASIA) for an example.

## Configuration

<p align="center">
  <img src="https://github.com/user-attachments/assets/24580012-0479-4987-a01a-9f6f704ad65a"/>
</p>

The configuration section of the component has the following fields:

* Endpoint: the hostname or address of the Neo4j instance (e.g. "localhost")
* Port: the Neo4j Bolt port (Default: 7687)
* User: the Neo4j instance username
* Password: the Neo4j instance password
* UseSSL: when enabled, uses TCP+TLS (OpenSSL) instead of WebSocket transport for the Bolt connection (Default: false)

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
  <img src="https://github.com/user-attachments/assets/224281d4-c213-42a4-a594-b849d238f5e7"/>
</p>

### Submit query

This function sends a query to the Neo4j database with the specified configuration.

Input:

* Target: the Neo4j Component to send the query through;
* Query: the Cypher query to send;
* Operation: the operation type to use (among the Nel4jOperationEnum values);
* Transaction ID (Optional): the transaction ID to execute the query in. Will be returned by the event reporting the Neo4j result;
* Parameters (Optional): A Map using, as keys, the parameter names in the Neo4j query and, as values, the values corresponding to the parameters;
* Database: The database name on which to execute the query.

## Events

<p align="center">
  <img src="https://github.com/user-attachments/assets/9628e712-1c70-42c9-af9e-30162402db18"/>
</p>

### Incoming Response

This event fires when the Neo4j result to a submitted query is available.

Data:

* Response transaction ID: the transaction ID corresponding to the submitted query;
* Neo4j response headers: the list of column names in the results table;
* Neo4j response rows: the list of rows in the results table.