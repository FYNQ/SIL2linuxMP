# IEEE 1044 [@IEEE1044]

IEEE 1044 suggests classification of defects including the 'Type' attribute.


# ODC [@ODC]

In Orthogonal Defect Classification (ODC), the following defect-types are mentioned:

	- Function
	- Interface
	- Checking
	- Assignment
	- Timing/Serialization
	- Documentation
	- Algorithm


ODC also introduces the Defect-Trigger. Examples include

	- Boundary Conditions
	- Bug-Fix
	- DB Recovery
	- Exception Handling
	- Timing
	- Workload
	- User Code
	- Unknown


These do not seem to map well on our problem space. If we extract applicable triggers we end up with:

	- Boundary Conditions
	- Exception Handling
	- Workload

Still a fuzzer (even an intelligent one) does not (have to) detect the underlying trigger.



# RCA [@RootCaseStudy]

"A Case Study in Root Cause Defect Analysis (RCA)" gives the following types of errors.

| Implementation | Interface | External |
|----------------|-----------|----------|
| 1: data design/usage | 9: data design/usage | 16: development environment |
| 2: resource allocation/usage | 10: functionality design/usage | 17: test environment (tools/infrastructure) |
| 3: exception handling | 11: communication protocol | 18: test environment (test cases/suites) |
| 4: algorithm | 12: process coordination | 19: concurrent work (other releases) |
| 5: functionality | 13: unexpected interactions | 20: previous (inherited from prev. release) |
| 6: performance | 14: change coordination | 21: other |
| 7: language pitfalls | 15: other | |
| 8: other | | |



# Hypothesis

### From ODC
(I)-(III):
Fuzzer can detect the following defect types:

	- Interface  (I)
	- Checking	 (II)
	- Assignment (III)


### From RCA

We can dissect hypothesis (I) into

	- data design/usage (a)
	- communication protocol (b)
	- unexpected interactions (c)
	- functionality (design/usage) (d)
	- other

We further dissect hypothesis (II) into

	- exception handling (a)
	- other

And we derive (IV) and (V)

	- ressource allocation/usage (IV)
	- language pitfalls (V)



### Concluding Hypothesis
From (I)-(V) and the rationale of ODC defect-types follows:

Fuzzer-coverage is high enough $\Rightarrow$ Fuzzer can estimate the project progress (A)


# Rationale

## I: Interface

### a) Data Design/Usage

We can introduce concepts that cause the SUT to crash with an appropriate error message, when data usage errors (like accessing uninitialized memory) occur.  When the SUT crashes, the monitoring system will notice and generate a fault report. The fault is thus detected, the hypothesis holds.

(For syzkaller this is done by KASAN.)

NOTE: Is this really a sub-fault of Interface-faults??

### b) Communication Protocol

Could result in a crash and thus could be noticed? Further research needed.

### c) Unexpected Interactions

Could result in a crash and thus could be noticed? Further research needed.

### d) Functionality Design/Usage

Probably need to further dissect this hypothesis.

## II: Checking

### a) Exception Handling

First: Is there any REAL Exception Handling (try ... except) in the Kernel?

If yes, then an uncaught Exception, or a badly handled exception could cause the system to crash, which is noticed by the monitoring system and reported.

Other faults in Checking will also most likely cause crashes, when being strict

## III: Assignment

Need to define this better to distinguish this from Data Usage.

## IV: Ressource Allocation/Usage

Faults in Ressource Usage include e.g. Deadlocks. They are reported, because the SUT does no longer respond, which the monitoring system can detect.

## V: Language pitfalls

TODO..

## Concluding Hypothesis

Since we proved (I) - (III), we have to show that the Fuzzer has a high enough coverage.
Newer compilers (gcc7+) can include output that makes code coverage metrics accessible.
So monitoring of the fuzzer in terms of coverage is possible which gives us a level of confidence for the derived "project progress".

# Results

A fuzzer can detect errors above. Also a fuzzer by that, gives an estimate of the projects progress.


# References



---
bibliography: syzkaller_hypothesis.bib
nocite: '@*'
...
