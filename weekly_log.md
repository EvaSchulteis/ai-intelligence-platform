# Weekly Engineering Log

## Week of 11/9/2026

### What I built
- Refactored the shared HTTP function to support optional query parameters and headers, preparing it for reuse by the SEC adapter.

### Engineering concepts I learned
**Type annotations vs. runtime validation**
- Type annotations tell developers and tools what types are expected. Python doesn't automatically enforce them at runtime.
- Runtime type validation explicitly checks values and rejects incorrect types.

**Python function arguments**
- Default argument values allow functions to support optional parameters. For example, dict | None = None allows an argument to accept either a dictionary or None.
- Python assigns positional arguments based on their position in a function signature. Keyword arguments make calls clearer and reduce the risk of accidentally passing values to the wrong parameters.

**Environment variables and configuration**
- Environment variables provide configuration to a running process, independently of application source code.
- python-dotenv is a third-party library that loads values from a .env file into the process environment.
- os.environ provides access to environment variables from Python.
- Different environments (local development, Databricks jobs, etc.) can supply configuration differently while the application uses the same interface.

### Engineering principles I practiced
- Keep configuration loading at the application boundary rather than embedding it in individual integrations.

### Mental model that clicked
- A .env file is not itself the environment. It's a convenient local source of configuration that can be loaded into the process environment.
- The application doesn't need to know where an environment variable originated. It only needs to know how to retrieve it.
- A Python module can serve as both a reusable collection of functionality and an executable program. The __name__ conditional distinguishes those use cases.

### Decisions made
- Keep .env out of version control while committing .env.example as a configuration template.

### Connections I noticed
- The shared HTTP function developed for GitHub can now support another external source without introducing SEC-specific behavior into the generic layer.
- Configuration management is another example of separating responsibilities: the application initializes the environment, while individual integrations consume the configuration they require.


## Week of 2026-08-10

### What I built
- Created a second ingestion source for Clearbit and a test for it.
- Extracted the HTTP request/retry mechanism into http.py, leaving source-specific policy in Crunchbase and Clearbit.
- Built company_source.py as an orchestration layer that tries company sources in order and falls back when a source raises CompanySourceError.
- Added CompanySourceError and CompanyNotFoundError as domain-level errors to create explicit boundaries between source failures and orchestration failure.
- Wired the source orchestrator into application.py and verified the full Crunchbase → Clearbit → CompanyNotFoundError flow end-to-end.
- Added tests covering success, retry, non-retryable failure, source failure, fallback, and all-sources-failed behavior.

### Engineering concepts I learned
- Separation of mechanism from policy: reusable mechanisms can accept source-specific policy rather than owning that policy themselves.
- Dependency injection: company_source.py receives an ordered list of source functions rather than knowing which sources exist.
- Exception translation across abstraction boundaries: source modules translate external/request errors into CompanySourceError, while the orchestrator translates "all sources failed" into CompanyNotFoundError.
- Behavioral testing / testing contracts: tests should protect observable behavior rather than implementation details.
- Testing with fake dependencies: orchestrator tests can use fake source functions rather than invoking HTTP or source-specific logic.
- Callable typing: list[Callable[[str], Company]] describes the interface expected of the source functions.

### Engineering principles I practiced
- Patch the name where the code under test looks it up, not necessarily where the function was originally defined.
- Refactoring a responsibility boundary means refactoring the tests around that boundary too. 
- An iterator can give a test double a sequence of behaviors across successive calls.
- Separate mechanism from policy, and introduce abstractions when duplication/complexity gives you a concrete reason to.
- Design tests around the behavior a component promises, rather than how it happens to implement that behavior.

### Mental model that clicked
- Each layer translates the complexity below it into a simpler contract for the layer above it.

### Decisions made
- Abstracted the HTTP operation from the source-specific policy in crunchbase.py and clearbit.py.
- Kept retry configuration and retry decisions source-specific.
- Used CompanySourceError as the boundary between source-specific failures and orchestration.
- Used CompanyNotFoundError for the distinct case where all available sources fail.

### Connections I noticed
- Testing and architecture are connected: moving a responsibility means moving/refocusing the tests around the new boundary.
- Abstractions should be earned by a concrete problem rather than introduced speculatively.
- Domain-level errors can act as interfaces between layers, allowing higher layers to remain ignorant of lower-level implementation details.

## Weeks of 2026-10-25 and Nov 2

### What I built
- Added successful_repository_count, total_repositories_attempted, and success_rate to the GitHubCollectionResult domain model. Updated github_collection.py and added tests covering empty language responses and empty repository collections.
- Designed and implemented the financial domain models:
  - FinancialFact: represents an individual SEC-reported financial fact while preserving source metadata.
  - FinancialConceptOutcome: represents the collection outcome for an individual financial concept.
  - FinancialCollectionFailure: records failures encountered during collection.
  - FinancialCollectionResult: aggregates facts, concept outcomes, and failures, with derived count properties.
- Added runtime validation and tests for the financial domain models, including validation of collection types and their contents.

### Engineering concepts I learned
- pytest.mark.parametrize lets me test multiple inputs against the same expected behavior without duplicating test functions.
- Python's all() function evaluates whether every item in an iterable satisfies a condition. Combined with isinstance(), it can validate the contents of a collection.
- Dataclass type annotations do not automatically enforce types at runtime. Explicit validation, such as isinstance(), is needed when an invariant must be enforced during object construction.
- Python's not operator reverses a Boolean value. Empty strings are falsy, which makes expressions like not self.concept.strip() useful for validating whitespace-only input.

### Engineering principles I practiced
- Derived properties should be calculated from existing data rather than stored redundantly. This avoids inconsistencies between stored counts and the underlying collections.
- Domain models should enforce their own intrinsic invariants, while orchestration code is responsible for coordinating operations and assembling results.
- Tests should isolate the behavior being tested. Supporting objects and fixtures should be valid so that failures occur at the intended boundary.
- Reusable infrastructure should handle generic concerns, while source-specific adapters should handle the details of individual APIs.
- Prefer simple domain models and defer additional complexity until implementation reveals a concrete need.

### Mental model that clicked
- An Enum constrains the values that can be represented by that Enum. It does not automatically constrain every variable or object annotated to use it. That's the distinction between defining a type and enforcing that type at runtime.
- all(isinstance(item, ExpectedType) for item in collection) checks every item in a collection, not just whether the collection itself is a list.
- There is a difference between validating the structure of a result object and validating the consistency of the entire collection process. The result model can enforce its own structure without taking responsibility for auditing orchestration logic.

### Decisions made
**SEC financial data architecture**
- Preserve SEC-reported observations faithfully during ingestion rather than deriving standalone quarters during extraction.
- Use FinancialFact as the source-faithful domain model. Retain relevant SEC metadata, including CIK, accession number, frame, fiscal year, fiscal period, and filing form.
- Defer analytical transformations such as deriving standalone quarters and Q4 revenue to downstream processing.
**SEC ingestion responsibilities**
- `fetch_company_facts()`: Make the SEC request and return the raw response
- `extract_financial_facts()`: Find the requested concepts and extract their observations
- `transform_financial_fact()`: Convert one extracted observation into a FinancialFact
- `collect_financial_data()`: Coordinate the process and assemble the result
- Fetch Company Facts once per company rather than making a separate API request for each concept.
- Use a general financial collection failure model rather than prematurely introducing a detailed failure taxonomy.
Shared HTTP infrastructure
- Extend the generic HTTP function to support optional query parameters and headers so different source adapters can reuse it.
- Use keyword arguments at call sites to make parameter mapping explicit and reduce positional argument errors.

### Connections I noticed
- The financial collection models follow patterns established in the GitHub collection implementation. In particular, both result models aggregate successful records and failures while deriving counts from their underlying collections.
- The distinction between source extraction and analytical transformation connects to the separation between ingestion and downstream dbt modeling: ingestion preserves source information, while analytical models apply business logic.
- Runtime validation in domain models complements static type annotations. Annotations communicate expectations to developers and tooling; runtime checks protect object construction when those expectations are violated.

## Week of 2026-08-10

### What I built
- Created a second ingestion source for Clearbit and a test for it.
- Extracted the HTTP request/retry mechanism into http.py, leaving source-specific policy in Crunchbase and Clearbit.
- Built company_source.py as an orchestration layer that tries company sources in order and falls back when a source raises CompanySourceError.
- Added CompanySourceError and CompanyNotFoundError as domain-level errors to create explicit boundaries between source failures and orchestration failure.
- Wired the source orchestrator into application.py and verified the full Crunchbase → Clearbit → CompanyNotFoundError flow end-to-end.
- Added tests covering success, retry, non-retryable failure, source failure, fallback, and all-sources-failed behavior.

### Engineering concepts I learned
- Separation of mechanism from policy: reusable mechanisms can accept source-specific policy rather than owning that policy themselves.
- Dependency injection: company_source.py receives an ordered list of source functions rather than knowing which sources exist.
- Exception translation across abstraction boundaries: source modules translate external/request errors into CompanySourceError, while the orchestrator translates "all sources failed" into CompanyNotFoundError.
- Behavioral testing / testing contracts: tests should protect observable behavior rather than implementation details.
- Testing with fake dependencies: orchestrator tests can use fake source functions rather than invoking HTTP or source-specific logic.
- Callable typing: list[Callable[[str], Company]] describes the interface expected of the source functions.

### Engineering principles I practiced
- Patch the name where the code under test looks it up, not necessarily where the function was originally defined.
- Refactoring a responsibility boundary means refactoring the tests around that boundary too. 
- An iterator can give a test double a sequence of behaviors across successive calls.
- Separate mechanism from policy, and introduce abstractions when duplication/complexity gives you a concrete reason to.
- Design tests around the behavior a component promises, rather than how it happens to implement that behavior.

### Mental model that clicked
- Each layer translates the complexity below it into a simpler contract for the layer above it.

### Decisions made
- Abstracted the HTTP operation from the source-specific policy in crunchbase.py and clearbit.py.
- Kept retry configuration and retry decisions source-specific.
- Used CompanySourceError as the boundary between source-specific failures and orchestration.
- Used CompanyNotFoundError for the distinct case where all available sources fail.

### Connections I noticed
- Testing and architecture are connected: moving a responsibility means moving/refocusing the tests around the new boundary.
- Abstractions should be earned by a concrete problem rather than introduced speculatively.
- Domain-level errors can act as interfaces between layers, allowing higher layers to remain ignorant of lower-level implementation details.

## Week of 2026-10-19

### What I built
- Pivoted the project toward a multi-source Company Intelligence platform.
- Established the GitHub source modeling chain: organization → repository → language observation.
- Created GitHubOrganization and Repository domain models.
- Implemented and tested GitHub organization ingestion.
- Practiced source-to-domain translation and stable source identifiers.
- Built collect_github_data() to orchestrate organization, repository, and language collection.
- Created GitHubCollectionResult and GitHubCollectionFailure domain models to represent collection outcomes.
- Implemented partial-failure handling: record repository-level language-fetch failures while continuing collection, but propagate prerequisite failures.
- Added tests for successful collection, partial success, and prerequisite failures using pytest and monkeypatch.


### Engineering concepts I learned
- When designing classes:
- Field: Information this object retains.
    - Aggregation: A relationship where the object groups related objects together.
    - Property: Information this object can calculate from its existing state.
- Decision tree when designing a dataclass:
    - What information does this object need to represent?
    - Is it independent information that should be retained? Store it in a field—whether it’s a string, number, another object, or a list.
    - Is it reliably derivable from those fields? Consider a property instead of storing a duplicate value.
- pytest.raises() is a context manager that verifies an expected exception is raised.
- An exception interrupts normal execution, so assertions placed after a raising call inside the same block may never execute.
- monkeypatch lets tests replace dependencies with controlled fakes, allowing deterministic tests of orchestration behavior without making live API calls.
- append() adds an object as one element, while extend() adds the elements of an iterable to an existing list.
- Exception handling should distinguish failures that invalidate the overall operation from failures that can be recorded while processing continues.


### Engineering principles I practiced
- Separation of concerns: HTTP mechanics, GitHub-specific translation, domain models, and orchestration have distinct responsibilities.
- Explicit failure semantics: prerequisite failures propagate; individual repository language-fetch failures are recorded.
- Partial success: preserve useful observations from successful repositories even when another repository fails.
- Deterministic testing: simulate success and failure scenarios rather than relying on live API behavior.
- Avoiding redundant state: derive counts from existing data when the underlying information is sufficient.


### Mental model that clicked
- A test passing does not necessarily mean every assertion I wrote was executed. When an exception is raised inside a with pytest.raises(...) block, execution leaves the block at the point of the exception, and the context manager verifies that the expected exception occurred. This reinforced the importance of understanding the actual control flow of a program—not just reading the code and assuming what it does.

### Decisions made
- Pivot the project to use publicly sourced data and focus on six companies related to my current job: Abbott, Dexcom, Oura, Apple, Google, and Meta.
- Every ingestion should be able to record when source data was observed and when it was loaded, but each model should retain history according to the analytical purpose of that data.
- Keep HTTP retry mechanics separate from source-specific error translation.
- Treat organization and repository-list fetches as prerequisites for collection.
- Treat repository-level language-fetch failures as recoverable within the collection workflow, recording them while continuing with other repositories.
- Represent collection results and failures explicitly rather than returning an ambiguous empty result when collection fails.

### Connections I noticed
- Collection orchestration resembles pipeline design: some failures invalidate the whole run, while others can be isolated to individual records or entities.

## Week of 2026-08-10

### What I built
- Created a second ingestion source for Clearbit and a test for it.
- Extracted the HTTP request/retry mechanism into http.py, leaving source-specific policy in Crunchbase and Clearbit.
- Built company_source.py as an orchestration layer that tries company sources in order and falls back when a source raises CompanySourceError.
- Added CompanySourceError and CompanyNotFoundError as domain-level errors to create explicit boundaries between source failures and orchestration failure.
- Wired the source orchestrator into application.py and verified the full Crunchbase → Clearbit → CompanyNotFoundError flow end-to-end.
- Added tests covering success, retry, non-retryable failure, source failure, fallback, and all-sources-failed behavior.

### Engineering concepts I learned
- Separation of mechanism from policy: reusable mechanisms can accept source-specific policy rather than owning that policy themselves.
- Dependency injection: company_source.py receives an ordered list of source functions rather than knowing which sources exist.
- Exception translation across abstraction boundaries: source modules translate external/request errors into CompanySourceError, while the orchestrator translates "all sources failed" into CompanyNotFoundError.
- Behavioral testing / testing contracts: tests should protect observable behavior rather than implementation details.
- Testing with fake dependencies: orchestrator tests can use fake source functions rather than invoking HTTP or source-specific logic.
- Callable typing: list[Callable[[str], Company]] describes the interface expected of the source functions.

### Engineering principles I practiced
- Patch the name where the code under test looks it up, not necessarily where the function was originally defined.
- Refactoring a responsibility boundary means refactoring the tests around that boundary too. 
- An iterator can give a test double a sequence of behaviors across successive calls.
- Separate mechanism from policy, and introduce abstractions when duplication/complexity gives you a concrete reason to.
- Design tests around the behavior a component promises, rather than how it happens to implement that behavior.

### Mental model that clicked
- Each layer translates the complexity below it into a simpler contract for the layer above it.

### Decisions made
- Abstracted the HTTP operation from the source-specific policy in crunchbase.py and clearbit.py.
- Kept retry configuration and retry decisions source-specific.
- Used CompanySourceError as the boundary between source-specific failures and orchestration.
- Used CompanyNotFoundError for the distinct case where all available sources fail.

### Connections I noticed
- Testing and architecture are connected: moving a responsibility means moving/refocusing the tests around the new boundary.
- Abstractions should be earned by a concrete problem rather than introduced speculatively.
- Domain-level errors can act as interfaces between layers, allowing higher layers to remain ignorant of lower-level implementation details.


## Week of 2026-08-03

### What I built 
- Continued building the Crunchbase ingestion module and its retry behavior.
- Added/expanded tests around retry behavior and exception handling.
- Refactored/considered boundaries between application, ingestion, and domain layers.

### Engineering concepts I learned
- A reusable piece of code is not automatically a reusable abstraction. Extract code when the knowledge and reason for change are shared—not merely because the syntax appears more than once.
- A responsibility is defined by its reason to change, not by the number of operations it performs. A function can contain several steps and still have one coherent responsibility if those steps change for the same reason.
- Architecture can be understood by tracing knowledge boundaries: the application orchestrates, the domain represents internal concepts, and ingestion communicates with and translates external systems.
- Reading unfamiliar code is an engineering skill. Understanding the story a module is trying to tell is more useful than merely enumerating its functions and statements.
- Not every algorithm deserves its own abstraction. Fixed delay, exponential backoff, jitter, and retry-after handling can all belong to retry policy because they answer the same question: how should retries behave?
- Refactoring should be driven by evidence of multiple reasons to change, not by the theoretical possibility of future complexity.

### Engineering principles I practiced
- The thing that chooses which implementation to use should usually live at a higher level than the thing that performs the work.
- Single responsibility principle as "single reason to change."
- Separation of concerns — particularly separating external-system communication, domain representation, application orchestration, notifications, and persistence.
- Dependency inversion / dependency injection — callers should be able to supply a dependency rather than forcing lower-level code to choose its own implementation.
- Prefer narrow contracts over "anything goes" interfaces. A function returning whatever happens to be available today can create downstream ambiguity and make future changes harder to manage.
- Don't introduce dependencies merely because two pieces of code currently interact. A lower-level module should not acquire knowledge of higher-level business concepts just because it happens to participate in the workflow.

### Mental model that clicked
- Read code by asking why it exists, not what it does. Instead of describing syntax ("this file has one function"), describe responsibilities ("this module orchestrates the workflow"). Responsibilities reveal architecture much better than implementation details.
- Architecture is about protecting boundaries. A good abstraction doesn't merely make code reusable. It protects a responsibility from unrelated changes.

### Decisions made
- Keep external-source-specific knowledge inside the ingestion layer rather than allowing it to leak into the company domain model.
- Keep application.py responsible for orchestration rather than putting business rules or external-system knowledge there.
- Keep retry behavior together while it represents one coherent retry policy; don't split individual retry algorithms into abstractions prematurely.
- Prefer dependency injection when the caller should control which implementation is used.
- Don't generalize a function into a reusable utility until there is evidence that its knowledge and reason for change are actually shared.
- Continue separating what the system should do from how it performs the work.

### Connections I noticed
- The same architecture principles apply to dbt and Python. A staging model shouldn't know business logic just as an ingestion module shouldn't know domain decisions. Both are examples of putting knowledge at the correct boundary.
- Freshness checking and retry policy are structurally similar. Both separate a policy ("what counts as acceptable?") from a mechanism ("how do we perform the check/retry?").


## Week of 2026-07-27

### What I built
- Designed and then built the next iteration of the retry policy in crunchbase.py before implementing it.
- Planned the structure of and then built tests for retrying HTTP 500 & 400 errors, along with all the other contracts within should_retry() in crunchbase.py

### Engineering concepts I learned
- Different exception classes expose different information. For example, HTTPError carries a response object, while ConnectionError does not.
- Safe exception handling often requires identifying the exception type before accessing exception-specific attributes.
- Tests should use real library objects whenever practical and only fake the minimum behavior needed. 
- Retry decisions can depend on data carried by an exception object (such as an HTTP status code), not just the exception type itself.
- A unit test should fail because our code is wrong, not because the environment is different. 
- Abstraction exists so that change has somewhere to go. 

### Engineering principles I practiced
- Single Responsibility Principle: a test should have one reason to fail.
- Dependency Injection: instead of creating your dependency yourself, someone else gives it to you.
- Boundary isolation: find the boundary of the code I'm testing and replace only that dependency.
- Designing for change: Things that change together belong together. Things that change for different reasons should be separated.
- Separation of concerns: responsibilities exist at different scales: project, package, module, class, and function.

### Mental model that clicked
- Exception handling follows the same design principles as the rest of the application: first determine what kind of object you're working with, then safely use the information that object provides.
- Good exception handling progressively narrows possibilities rather than making assumptions about every failure.
- Good tests preserve as much real behavior as possible and replace only the boundary being isolated.
- Think of single responsibility principle as single reason to change.
- Architecture is about putting knowledge where it belongs. A good system separates responsibilities based on what can change independently. External APIs, domain concepts, analytics logic, and notifications should not know more about each other than necessary.

### Decisions made
- Retry policy should eventually distinguish between retryable server failures (5xx) and non-retryable client failures (4xx).
- If retry rules continue accumulating, revisit whether the retry policy itself should become a separate abstraction rather than continuing to grow inside a single function.
- Use a real requests.exceptions.HTTPError in tests and attach a fake response rather than creating a fake HTTP error class.
- Continue writing tests that describe new behavior before modifying production code.

### Connections I noticed
- Progressively narrowing the possibilities when handling exceptions is similar to minding the order of a CASE WHEN statement.
- Designing retry logic is similar to business rules in analytics engineering: the challenge is less about syntax and more about deciding where the business knowledge belongs.
- Using real library objects in tests is similar to using real dbt macros while mocking only upstream data—you keep as much production behavior as possible while isolating the dependency under test.
- Software boundaries are similar to dbt model boundaries. A staging model shouldn't contain business logic, and a domain model shouldn't contain API-specific logic. Both are about separating the source of truth from the transformations built on top of it.

## Week of 2026-07-20

### What I built
- Added automated tests with pytest for the Crunchbase ingestion flow.
- Created tests for should_retry() to validate retry policy decisions for different exception types.
- Created a test for fetch_company_from_crunchbase() by replacing the API dependency with a fake response, allowing the domain transformation logic to be tested independently from the external service.
- Created a test for get_crunchbase_response() by replacing requests.get() with a fake implementation and verifying that API responses are transformed into dictionaries correctly.
- Learned how to use monkeypatch to replace dependencies during tests without changing production code.
- Added pytest as a development dependency using uv add --dev pytest.

### Engineering concepts I learned
- Libraries often provide higher-level abstractions over common patterns (e.g. response.json() encapsulates response.text + json.loads()).
- HTTP requests consist of a destination (URL) and metadata (headers); they serve different purposes.
- Query parameters are another way HTTP requests communicate information, similar to headers, but they describe what resource you're requesting rather than how to communicate.
- The requests library can construct query strings from a Python dictionary using params=..., hiding URL formatting details.
- The ingestion layer translates communication in both directions: it translates our application's requests into the external API's language and translates the API's responses back into our domain model.
- Python objects can contain attributes and methods; a Response object is a wrapper around HTTP information.
- Libraries often create specialized types (e.g., CaseInsensitiveDict) to encapsulate domain-specific behavior.
- Exceptions are objects representing failures, not just messages.
- A function contract includes the type/shape of the data it promises to return.
- Breaking a contract causes failures at the boundary where assumptions no longer hold.
- Exceptions are objects, not just error messages.
- Exception propagation through multiple abstraction layers.
- Exception chaining with raise ... from error.
- Translating technical failures into application-level errors.
- Libraries expose abstraction boundaries through their own exception hierarchies.
- Responsibility ownership applies to error handling as well as data modeling.
- Tests should validate behavior and contracts rather than implementation details.
- A mock should replace the boundary dependency that a function interacts with, not simply fake the final data output.
- Dependencies should be mocked where the code looks them up, not where they originally come from (e.g., patching crunchbase.requests.get rather than the global requests.get).
- A fake object only needs to implement the interface that the production code uses; it does not need to recreate the entire real object.
- Python's duck typing allows different objects to be treated interchangeably if they provide the expected methods and behavior.
- A function contract includes the interfaces it expects from its dependencies, not just its inputs and outputs.
- requests.get() returns a Response object with behavior (raise_for_status(), json()), not just raw data.
- API ingestion testing requires controlling external dependencies so tests are deterministic and do not rely on network availability.
- Pytest separates test setup, execution, and validation: setup creates the environment and dependencies, execution runs the production code, and assertions verify the expected behavior.
- Retry logic is a policy decision based on the nature of failures, not just the existence of an exception.
- Connection failures and server-side failures may be transient, while client-side errors often indicate a request that should not be retried.
- HTTP status codes provide information that can guide application behavior (e.g., distinguishing retryable 500-level failures from non-retryable 400-level failures).

### Mental model that clicked
- Good libraries apply the same design principles that I should apply in my own code: hide repetitive implementation details while preserving a simple public contract.
- I had been thinking of the ingestion layer as translating external data into internal models. Today I realized it is really an interpreter between two systems, responsible for translating both outbound requests and inbound responses while shielding the rest of the application from external API details.
- External representations flow through layers: HTTP response → parsed dictionary → domain model.
- Each layer should hide implementation details from the layer above.
- The question remains: "Who owns this knowledge?"
- The happy path and failure path both flow through the architecture.
- Each layer should understand failures in its own language.
- Errors are another form of data transformation.
- A test is not checking whether code works in isolation; it is checking whether a component honors its contract with the systems around it.
- Mocking is less about "fake data" and more about "fake collaborators."
- The important question when creating a mock is: "What does my code expect this dependency to be able to do?"
- External systems should be treated as unreliable collaborators. Production code needs to define what happens when those systems fail.
- The architecture now has clear testing boundaries:requests.get() → get_crunchbase_response() tests communication handling. get_crunchbase_response() → fetch_company_from_crunchbase() tests transformation into domain objects.
-The same separation principles apply to testing as to application design: each layer should be responsible for its own concerns.
- Reliability is part of ingestion design, not an afterthought added after the happy path works.

### Decisions made
- Keep communication-specific knowledge (URL construction, headers, authentication) inside the ingestion layer rather than exposing it to callers.
- Retry logic currently belongs inside get_crunchbase_response() because it owns communication with the external system.
- A shared retry abstraction should only be introduced when multiple consumers justify it.
- Keep tests focused on behavior rather than internal implementation details.
- Mock get_crunchbase_response() when testing domain transformation logic.
- Mock requests.get() when testing API communication logic.
- Keep retry logic inside the ingestion layer for now because that layer owns communication with the external API.
- Continue separating retry policy (should_retry) from retry execution (the loop that performs retries).
- Expand retry logic to consider HTTP status codes rather than only exception types.

### Connections I noticed
- response.json() is similar to using a well-designed dbt macro: instead of repeating multiple implementation steps everywhere, you expose a simpler operation that communicates intent.
- URLs and headers are configuration for communicating with an external system, similar to connection profiles or source configurations in analytics engineering—they describe how to communicate, not what the business logic is.
- Mocking dependencies is similar to isolating upstream systems in analytics engineering: when testing a dbt model, you often want to control the inputs rather than rely on live upstream data.
- The fake response object is similar to creating a test fixture for a warehouse table: it provides the shape and behavior needed for downstream logic without depending on the real source.
- API ingestion reliability has parallels with data pipeline reliability: external API availability ≈ upstream source availability, retries ≈ pipeline recovery strategies, contracts ≈ source schema expectations.
- The same principle applies across Python, SQL, and dbt: define clear boundaries, hide implementation details, and make assumptions explicit.
- Testing has reinforced the same architectural question from earlier: "Who owns this knowledge?", The ingestion layer owns API communication knowledge; the domain layer owns business object knowledge.

## Week of 2026-07-13

### What I built
- Built the first application orchestrator.
- Replaced the mocked Crunchbase response flow with a real HTTP request pattern using requests, exposing the difference between external API responses and internal domain models.

### Engineering concepts I learned
- When to use a dataclass vs a regular class
- The difference between functions (return values) and applications (produce effects)
- Orchestration
- Good abstractions let implementations evolve without changing their public contract.
- Variable names can document architecture.
- Encapsulation: When external requirements change, the change should be localized behind the appropriate boundary.
- Distinguish between domain models and external representations.
- YAGNI - "Don't build tomorrow's solution until today's problem actually requires it."
- External representations vs internal models
- Error ownership follows responsibility
- Mocking and external dependencies
- Naming should describe concepts, not temporary implementation details
- `import json` and `import requests` are both modules. The module is really a namespace—a container that groups related functionality together.
- There are often two files: One that expresses intent. One that records implementation.
- Contracts exist through the function signature, the function name, the code that consumes it, and the assumptions between the two modules.
- HTTPS lifecycle: A request returns a Response object, which contains status codes, headers, and body content. response.text and response.json() represent different transformations of the response body.
- JSON serialization/deserialization: json.loads() converts JSON strings into Python objects. json.dumps() converts Python objects into JSON strings.

### Mental model that clicked
- The application coordinates modules rather than doing the work itself.
- Why requests exists, what a Response object represents, where HTTP belongs architecturally, where failures belong, why external dependencies complicate testing, and why we mock at boundaries.
- A function’s contract allows the implementation behind it to change without affecting callers. External systems should be isolated behind contracts. The rest of the application should depend on the shape of the data it receives, not the mechanism used to retrieve it. Debugging starts by identifying which contract was violated rather than immediately changing code. 

### Decisions made
- Chose a single `application.py` rather than an `application/` package because only one application exists today.
- `fetch_company_response()` should remain the public operation to `application.py`. The latter doesn’t need to know the order things are executed, it just wants to receive a Company dataclass.

### Connections I noticed
- The ingestion layer should be responsible for mapping because, in dbt, you perform casts and field manipulation in staging rather than downstream. We’re mapping external representations to our domain model.
- Encapsulation is like changing the staging layers of a mart that is connected to Tableau. So long as the output into the mart stays the same, Tableau doesn’t care about any changes that were made.
- It’s preferred in a python module to list the public function first and then the helpers, similar to how it’s preferred to start with the engineering principle and outcome before jumping into the details in an interview story (going chronologically is great for debugging though).
- "The decision to avoid premature abstractions mirrors analytics engineering: don't create intermediate models unless they simplify downstream logic or remove duplication."
- Error boundaries and deciding where we convert a technical failure into something meaningful is similar to where we deal with a column name changing from a source in dbt (we do that at the staging layer and not the mart layer).
- Splitting functions so they have discrete functions makes it easier to identify where a contract was violated. This is the same as modularity in dbt models.


## Week of 2026-07-06

### What I built
- Created the first `Company` domain model.
- Added the first ingestion module (`crunchbase.py`).
- Organized the project into `domain` and `ingestion` packages.
- Implemented the first end-to-end ingestion function (`fetch_company_from_crunchbase()`).
- Built the first application orchestrator (`application.py`) that coordinates the workflow.

### Engineering concepts I learned
- Packages vs. modules
- `__init__.py`
- Dataclasses
- Type hints
- Imports
- Local variable scope
- Application vs. library
- Orchestration
- Separation of responsibilities

### Mental model that clicked
- Every function call gets its own local workspace.
- The application orchestrates modules rather than performing their work itself.
- Functions should expose useful operations while hiding implementation details.

### Decisions we made
- Kept `Company` as a dataclass because its primary responsibility is representing data.
- Organized the project by responsibility (`domain`, `ingestion`) rather than by file type.
- Implemented the smallest possible version of each architectural contract before introducing external systems.

### Connections I noticed
- Organizing Python packages by responsibility feels similar to organizing dbt projects into staging, intermediate, and marts.
- Introducing abstractions only after duplication appears mirrors the HCP model refactor I completed at work.
- The application layer plays a role similar to `dbt build`: it orchestrates components rather than performing the transformations itself.


## Week of 2026-06-29

### What I built
- Created the skeleton for the AI Intelligence Platform packaged application.
- Initialized the project with `uv`.
- Created the virtual environment and `pyproject.toml`.
- Configured the project to use the `src/` layout.
- Connected the project to GitHub using SSH.

### Engineering concepts I learned
- Packaged applications vs. libraries vs. standalone applications.
- `src` layout
- Editable installs
- `sys.path`
- Virtual environments
- Build systems
- Git branches and SSH authentication

### Mental model that clicked
- Python is only one layer of a larger development ecosystem that includes virtual environments, package managers, build systems, and the import system.

### Decisions made
- Used `uv` instead of `pip` as the primary project manager.
- Chose the `src/` project layout because it better reflects production Python projects.
- Decided to build one evolving portfolio project rather than many small tutorial projects.
- Adopted an engineering-first learning approach focused on architecture before implementation.

### Connections I noticed
- A .pth file pointing to the src directory is similar to a a sticky header with a hyperlink at the top of a website. The hyperlink references another page. That other page could get updated, but the hyperlink in the header doesn't need to change.
- A packaged Python project feels similar to a dbt project: both rely on conventions, project configuration, and clear organization rather than a collection of independent files.