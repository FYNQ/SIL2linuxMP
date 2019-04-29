The files in this directory investigate the (system)calls used in the Coliminder
usecase in regard of their test-coverage in the linux test project (LTP).

For each used call in the Use-Case (see API Summary in 
doc/review/Use-Case/HAZOP_Report/sessions.pdf) a new file is added (named after
the call). The file shall contain the following information:

-------------------
Function Name: Name of the function under investigation.
API Summary ID: Reference to the API Summary table in the HAZOP Report.
Status: Incomplete | Complete
LTP tests:
	List of all tests that exercise this call.

Expected Tests: Description of expected tests based on documentation and
	restricted use.

Use-Case Relevant Tests:
	List of all tests that are relevant to our restricted use /context
	of the call.

Identified shortcomings:

	Missing tests?
	Do all the relevant tests contain a useful + complete description?
	Other notes?
-------------------
