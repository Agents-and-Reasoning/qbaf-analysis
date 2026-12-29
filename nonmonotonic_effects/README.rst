Nonmonotonic and Pseudo-Nonmonotonic Effects in Quantitative Bipolar Argumentation Graphs
=========================================================================================

Examples and experiments for the paper *Nonmonotonic and Pseudo-Nonmonotonic Effects in Quantitative Bipolar Argumentation* (Kampik, Čyras, Ganguly, and Naudot).

* `non_monotonic_effects.ipynb <non_monotonic_effects.ipynb>`__ constructs every QBAG shown in a figure of the paper and plots the final strengths of the topic arguments against the initial strength of the contributor.
* `random_qbag_effects.py <random_qbag_effects.py>`__ measures the occurrence and size of the effects in random acyclic QBAGs.
* `random_qbag_results <random_qbag_results/>`__ contains the results of these experiments.

Effects
-------

Assume that we increase the initial strength of a *contributor* argument *x* step by step.

* **Nonmonotonic effect:** the final strength of a *topic* argument *t* first decreases and then increases, or vice versa.
* **(Weak) pseudo-nonmonotonic effect:** the gap between the final strengths of two topics *t* and *t'* first shrinks and then grows, or vice versa.
* **Strong pseudo-nonmonotonic effect:** the ranking of *t* and *t'* flips twice.

Results
-------

✓: the effect occurs, ✗: the effect cannot occur; for all five semantics (QE, DFQuAD, SD-DFQuAD, EB, EBT) unless stated otherwise. The results are those of the paper (Table 1) and hold for acyclic QBAGs.

.. list-table::
   :header-rows: 1

   * - Topology
     - Nonmonotonic
     - (Weak) Pseudo-Nonmonotonic
     - Strong Pseudo-Nonmonotonic
   * - General acyclic
     - ✓
     - ✓
     - ✓
   * - Attack-only
     - ✓
     - ✓
     - ✓
   * - Support-only
     - ✗
     - ✓
     - ✓ QE, SD-DFQuAD, EB, EBT; ✗ DFQuAD
   * - Consistent polarity
     - ✗
     - ✓
     - ✓
   * - General multitree
     - ✗
     - ✓
     - ✓
   * - Attack-only multitree
     - ✗
     - ✓ QE, SD-DFQuAD, EB, EBT; ✗ DFQuAD
     - ✓ QE, SD-DFQuAD, EB, EBT; ✗ DFQuAD
   * - Support-only multitree
     - ✗
     - ✓ QE, SD-DFQuAD, EB, EBT; ✗ DFQuAD
     - ✓ QE, SD-DFQuAD, EB, EBT; ✗ DFQuAD

In a multitree, there is at most one path between any two arguments. Section 2 of the notebook links each result to the example or proposition that shows it.

Running the Experiments
-----------------------

See the `root README <../README.rst>`__ for the setup. Run the script from this folder:

.. code-block:: bash

   python random_qbag_effects.py                 # run everything (resumes from an existing results.csv)
   python random_qbag_effects.py --report-only   # recompute summary, plots, and report from results.csv
