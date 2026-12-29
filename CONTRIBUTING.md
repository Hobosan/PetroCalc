# Contributing to PetroCalc

Open an issue describing the calculation, use case, assumptions and units before proposing a large feature.

1. Fork the repository and create a branch.
2. Keep formulas in the calculation module, with input validation and clear units.
3. Add numerical reference examples, boundary cases and invalid-input tests.
4. Run `python -m unittest discover -s tests -v`.
5. Submit a pull request explaining the changes and limitations.

Do not include private well data, company data, student records or credentials. Label simulated data clearly and cite the source and licence of any external dataset. Do not present the toolkit as validated for safety-critical operations.
