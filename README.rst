QBAF Analysis
=============

Notebooks and experiments analyzing Quantitative Bipolar Argumentation Frameworks (QBAFs), also called Quantitative Bipolar Argumentation Graphs (QBAGs).

.. list-table::
   :header-rows: 1

   * - Folder
     - Content
   * - `contrib_functions <contrib_functions/>`__
     - Counterexamples used in a principle-based analysis of QBAF contribution functions
   * - `set_contrib_functions <set_contrib_functions/>`__
     - Counterexamples used in a principle-based analysis of QBAF set contribution functions
   * - `nonmonotonic_effects <nonmonotonic_effects/>`__
     - Examples of nonmonotonic and pseudo-nonmonotonic effects, and experiments on random acyclic QBAGs

All analyses consider five semantics: QE (quadratic energy), DFQuAD, SD-DFQuAD (squared DFQuAD), EB (Euler-based), and EBT (Euler-based top).

Setup
-----

Running the notebooks and experiments locally requires Python 3.11 or later and `Graphviz <https://graphviz.org/download/>`__. All Python requirements, including `QBAF-Py <https://github.com/TimKam/Quantitative-Bipolar-Argumentation>`__ and those of the documentation, are in `requirements.txt <requirements.txt>`__. Install them in a virtual environment (replace ``python3.13`` by your Python version):

.. code-block:: bash

   python3.13 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt

Then start Jupyter with ``jupyter notebook``. Skip the first code cell of the notebooks: it installs the dependencies on Google Colab.

Documentation
-------------

The READMEs can be compiled to a website with `Sphinx <https://www.sphinx-doc.org>`__; the result is in ``docs/build/html``:

.. code-block:: bash

   make -C docs html

To only build the documentation, it suffices to install ``docs/requirements.txt``, which does not require Graphviz.
