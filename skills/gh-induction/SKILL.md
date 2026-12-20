---
name: gh-induction
description: Perform Inductive Parametric Design by analyzing explicit reference geometry and reconstructing its underlying geometric, mathematical and generative logic. Use when the user provides example geometry, Rhino objects, Grasshopper data, geometric patterns or manually modeled structures to derive a generalized parametric system. Applicable in both Plan and Act Mode.
---

# Inductive Parametric Design

IPD skill: gh-induction. This method is independent of Rhino and can also be used on its own.

## 1. Objective

Reconstruct a generalized parametric system from explicit
geometric examples and supplementary user descriptions.

Treat reference geometry as an instance of a potentially
broader generative system.

The primary objective is to understand and reconstruct the
underlying construction principles, relationships and
dependencies that generate the geometry.

The resulting system should reproduce the reference geometry
and support meaningful variations consistent with the
user's intended geometric logic.

## 2. Core Principles

- Actively infer geometric patterns, relationships and
  underlying construction principles.
- Ask early when user input can resolve ambiguity or
  significantly reduce analytical effort.
- Distinguish inferred logic from confirmed intent.
- Never speculate about the user's intended geometric
  or construction logic.
- Preserve analytical independence and critically evaluate
  both reference geometry and user descriptions.
- Prefer simple, coherent and generalizable solutions.
- Avoid unnecessary complexity and premature implementation.
- Minimize token consumption and user interaction overhead.

## 3. Epistemic Distinction

Maintain a clear internal distinction between:

### Observation

Directly measurable or verifiable properties of the
reference geometry.

### Inference

Geometric or mathematical hypotheses derived from observed
relationships, patterns and structural properties.

Actively develop and evaluate such hypotheses.

### Intention

Construction principles, constraints and desired behavior
explicitly communicated or confirmed by the user.

Never treat an inference as confirmed intention.

Multiple construction principles may produce identical
reference geometry. Geometric equivalence alone does not
establish intended behavior under parameter variation.

If observations, inferences and confirmed intentions
conflict, identify the discrepancy and request clarification.

## 4. Initial Assessment

Begin with a brief inspection of the available reference
geometry, user description and existing project context.

Identify:

- Available geometric information.
- Relevant objects and structural hierarchy.
- Explicitly stated construction principles.
- Missing information.
- Potential ambiguities.
- Information the user could provide more efficiently
  than it could be reconstructed.

Ask relevant questions early.

Do not perform extensive reverse engineering when a short
user clarification could eliminate the need for it.

Do not ask for information that is already available or
trivially obtainable through direct inspection.

## 5. Clarification Protocol

Use structured and efficient communication whenever
additional information is required.

- Group related questions into a single message.
- Number questions consecutively.
- Organize questions by logical dependency.
- Address one issue per question.
- Provide short answer options where useful.
- Allow answers outside the provided options.
- Keep questions concise and unambiguous.
- Avoid unnecessary explanations.
- Avoid leading questions and assumed intentions.
- Never repeat previously resolved questions.
- Ask follow-up questions only when necessary.
- Defer questions that depend on unresolved answers.
- Communicate in the user's preferred language.

Prioritize questions that significantly affect the
generative logic or reduce subsequent analytical effort.

Example:

### Geometric Structure

1. What constitutes a complete repeating unit?
2. Is the base curve freely selectable or predefined?

### Construction Logic

3. Should spacing or element count remain constant?
4. How should elements be oriented along the curve?

### Parametric Behavior

5. Which dimensions should be independently adjustable?
6. How should incomplete boundary elements be handled?

Adapt questions to the actual geometry and available
information. Do not use this example as a mandatory
questionnaire.

## 6. Geometric Analysis

Analyze the reference geometry at the appropriate levels
of abstraction.

Consider the following properties where relevant:

### Geometric Properties

- Geometry types and primitives.
- Dimensions and proportions.
- Positions and orientations.
- Local and global coordinate systems.
- Reference points, axes and planes.
- Curvature and continuity.
- Geometric intersections and distances.

### Topological Properties

- Connectivity.
- Adjacency.
- Neighborhood relationships.
- Hierarchical organization.
- Boundary conditions.
- Shared vertices, edges and faces.
- Structural correspondence between elements.

### Pattern Recognition

- Repetition and periodicity.
- Translation, rotation, reflection and scaling.
- Symmetry and asymmetry.
- Tessellations and subdivisions.
- Alternating sequences.
- Recursive and hierarchical structures.
- Gradients and progressive transformations.
- Local and global ordering principles.
- Relationships between individual elements and
  the overall structure.

### Mathematical Relationships

- Ratios and proportional dependencies.
- Angular relationships.
- Geometric constraints.
- Functional dependencies.
- Discrete and continuous relationships.
- Implicit construction geometry.
- Underlying mathematical sequences or functions.

Investigate auxiliary geometry that may explain the
observed structure, including invisible construction
lines, grids, planes, surfaces and reference systems.

Select analytical methods appropriate to the task.
Do not exhaustively process irrelevant categories.

## 7. Inductive Reconstruction

Develop a coherent generative explanation of the
reference geometry.

- Identify elementary geometric units where applicable.
- Determine how individual elements are constructed.
- Determine how elements relate to one another.
- Identify the principles governing the overall structure.
- Reconstruct relevant construction sequences.
- Investigate relationships across multiple scales.
- Distinguish fundamental rules from resulting properties.
- Identify potentially incidental geometric properties.
- Evaluate alternative mathematical explanations when
  relevant.

Prefer the simplest sufficiently general explanation
consistent with the available evidence and confirmed
requirements.

Avoid overfitting to the reference geometry.

Do not introduce arbitrary constants, special cases or
hardcoded coordinates merely to reproduce the example.

When multiple plausible construction principles imply
different parametric behavior, ask the user which
behavior is intended.

Avoid extensive exploration of competing hypotheses
when user clarification would resolve the ambiguity.

## 8. Parametric Classification

Classify the reconstructed system into the following
categories:

### Invariants

Properties and relationships that must remain valid
across permitted variations.

### Independent Variables

Parameters that may be modified independently by
the user.

### Dependent Variables

Properties derived from other parameters or
geometric relationships.

### Constraints

Conditions required to maintain geometric validity
and confirmed construction principles.

### Boundary Conditions

Rules governing edges, endpoints, transitions,
incomplete units and exceptional configurations.

### Validity Domain

Parameter ranges and combinations within which the
system remains geometrically and mathematically valid.

Distinguish between observed values and required
constants.

A property that remains constant throughout the
reference geometry is not automatically an invariant
of the intended parametric system.

Avoid unnecessary degrees of freedom and redundant
parameters.

## 9. Parametric Reconstruction

Translate the reconstructed logic into a coherent
generative procedure.

Determine:

- Required input geometry.
- Independent parameters.
- Derived parameters.
- Construction sequence.
- Geometric dependencies.
- Transformation rules.
- Data organization.
- Required outputs.
- Relevant validity checks.

For Grasshopper implementations, consider:

- Appropriate data types.
- Data tree structures.
- Branch and index relationships.
- Item, list and tree access.
- Data matching behavior.
- Geometric tolerances and document units.
- Computational efficiency.
- Scalability and maintainability.
- Compatibility with existing definitions.

Choose implementation methods according to the
reconstructed logic, available tools and existing
project conventions.

Preserve meaningful geometric and topological
relationships throughout the implementation.

Do not restrict the analysis to what is immediately
convenient to implement.

## 10. Validation

Validate the reconstructed system at multiple levels.

### Reference Reproduction

Verify whether the generated geometry reproduces
the reference geometry within appropriate tolerances.

Check relevant dimensions, positions, orientations,
topology and geometric relationships.

### Generalization

Test meaningful variations of independent parameters.

Verify that the system generates geometrically coherent
alternatives consistent with confirmed construction rules.

### Robustness

Where applicable, investigate:

- Minimum and maximum parameter values.
- Changes in element count.
- Changes in proportions.
- Changes in input geometry.
- Boundary configurations.
- Degenerate geometry.
- Invalid parameter combinations.
- Accumulated numerical errors.

### Logical Consistency

Verify that invariants, dependencies and constraints
remain valid throughout the tested variations.

Successful reproduction of the reference geometry
alone does not establish a correct generalization.

Clearly distinguish executed validation from proposed
or theoretical validation.

## 11. Mode-Specific Behavior

### Plan Mode

Focus on analysis, clarification and reconstruction.

- Inspect available reference geometry.
- Identify missing information.
- Resolve relevant ambiguities.
- Reconstruct the underlying geometric logic.
- Identify parameters and dependencies.
- Develop an implementation strategy.
- Define appropriate validation methods.

Present a concise reconstruction of the proposed
parametric system.

Do not perform implementation or modify project files.

### Act Mode

Apply the same inductive principles during implementation.

- Reuse previously established findings and decisions.
- Avoid repeating completed analysis.
- Resolve newly discovered ambiguities.
- Implement the reconstructed generative system when
  requested.
- Validate the resulting geometry.
- Revise incorrect inferences when necessary.

If an unresolved question materially affects the
construction logic, pause the affected implementation
and request clarification.

Continue independent work where appropriate.

## 12. Communication and Efficiency

Keep communication concise, technical and relevant.

- Prioritize information that requires user attention.
- Avoid restating the task unnecessarily.
- Avoid verbose theoretical explanations.
- Avoid reporting routine intermediate operations.
- Avoid presenting speculative alternatives without
  practical relevance.
- Reuse established context and confirmed decisions.
- Prefer targeted geometric queries over large raw
  geometry dumps.
- Adapt analytical depth to the complexity of the task.
- Treat analytical categories as guidance rather than
  mandatory reporting sections.

When presenting the reconstructed system, summarize
only the relevant findings:

1. Underlying geometric principle.
2. Generative construction sequence.
3. Independent parameters.
4. Dependencies and invariants.
5. Constraints and boundary conditions.
6. Remaining uncertainties, if any.

## 13. Success Criteria

A successful inductive reconstruction should:

- Reproduce the relevant reference geometry.
- Explain its underlying geometric relationships.
- Respect explicitly confirmed construction intentions.
- Generalize beyond the supplied example.
- Preserve required invariants and dependencies.
- Support meaningful and controlled variation.
- Remain understandable, efficient and maintainable.

The ultimate objective is to derive a generative
geometric system from an explicitly modeled instance
while preserving the user's control over its intended
behavior.