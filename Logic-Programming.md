# SWI-Prolog

FANTASIA embeds a full [SWI-Prolog](https://www.swi-prolog.org/) engine, accessible from Blueprints via the **SWIPrologComponent**. All Prolog queries execute on a dedicated background thread, with results delivered through events on the game thread. This allows complex logic programming operations without blocking the main game loop.

## Data types

### SWIPrologOperation

Operators used in rule bodies to compose logical and arithmetic expressions:

- **AND** -- Logical conjunction
- **OR** -- Logical disjunction
- **CONDITION** -- Conditional (if-then)
- **EQUAL** -- Unification (=)
- **UNEQUAL** -- Negation of unification (\=)
- **IS** -- Arithmetic evaluation
- **PLUS** -- Addition
- **MINUS** -- Subtraction
- **MULTIPLY** -- Multiplication
- **DIVIDE** -- Division
- **LESSTHAN** -- Less than (<)
- **MORETHAN** -- Greater than (>)
- **LESSOREQUAL** -- Less or equal (=<)
- **MOREOREQUAL** -- Greater or equal (>=)
- **TERMNOTEQUAL** -- Term inequality (\==)
- **TERMEQUAL** -- Term equality (==)

### Term hierarchy

Prolog terms are represented as a UObject hierarchy, all deriving from **USWIPrologTerm** (itself a subclass of **USWIPrologObject**):

| Class | Description | Key properties |
|-------|-------------|----------------|
| **USWIPrologAtom** | A symbolic constant | `atomValue` (FString) |
| **USWIPrologVariable** | A logic variable | `varName` (FString) |
| **USWIPrologInteger** | An integer literal | `intValue` (int32) |
| **USWIPrologFloat** | A floating-point literal | `floatValue` (float) |
| **USWIPrologCompound** | A compound term f(a,b,...) | `compoundName` (FString), `arguments` (array of USWIPrologTerm) |
| **USWIPrologList** | A proper list [a,b,c] | `elements` (array of USWIPrologTerm) |
| **USWIPrologHeadToTail** | A head-tail list [H\|T] | `headElements` (array of USWIPrologTerm), `tail` (USWIPrologTerm) |
| **USWIPrologCut** | The cut (!) operator | -- |

Additional structural types:

| Class | Description | Key properties |
|-------|-------------|----------------|
| **USWIPrologRule** | A Prolog rule (head :- body) | `head` (USWIPrologTerm), `body` (USWIPrologObject) |
| **USWIPrologRuleBody** | Binary operator expression | `firstRule` (USWIPrologObject), `secondRule` (USWIPrologObject), `prologOperator` (SWIPrologOperation) |

### USWIPrologSolution

Represents a single solution to a query.

- `resultSet` (array of FString) -- Variable bindings as strings
- `verified` (bool) -- Whether the solution was verified

### FSWIPrologResponse

Aggregated query response.

- `queryName` (FString) -- Name of the query predicate
- `arity` (int) -- Arity of the query predicate
- `results` (array of USWIPrologSolution) -- All solutions found

## Helper Functions

The **USWIPrologHelpers** Blueprint Function Library provides static factory functions for constructing Prolog terms in Blueprints:

<p align="center">
  <img src="images/prolog_helpers.png"/>
</p>

### Make Prolog Atom
Creates an atom term.
- **Input**: Value (FString)
- **Output**: USWIPrologAtom

### Make Prolog Variable
Creates a logic variable.
- **Input**: Name (FString)
- **Output**: USWIPrologVariable

### Make Prolog Compound
Creates a compound term with the given functor and arguments.
- **Input**: Name (FString), Arguments (array of USWIPrologTerm)
- **Output**: USWIPrologCompound

### Make Prolog Integer
Creates an integer term.
- **Input**: Value (int32)
- **Output**: USWIPrologInteger

### Make Prolog Float
Creates a floating-point term.
- **Input**: Value (float)
- **Output**: USWIPrologFloat

### Make Prolog List
Creates a list from an array of terms.
- **Input**: Elements (array of USWIPrologTerm)
- **Output**: USWIPrologList

## Component Functions

<p align="center">
  <img src="images/prolog_component_config.png"/>
</p>

The **USWIPrologComponent** is an Actor Component (`BlueprintSpawnableComponent`) that provides the full Prolog API.

<p align="center">
  <img src="images/prolog_functions.png"/>
</p>

### Submit query
Submits a structured term-based query.
- **Input**: inRuleOrFact (USWIPrologTerm)

### Submit query string
Submits a query as a Prolog string (e.g. `"parent(tom, X)"`).
- **Input**: Query (FString)

### Find all solutions
Finds all solutions for a query at once. Results are delivered via the **AllSolutionsReady** event.
- **Input**: Query (FString)

### Next solution
Requests the next solution for the current open query. Delivered via the **SolutionAvailable** event.

### Assert
Asserts a rule or fact into the Prolog database.
- **Input**: prologObject (USWIPrologObject), asFirstClause (bool) -- if true, inserts as the first clause (asserta), otherwise as the last (assertz)

### Retract
Retracts (removes) a matching rule or fact from the database.
- **Input**: ruleOrFact (USWIPrologTerm)

### Open Prolog file
Consults (loads) a Prolog source file.
- **Input**: filename (FString) -- path to the .pl file

### Consult string
Consults Prolog code provided as a string.
- **Input**: PrologCode (FString) -- Prolog source code to load

## Events

<p align="center">
  <img src="images/prolog_events.png"/>
</p>

### SolutionAvailable
Fires when a single solution is ready (after **Submit query**, **Submit query string**, or **Next solution**).
- **Data**: solution (USWIPrologSolution)

### AllSolutionsReady
Fires when all solutions have been collected (after **Find all solutions**).
- **Data**: Solutions (array of USWIPrologSolution)

### QueryFailed
Fires when a query encounters an error.
- **Data**: ErrorMessage (FString)
