Principle-based Analysis of QBAF Set Contribution Functions
===========================================================

`set_contribution_functions_analysis.ipynb <set_contribution_functions_analysis.ipynb>`__ provides counterexamples that are used in a principle-based analysis of QBAF set contribution functions, as presented in `Set contribution functions for quantitative bipolar argumentation and their principles <https://www.sciencedirect.com/science/article/pii/S0888613X26000496>`__ (Naudot, Brännström, Torra & Kampik, 2026).

Results
-------

✓: satisfied, ✗: violated; for all five semantics (QE, DFQuAD, SD-DFQuAD, EB, EBT) unless stated otherwise.

.. list-table::
   :header-rows: 1

   * - Principle
     - Removal
     - Intrinsic Removal
     - Shapley Values
     - Gradient
   * - Contribution Existence
     - ✓
     - ✓
     - ✓
     - ✓ QE, EB; ✗ DFQuAD, SD-DFQuAD, EBT
   * - Quantitative Contribution Existence
     - ✗
     - ✗
     - ✗
     - ✗
   * - Weak Quantitative Contribution Existence
     - ✓
     - ✓
     - ✓
     - ✗
   * - Directionality
     - ✓
     - ✓
     - ✓
     - ✓
   * - (Quantitative) Counterfactuality
     - ✓
     - ✗
     - ✗
     - ✗
   * - Consistency
     - ✗
     - ✗
     - ✗
     - ✓
   * - Monotonicity
     - ✗
     - ✗
     - ✗
     - ✓
   * - Symmetry
     - ✓
     - ✗
     - ✗
     - ✓ QE; ✗ DFQuAD, SD-DFQuAD, EB, EBT

The notebook also shows that additivity may not hold for the Shapley value-based set contribution function.

See the `root README <../README.rst>`__ for the setup.
