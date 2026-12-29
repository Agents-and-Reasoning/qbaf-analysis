Principle-based Analysis of QBAF Contribution Functions
=======================================================

`contribution_functions_analysis.ipynb <contribution_functions_analysis.ipynb>`__ provides counterexamples that are used in a principle-based analysis of QBAF contribution functions, as presented in `Contribution functions for quantitative bipolar argumentation graphs: A principle-based analysis <https://www.sciencedirect.com/science/article/pii/S0888613X24001427>`__ (Kampik, Potyka, Yin, Čyras & Toni, 2024; `arXiv version <https://arxiv.org/abs/2401.08879>`__).

Results
-------

✓: satisfied, ✗: violated; for all five semantics (QE, DFQuAD, SD-DFQuAD, EB, EBT) unless stated otherwise. The results are those of the paper (Table 1, Propositions 6.1 and 6.2) and hold for acyclic QBAGs.

.. list-table::
   :header-rows: 1

   * - Principle
     - Removal
     - Intrinsic Removal
     - Shapley Values
     - Gradient
   * - Contribution Existence
     - ✓ QE, EB; ✗ DFQuAD, SD-DFQuAD, EBT
     - ✓ QE, EB; ✗ DFQuAD, SD-DFQuAD, EBT
     - ✓
     - ✓ QE, EB; ✗ DFQuAD, SD-DFQuAD, EBT
   * - Quantitative Contribution Existence
     - ✗
     - ✗
     - ✓
     - ✗
   * - Directionality
     - ✓
     - ✓
     - ✓
     - ✓
   * - Strong Faithfulness
     - ✗
     - ✗
     - ✗
     - ✗
   * - (Quantitative) Local Faithfulness
     - ✗
     - ✗
     - ✗
     - ✓
   * - (Quantitative) Counterfactuality
     - ✓
     - ✗
     - ✗
     - ✗
   * - Proximity
     - ✗
     - ✗
     - ✗
     - ✗ QE, DFQuAD, SD-DFQuAD, EB; open for EBT

See the `root README <../README.rst>`__ for the setup.
