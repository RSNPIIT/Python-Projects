"""Sections VI through XI, Conclusion, IEEE References [1]-[32], and Bibliography."""

from __future__ import annotations


def get_part2_html(fig_uri) -> str:
    return f"""
<div class="ieee-body">
<!-- ===================== SECTION VI ===================== -->
<h2 id="sec-vi">VI. Structural Consequences for the P vs. NP Landscape</h2>

<p>The preceding sections establish a nuanced dual reality: quantum computers achieve provable exponential speedups on structured algebraic and physical problems (such as integer factorization, discrete logarithms, and Hamiltonian simulation), yet remain bound by the &Omega;(&radic;<i>N</i>) black-box barrier on unstructured search and have produced no credible polynomial-time algorithm for any NP-complete language. Synthesizing these findings requires analyzing how BQP reshapes the broader taxonomy of complexity theory without collapsing NP into P.</p>

<h3 id="sec-vi-a">A. Four Plausible Structural Worlds of P, NP, and BQP</h3>

<p>Building upon Impagliazzo&rsquo;s classical taxonomy of complexity worlds, modern quantum complexity theory distinguishes four logically consistent structural configurations relating P, NP, and BQP, illustrated in Venn Diagram&nbsp;2:</p>

<ul class="l1">
  <li><b>World 1 (The Consensus World):</b> P &sub; BQP, BQP &nsub; NP, and NP &nsub; BQP.
    <ul class="l2">
      <li><i>Algebraic Separation:</i> Integer factorization and discrete logarithms reside strictly in (NP &cap; BQP) &setminus; P, constituting natural NP-intermediate languages.
        <ul class="l3">
          <li>Public-key schemes built on Abelian Hidden Subgroup Problems collapse, while lattice-based cryptography (LWE/SIS) survives.</li>
          <li>The Extended Church&ndash;Turing Thesis is refuted physically, replaced by the Quantum Extended Church&ndash;Turing Thesis.</li>
        </ul>
      </li>
      <li><i>Incomparability with PH:</i> Guided by the Raz&ndash;Tal Forrelation separation [12], BQP extends outside the entire classical Polynomial Hierarchy, while NP-complete problems remain outside BQP.</li>
    </ul>
  </li>
  <li><b>World 2 (The Classical Collapse World):</b> P = NP &sube; BQP.
    <ul class="l2">
      <li><i>Consequences:</i> Every efficiently verifiable mathematical proof becomes classically constructible in polynomial time, collapsing the entire Polynomial Hierarchy to P.
        <ul class="l3">
          <li>Even in this unlikely world, BQP could still strictly contain P if quantum sampling or non-NP quantum simulation tasks remain outside P.</li>
          <li>All computational cryptography (including symmetric and post-quantum schemes) would collapse unconditionally.</li>
        </ul>
      </li>
    </ul>
  </li>
  <li><b>World 3 (The Quantum-Dominated NP World):</b> P &sub; NP &sube; BQP.
    <ul class="l2">
      <li><i>Consequences:</i> A revolutionary non-relativizing quantum algorithm exploits the syntactic structure of 3-SAT or Graph 3-Coloring to achieve polynomial-time quantum solutions for all NP-complete problems.
        <ul class="l3">
          <li>Overwhelming theoretical evidence&mdash;including the BBBV lower bound [7], failure of adiabatic evolution on exponentially small spectral gaps, and absence of exploitable global symmetry in generic SAT instances&mdash;renders this world widely regarded as implausible.</li>
        </ul>
      </li>
    </ul>
  </li>
  <li><b>World 4 (Classical&ndash;Quantum Equivalence):</b> P = BPP = BQP &sub; NP.
    <ul class="l2">
      <li><i>Consequences:</i> Either an undiscovered polynomial-time classical algorithm simulates arbitrary quantum circuits (or factors integers), or a fundamental physical law prevents scalable fault-tolerant quantum coherence beyond bounded qubit counts [15].
        <ul class="l3">
          <li>Recent below-threshold quantum error correction milestones [20] strongly disfavor the physical breakdown hypothesis.</li>
        </ul>
      </li>
    </ul>
  </li>
</ul>

</div>
<div class="fig-wide standalone-wide">
  <img src="{fig_uri('fig03_bqp_np_scenarios.png')}" alt="Four Plausible Structural Worlds of P, NP, and BQP" />
  <div class="fig-cap"><b>Venn Diagram 2.</b> Four logically consistent structural worlds relating P, NP, and BQP. Panel (a) depicts the prevailing theoretical consensus: BQP strictly extends P into the NP-intermediate domain and beyond PH, yet remains incomparable with NP-complete languages.</div>
</div>
<div class="ieee-body">

<h3 id="sec-vi-b">B. Quantum Merlin&ndash;Arthur (QMA) and the Local Hamiltonian Problem</h3>

<p>Just as NP generalizes P by introducing a polynomial-size classical witness verified in P, the class <b>QMA</b> (Quantum Merlin&ndash;Arthur) generalizes BQP by introducing a polynomial-qubit quantum witness state |&psi;&rangle; verified by a polynomial-size quantum circuit <i>V</i>. Formally, a promise problem <i>L</i> = (<i>L</i><sub>yes</sub>, <i>L</i><sub>no</sub>) lies in QMA if:</p>

<div class="eq-row">
  <span class="eq-body"><i>x</i> &isin; <i>L</i><sub>yes</sub> &rArr; &exist;|&psi;&rangle; : Pr[<i>V</i>(<i>x</i>, |&psi;&rangle;) = 1] &ge; 2/3, &nbsp;&nbsp; <i>x</i> &isin; <i>L</i><sub>no</sub> &rArr; &forall;|&psi;&rangle; : Pr[<i>V</i>(<i>x</i>, |&psi;&rangle;) = 1] &le; 1/3</span>
  <span class="eq-num">(11)</span>
</div>

<p>In a landmark quantum analogue of the Cook&ndash;Levin theorem, Kitaev proved that the <i>k</i>-<b>Local Hamiltonian Problem</b> (determining whether the ground-state energy &lambda;<sub>min</sub>(<i>H</i>) of a sum of <i>k</i>-local Hermitian operators <i>H</i> = &Sigma;<sub><i>i</i></sub> <i>H</i><sub><i>i</i></sub> is below threshold <i>a</i> or above <i>b</i> with <i>b</i> &minus; <i>a</i> &ge; 1/poly(<i>n</i>)) is <b>QMA-complete</b> for <i>k</i> &ge; 5, later tightened to <i>k</i> = 2 by Kempe, Kitaev, and Regev [13].</p>

<p>The existence of QMA-completeness profoundly illuminates the limits of quantum tractability. Even though quantum computers natively evolve under local Hamiltonians <i>e</i><sup>&minus;<i>iHt</i></sup> in BQP, <i>finding</i> the lowest-energy ground state of a general frustrated quantum spin system is QMA-complete&mdash;meaning it is believed to be intractable even for a fault-tolerant quantum computer. Thus, just as classical computers cannot efficiently solve arbitrary NP-complete optimization problems despite simulating classical physics in P, quantum computers cannot efficiently prepare arbitrary ground states of complex quantum matter without a guiding ansatz or adiabatic gap guarantee.</p>

<h3 id="sec-vi-c">C. Sampling Complexity, BosonSampling, and Collapse of PH</h3>

<p>Beyond decision problems, quantum computing fundamentally disrupts classical complexity in the domain of <b>sampling problems</b>. In 2011, Aaronson and Arkhipov introduced <b>BosonSampling</b> [14], demonstrating that sampling from the output distribution of <i>n</i> indistinguishable non-interacting photons passing through a linear optical interferometer requires computing matrix <b>permanents</b>&mdash;a #P-hard quantity by Valiant&rsquo;s theorem. They proved that if a classical polynomial-time algorithm could efficiently sample from the exact (or, under plausible conjectures, approximate) BosonSampling distribution, then the classical Polynomial Hierarchy would collapse to its third level (PH = &Sigma;<sub>3</sub><sup>P</sup>).</p>

<p>A parallel hardness argument underpins <b>Random Circuit Sampling (RCS)</b>, the benchmark used in Google&rsquo;s 53-qubit Sycamore demonstration [18] and subsequent 105-qubit Willow experiments [20]. These results prove that even non-universal, intermediate-scale quantum devices execute sampling tasks that appear fundamentally beyond BPP, furnishing strong conditional evidence against the Extended Church&ndash;Turing Thesis without needing to wait for full fault-tolerant Shor circuits.</p>

<h3 id="sec-vi-d">D. Redefining &ldquo;Feasible Computation&rdquo;: Revisiting the Extended Church&ndash;Turing Thesis</h3>

<p>For half a century, theoretical computer science equated &ldquo;physically feasible computation&rdquo; with P (or BPP), an identification codified as the <b>Extended Church&ndash;Turing Thesis (ECTT)</b>: every physically realizable computational device can be simulated by a probabilistic Turing machine with at most polynomial overhead. Quantum complexity theory compels a historic revision to the <b>Quantum Extended Church&ndash;Turing Thesis (QECTT)</b>: every physically realizable computational process in our universe (excluding speculative closed timelike curves or post-selected gravity) can be efficiently simulated by a uniform family of polynomial-size quantum circuits (BQP). Table&nbsp;3 synthesizes the resulting structural realignments across all major complexity regimes.</p>

<div class="table-wide">
  <table>
    <thead>
      <tr>
        <th>Problem Family / Class</th>
        <th>Classical Status</th>
        <th>Quantum BQP Status</th>
        <th>Structural Implication for P vs. NP</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><b>P / BPP Languages</b> (Primality, LP)</td>
        <td>Tractable (Poly-time)</td>
        <td>Tractable (P &sube; BPP &sube; BQP)</td>
        <td>Baseline equivalence; minor polynomial speedups possible.</td>
      </tr>
      <tr>
        <td><b>Abelian HSP</b> (Factoring, DLOG)</td>
        <td>Sub-exponential (GNFS)</td>
        <td><b>Tractable in BQP</b> (Shor)</td>
        <td>Carves out an exponential quantum advantage inside NP &cap; coNP.</td>
      </tr>
      <tr>
        <td><b>NP-Complete</b> (3-SAT, TSP, Max-Cut)</td>
        <td>Exponential (Conjectured)</td>
        <td>Exponential (&Omega;(&radic;<i>N</i>) black-box)</td>
        <td>Quadratic Grover boost only; <b>P &ne; NP remains uncollapsed</b>.</td>
      </tr>
      <tr>
        <td><b>Forrelation &amp; Sampling</b> (RCS)</td>
        <td>Outside PH (Oracle / Cond.)</td>
        <td><b>Tractable in BQP</b></td>
        <td>Demonstrates BQP extends outside classical PH; refutes ECTT.</td>
      </tr>
      <tr>
        <td><b>QMA-Complete</b> (<i>k</i>-Local Ham.)</td>
        <td>Exponential (PSPACE)</td>
        <td>Intractable (Quantum-NP hard)</td>
        <td>Establishes intrinsic physical intractability even for quantum hardware.</td>
      </tr>
    </tbody>
  </table>
  <div class="table-cap"><b>Table 3.</b> Comparative Structural Impact of BQP Across Classical and Quantum Complexity Regimes.</div>
</div>
</div>
<div class="ieee-body">

<!-- ===================== SECTION VII ===================== -->
<h2 id="sec-vii">VII. Heuristic Quantum Optimization for NP-Hard Problems in the NISQ Era</h2>

<p>Although worst-case complexity theory strongly argues that NP-complete languages lie outside BQP, practical operations research, machine learning, and logistics rarely require worst-case exact proofs; they demand high-quality approximate solutions on structured industrial instances. Consequently, an intense body of research investigates whether heuristic quantum algorithms on Noisy Intermediate-Scale Quantum (NISQ) [17] or early fault-tolerant processors can outperform classical metaheuristics such as simulated annealing, tabu search, and branch-and-bound on NP-hard combinatorial optimization.</p>

<h3 id="sec-vii-a">A. Variational Quantum Algorithms: QAOA and VQE</h3>

<p>Hybrid quantum&ndash;classical algorithms pair a parameterized quantum circuit <i>U</i>(<b>&gamma;</b>, <b>&beta;</b>) of shallow depth <i>p</i> with a classical outer-loop optimizer minimizing the expectation value of a problem Hamiltonian <i>H</i><sub><i>C</i></sub> encoding an NP-hard objective such as Max-Cut:</p>

<div class="eq-row">
  <span class="eq-body"><i>F</i><sub><i>p</i></sub>(<b>&gamma;</b>, <b>&beta;</b>) = &langle;&psi;<sub><i>p</i></sub>(<b>&gamma;</b>, <b>&beta;</b>)| <i>H</i><sub><i>C</i></sub> |&psi;<sub><i>p</i></sub>(<b>&gamma;</b>, <b>&beta;</b>)&rangle;, &nbsp;&nbsp; |&psi;<sub><i>p</i></sub>&rangle; = &prod;<sub><i>l</i>=1</sub><sup><i>p</i></sup> <i>e</i><sup>&minus;<i>i&beta;<sub>l</sub> H<sub>M</sub></i></sup> <i>e</i><sup>&minus;<i>i&gamma;<sub>l</sub> H<sub>C</sub></i></sup> |+ &rangle;<sup>&otimes;<i>n</i></sup></span>
  <span class="eq-num">(12)</span>
</div>

<p>Introduced by Farhi, Goldstone, and Gutmann [21], the <b>Quantum Approximate Optimization Algorithm (QAOA)</b> discretizes adiabatic evolution into <i>p</i> alternating layers of cost unitary <i>e</i><sup>&minus;<i>i&gamma; H<sub>C</sub></i></sup> and transverse-field mixer <i>e</i><sup>&minus;<i>i&beta; H<sub>M</sub></i></sup>. Its structural behavior exhibits three distinct regimes:</p>

<ul class="l1">
  <li><b>Shallow-Depth Locality (<i>p</i> = 1, 2):</b> Each qubit&rsquo;s expectation value depends only on its radius-<i>p</i> graph neighborhood.
    <ul class="l2">
      <li><i>Approximation Guarantees:</i> For 3-regular graphs, <i>p</i> = 1 QAOA guarantees a Max-Cut ratio of 0.6924, trailing the classical Goemans&ndash;Williamson semidefinite programming bound of 0.8785.
        <ul class="l3">
          <li>On sparse random graphs with large girth, low-depth QAOA suffers from the <i>Overlap Gap Property (OGP)</i>, provably limiting its approximation ratio below classical message-passing algorithms.</li>
        </ul>
      </li>
    </ul>
  </li>
  <li><b>Intermediate Depth (<i>p</i> &sim; log <i>n</i>):</b> Entanglement spreads across the entire problem graph, enabling global interference patterns that are challenging to simulate classically via tensor networks, though depolarizing noise rapidly degrades the objective ratio as shown in Graph&nbsp;5(a).</li>
  <li><b>Deep Adiabatic Limit (<i>p</i> &rarr; &infin;):</b> By the Trotter&ndash;Suzuki theorem, QAOA recovers exact adiabatic quantum evolution, guaranteeing convergence to the optimal NP-hard solution&mdash;at the cost of potentially exponential circuit depth when spectral gaps close.</li>
</ul>

<h3 id="sec-vii-b">B. Adiabatic Quantum Computation and Quantum Annealing</h3>

<p><b>Adiabatic Quantum Computation (AQC)</b> prepares the easy-to-construct ground state of an initial transverse-field Hamiltonian <i>H</i><sub>0</sub> = &minus;&Sigma;<sub><i>i</i></sub> <i>X</i><sub><i>i</i></sub> and slowly interpolates to the problem Hamiltonian <i>H</i><sub><i>C</i></sub> over total evolution time <i>T</i>:</p>

<div class="eq-row">
  <span class="eq-body"><i>H</i>(<i>s</i>) = (1 &minus; <i>s</i>) <i>H</i><sub>0</sub> + <i>s</i> <i>H</i><sub><i>C</i></sub>, &nbsp;&nbsp; <i>s</i> = <i>t</i> / <i>T</i> &isin; [0, 1], &nbsp;&nbsp; <i>T</i> = &Omega;(1 / &Delta;<sub>min</sub><sup>2</sup>)</span>
  <span class="eq-num">(13)</span>
</div>

<p>where &Delta;<sub>min</sub> = min<sub><i>s</i></sub> (<i>E</i><sub>1</sub>(<i>s</i>) &minus; <i>E</i><sub>0</sub>(<i>s</i>)) is the minimum spectral gap between the ground state and first excited state. Aharonov et al. proved that universal AQC (with non-stoquastic Hamiltonians) is polynomially equivalent to the standard gate model (BQP). However, on hard random instances of 3-SAT and Exact Cover, first-order quantum phase transitions induce exponentially small spectral gaps &Delta;<sub>min</sub> = <i>O</i>(2<sup>&minus;<i>cn</i></sup>), forcing exponential annealing time <i>T</i>&mdash;a physical manifestation of the same intractability barrier observed in the query model.</p>

<h3 id="sec-vii-c">C. Barren Plateaus, Concentration of Measure, and Classical Dequantization</h3>

<p>Practical training of variational quantum algorithms confronts the <b>barren plateau phenomenon</b> [22]: for sufficiently expressive hardware-efficient ansatz circuits forming approximate unitary 2-designs, the variance of the cost-function gradient vanishes exponentially in qubit count <i>n</i>:</p>

<div class="eq-row">
  <span class="eq-body">Var[&part;<sub>&theta;<sub><i>k</i></sub></sub> <i>F</i>(<b>&theta;</b>)] &isin; <i>O</i>(2<sup>&minus;<i>n</i></sup>)</span>
  <span class="eq-num">(14)</span>
</div>

<p>As illustrated in Graph&nbsp;5(b), once gradient variance plunges below the statistical shot-noise floor <i>O</i>(1/&radic;<i>M</i><sub>shots</sub>), classical gradient descent degenerates into an unstructured random walk across an exponentially flat landscape. Compounding this challenge, <b>quantum-inspired classical dequantization</b> (pioneered by Tang&rsquo;s polynomial-time classical recommendation algorithm [23]) demonstrated that several proposed quantum machine learning speedups relied heavily on restrictive low-rank data-access assumptions rather than genuine BQP separations. Table&nbsp;4 summarizes the strengths and limitations of these heuristic paradigms.</p>

<div class="fig-wide">
  <img src="{fig_uri('fig12_qaoa_landscape.png')}" alt="QAOA Approximation Ratio and Barren Plateau Gradient Decay" />
  <div class="fig-cap"><b>Graph 5.</b> Empirical and theoretical limits of variational quantum optimization. (a) Ideal QAOA Max-Cut approximation ratio on 3-regular graphs climbs steadily past the classical Goemans&ndash;Williamson SDP bound (0.8785) only at depth <i>p</i> &ge; 10, whereas realistic NISQ gate noise pulls performance back toward random guessing. (b) Barren plateau exponential decay <i>O</i>(2<sup>&minus;<i>n</i></sup>) of gradient variance in deep hardware-efficient ans&auml;tze versus polynomial decay in shallow local cost functions.</div>
</div>

<div class="table-wide">
  <table>
    <thead>
      <tr>
        <th>Algorithm</th>
        <th>Mechanism</th>
        <th>Primary Bottleneck</th>
        <th>Provable NP-Hard Advantage?</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><b>QAOA</b> [21]</td>
        <td>Parameterized alternating cost/mixer layers</td>
        <td>OGP at low <i>p</i>; barren plateaus &amp; noise at high <i>p</i></td>
        <td>No worst-case proof; empirical gains under study</td>
      </tr>
      <tr>
        <td><b>Quantum Annealing</b></td>
        <td>Continuous stoquastic adiabatic tunneling</td>
        <td>Exponentially closing spectral gap &Delta;<sub>min</sub></td>
        <td>No; constant-factor speedups on tailored landscapes</td>
      </tr>
      <tr>
        <td><b>VQE</b></td>
        <td>Variational ground-state energy minimization</td>
        <td>Measurement overhead &amp; QMA-hardness of general <i>H</i></td>
        <td>Heuristically useful for structured molecular <i>H</i></td>
      </tr>
      <tr>
        <td><b>Grover-Enhanced Branch &amp; Bound</b></td>
        <td>Quantum tree-search speedup over backtracking</td>
        <td>Fault-tolerant T-gate depth &amp; QRAM overhead</td>
        <td>Proven polynomial (quadratic) speedup over classical tree</td>
      </tr>
    </tbody>
  </table>
  <div class="table-cap"><b>Table 4.</b> Evaluation of Heuristic and Hybrid Quantum Approaches to NP-Hard Combinatorial Optimization.</div>
</div>
</div>
<div class="ieee-body">

<!-- ===================== SECTION VIII ===================== -->
<h2 id="sec-viii">VIII. Physical Realizability, Decoherence, and Fault-Tolerant Overhead</h2>

<p>Complexity classes such as BQP abstract away physical noise by assuming ideal unitary gates. Translating asymptotic BQP tractability into physical reality requires bridging the chasm between fragile physical qubits&mdash;subject to thermal relaxation (<i>T</i><sub>1</sub>), dephasing (<i>T</i><sub>2</sub>), and control crosstalk&mdash;and fault-tolerant logical qubits capable of executing billions of coherent gate operations across a deeply integrated hardware-software stack (Fig.&nbsp;3).</p>

<h3 id="sec-viii-a">A. Noise, Decoherence, and the NISQ Bottleneck</h3>

<p>In an uncorrected NISQ circuit of width <i>n</i> and depth <i>D</i> with physical two-qubit gate error rate <i>p</i>, the probability of an error-free execution decays exponentially as (1 &minus; <i>p</i>)<sup><i>O</i>(<i>nD</i>)</sup> &approx; <i>e</i><sup>&minus;<i>pnD</i></sup>. Without active error correction, coherent quantum interference washes out into the maximally mixed state <i>I</i>/2<sup><i>n</i></sup> whenever <i>nD</i> &gg; 1/<i>p</i>. Moreover, theoretical results by Aharonov, Gao, Landau, Liu, and Vazirani show that noisy random circuits with constant depolarizing rate per gate become classically simulable in polynomial time for sufficiently high noise, reinforcing that <b>quantum error correction (QEC) is not merely an engineering convenience, but a complexity-theoretic prerequisite for realizing BQP</b>.</p>

<div class="fig-wide">
  <img src="{fig_uri('fig14_ftqc_stack_architecture.png')}" alt="Full-Stack Architecture of a Fault-Tolerant Quantum Computer" />
  <div class="fig-cap"><b>Fig 3.</b> Five-layer full-stack architecture of a fault-tolerant BQP quantum computer, spanning high-level BQP algorithms, Clifford+<i>T</i> lattice-surgery compilation, sub-microsecond FPGA/ASIC syndrome decoding, cryogenic control electronics, and the physical qubit plane operating near 15&nbsp;mK or in ultra-high vacuum.</div>
</div>

<h3 id="sec-viii-b">B. Surface Codes and the Quantum Fault-Tolerance Threshold Theorem</h3>

<p>The <b>Quantum Fault-Tolerance Threshold Theorem</b> [16] proves that if physical gate error rates <i>p</i> fall strictly below a constant architecture-dependent threshold <i>p</i><sub>th</sub>, arbitrarily long BQP computations can be simulated with polylogarithmic overhead in physical qubits and gates. Among leading QEC architectures, the two-dimensional <b>planar surface code</b> [19] stands out for combining nearest-neighbor planar connectivity with a remarkably forgiving threshold of <i>p</i><sub>th</sub> &approx; 1%. Encoding one logical qubit at code distance <i>d</i> requires approximately 2<i>d</i><sup>2</sup> physical data and syndrome-measurement qubits and suppresses the logical error rate per cycle exponentially:</p>

<div class="eq-row">
  <span class="eq-body"><i>p</i><sub><i>L</i></sub>(<i>d</i>) &approx; 0.1 &middot; (<i>p</i> / <i>p</i><sub>th</sub>)<sup>(<i>d</i> + 1)/2</sup></span>
  <span class="eq-num">(15)</span>
</div>

<p>As plotted in Graph&nbsp;6, once physical error rates cross below <i>p</i><sub>th</sub> &approx; 1% (for example, <i>p</i> = 0.1% to 0.3%), increasing code distance from <i>d</i> = 3 to <i>d</i> = 25 drives logical error rates from 10<sup>&minus;2</sup> down past 10<sup>&minus;12</sup>&mdash;enabling deep fault-tolerant algorithms such as Shor&rsquo;s factoring and quantum phase estimation. Crucially, experimental demonstrations on Google&rsquo;s 105-qubit Willow processor in 2024 confirmed exponential logical error suppression when scaling surface codes from distance <i>d</i> = 3 to <i>d</i> = 5 and <i>d</i> = 7 [20], validating the threshold theorem in physical silicon.</p>

<div class="fig-wide">
  <img src="{fig_uri('fig08_quantum_error_threshold.png')}" alt="Surface Code Logical Error Rate vs Physical Error Rate" />
  <div class="fig-cap"><b>Graph 6.</b> Surface code logical error rate <i>p</i><sub><i>L</i></sub> per syndrome-extraction cycle as a function of physical two-qubit gate error rate <i>p</i> across code distances <i>d</i> &isin; {{3, 5, 9, 17, 25}}. Below the fault-tolerance threshold <i>p</i><sub>th</sub> &approx; 1.0%, scaling code distance suppresses logical errors exponentially.</div>
</div>

<h3 id="sec-viii-c">C. Physical Qubit Modalities and Resource Estimates for BQP Supremacy</h3>

<p>Realizing asymptotic BQP separations imposes substantial constant-factor overhead. Detailed architectural compilations by Gidney and Eker&aring; [24] estimate that factoring a 2048-bit RSA modulus using Shor&rsquo;s algorithm with planar surface codes at physical error rate <i>p</i> = 10<sup>&minus;3</sup> requires roughly <b>20 million physical qubits</b> running for approximately <b>8 hours</b> (dominated by magic-state distillation factories supplying non-Clifford <i>T</i>-gates). Emerging quantum low-density parity-check (qLDPC) codes and neutral-atom reconfigurable qubit arrays promise to reduce this spatial overhead by 5&times; to 10&times;. Fig.&nbsp;4 maps the hardware engineering trajectory connecting present-day NISQ systems to full fault-tolerant BQP regimes, while Table&nbsp;5 compares leading physical qubit modalities.</p>

<div class="fig-wide">
  <img src="{fig_uri('fig07_nisq_vs_ftqc_roadmap.png')}" alt="Hardware Engineering Trajectory from NISQ to FTQC" />
  <div class="fig-cap"><b>Fig 4.</b> Hardware trajectory from NISQ processors to fault-tolerant BQP execution, plotting physical qubit count against two-qubit gate error rate (inverted logarithmic axis). Practical cryptographic and quantum-chemistry advantages lie strictly inside the fault-tolerant regime below <i>p</i><sub>th</sub>.</div>
</div>

<div class="table-wide">
  <table>
    <thead>
      <tr>
        <th>Physical Modality</th>
        <th>2-Qubit Fidelity</th>
        <th>Gate Speed</th>
        <th>Connectivity</th>
        <th>Primary Scaling Strength &amp; Challenge</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><b>Superconducting Transmons</b></td>
        <td>99.5%&ndash;99.8%</td>
        <td>20&ndash;60 ns</td>
        <td>2D Nearest-Neighbor</td>
        <td>Fastest clock rates &amp; proven surface-code QEC [20]; cryogenic wiring bottleneck.</td>
      </tr>
      <tr>
        <td><b>Trapped Ions</b></td>
        <td>99.8%&ndash;99.95%</td>
        <td>50&ndash;300 &mu;s</td>
        <td>All-to-All (Zone)</td>
        <td>Highest gate fidelities &amp; long coherence; slower shuttling &amp; optical control.</td>
      </tr>
      <tr>
        <td><b>Neutral Atom Arrays</b></td>
        <td>99.5%&ndash;99.7%</td>
        <td>0.2&ndash;2 &mu;s</td>
        <td>Dynamic Shuttling</td>
        <td>Rapid scaling to 1,000+ physical qubits &amp; transversal gates; atom loss reload.</td>
      </tr>
      <tr>
        <td><b>Photonic Fusion-Based</b></td>
        <td>98%&ndash;99.2%</td>
        <td>~1 ns (Optical)</td>
        <td>Fiber Networked</td>
        <td>Room-temperature routing &amp; modular networking; photon loss &amp; deterministic sources.</td>
      </tr>
      <tr>
        <td><b>Silicon Spin / Majorana</b></td>
        <td>99.0%&ndash;99.5%</td>
        <td>10&ndash;100 ns</td>
        <td>Dense CMOS 2D</td>
        <td>Ultra-compact semiconductor foundry density; charge noise &amp; material maturity.</td>
      </tr>
    </tbody>
  </table>
  <div class="table-cap"><b>Table 5.</b> Architectural Comparison of Leading Physical Qubit Modalities Toward Scalable Fault-Tolerant BQP Computation.</div>
</div>

<!-- ===================== SECTION IX ===================== -->
</div>
<div class="ieee-body">
<h2 id="sec-ix">IX. Cryptographic and Applied Implications of Redefined Tractability</h2>

<p>The reclassification of integer factorization and discrete logarithms from &ldquo;practically intractable&rdquo; to &ldquo;BQP-tractable&rdquo; represents the most immediate real-world consequence of quantum complexity theory, triggering a global overhaul of digital security alongside transformative scientific capabilities.</p>

<h3 id="sec-ix-a">A. Vulnerability of Public-Key Infrastructure and Harvest-Now-Decrypt-Later</h3>

<p>Nearly all legacy internet authentication, TLS handshakes, digital signatures, and financial key-exchange protocols rely on RSA, Diffie&ndash;Hellman (DH), or Elliptic Curve Cryptography (ECC). Because Shor&rsquo;s algorithm reduces all three to instances of the Abelian Hidden Subgroup Problem in BQP, their effective post-quantum security collapses to zero once fault-tolerant hardware matures. Even prior to the arrival of cryptographically relevant quantum computers (CRQCs), adversaries can execute <b>Harvest-Now-Decrypt-Later (HNDL)</b> attacks&mdash;recording encrypted diplomatic, medical, or financial traffic today to decrypt retroactively in the 2030s. By contrast, symmetric ciphers such as AES-256 suffer only a quadratic Grover reduction from 256-bit to 128-bit effective security, remaining secure without architectural redesign.</p>

<h3 id="sec-ix-b">B. Post-Quantum Cryptography: Lattice-Based LWE, ML-KEM, and ML-DSA</h3>

<p>To restore computational asymmetry in a post-BQP world, cryptographers turned to mathematical problems conjectured to lie outside BQP&mdash;most prominently high-dimensional lattice problems such as <b>Learning With Errors (LWE)</b> and the <b>Shortest Vector Problem (SVP)</b>, which lack the clean Abelian periodicity exploited by the Quantum Fourier Transform. In August 2024, the U.S. National Institute of Standards and Technology (NIST) finalized its flagship Post-Quantum Cryptography (PQC) standards [25]:</p>

<ul class="l1">
  <li><b>FIPS 203 (ML-KEM / CRYSTALS-Kyber):</b> Module-LWE key encapsulation mechanism replacing RSA/ECDH key exchange.
    <ul class="l2">
      <li><i>Hardness Foundation:</i> Worst-case to average-case reductions from approximate Module-SVP on structured polynomial rings.
        <ul class="l3">
          <li>Offers compact ciphertexts (~1.1 KB at ML-KEM-768) and sub-millisecond encapsulation latency on standard CPUs.</li>
        </ul>
      </li>
    </ul>
  </li>
  <li><b>FIPS 204 (ML-DSA / CRYSTALS-Dilithium):</b> Module-LWE/SIS digital signature algorithm replacing ECDSA and RSA-PSS.</li>
  <li><b>FIPS 205 (SLH-DSA / SPHINCS+):</b> Stateless hash-based signature scheme whose security rests purely on symmetric hash preimage resistance against Grover&rsquo;s algorithm.</li>
</ul>

<div class="fig-wide">
  <img src="{fig_uri('fig09_crypto_migration_impact.png')}" alt="Post-Quantum Cryptographic Security Bit-Strength Impact" />
  <div class="fig-cap"><b>Graph 7.</b> Comparison of best-known classical security strength versus effective post-quantum security strength (in bits) across legacy public-key (RSA-2048, ECC P-256), symmetric (AES-128, AES-256), and NIST-standardized lattice-based PQC primitives (ML-KEM-768, ML-DSA-65).</div>
</div>

<div class="table-wide">
  <table>
    <thead>
      <tr>
        <th>Cryptographic Primitive</th>
        <th>Underlying Hard Problem</th>
        <th>Quantum Attack</th>
        <th>Recommended Post-Quantum Action</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><b>RSA-2048 / RSA-4096</b></td>
        <td>Integer Factorization</td>
        <td>Shor&rsquo;s Algorithm (BQP)</td>
        <td>Deprecate; migrate to <b>ML-KEM</b> (FIPS 203) / <b>ML-DSA</b> (FIPS 204)</td>
      </tr>
      <tr>
        <td><b>ECDH / ECDSA (P-256)</b></td>
        <td>Elliptic Curve Discrete Log</td>
        <td>Shor&rsquo;s Algorithm (BQP)</td>
        <td>Deprecate; deploy hybrid X25519 + ML-KEM-768 immediately</td>
      </tr>
      <tr>
        <td><b>AES-128 / SHA-256</b></td>
        <td>Unstructured Key / Preimage</td>
        <td>Grover&rsquo;s Algorithm (&radic;<i>N</i>)</td>
        <td>Upgrade symmetric keys to <b>AES-256</b> and hashes to SHA-384/512</td>
      </tr>
      <tr>
        <td><b>ML-KEM / ML-DSA</b></td>
        <td>Module-LWE / Module-SIS</td>
        <td>No known BQP poly-time</td>
        <td>Primary NIST PQC standards for long-term quantum resilience</td>
      </tr>
    </tbody>
  </table>
  <div class="table-cap"><b>Table 6.</b> NIST Post-Quantum Cryptography Migration Landscape Under BQP Threat Models.</div>
</div>

<h3 id="sec-ix-c">C. Quantum Simulation in Chemistry, Materials Science, and Machine Learning</h3>

<p>Arguably the most constructive manifestation of redefined tractability lies in <b>quantum simulation</b>&mdash;fulfilling Feynman&rsquo;s 1982 vision [26]. Simulating the real-time dynamics and electronic structure of strongly correlated molecules such as the nitrogenase enzyme cofactor <b>FeMoCo</b> (central to biological ammonia synthesis) or high-temperature cuprate superconductors requires exponential memory on classical supercomputers due to fermionic sign problems and entanglement growth. Within BQP, quantum phase estimation paired with block-encoded qubitization simulates <i>n</i>-orbital molecular Hamiltonians in polynomial gate complexity <i>O</i>(poly(<i>n</i>, 1/&epsilon;)), opening a tractable window into catalysis, battery electrolytes, carbon capture, and drug discovery.</p>

<p>Synthesizing all algorithmic, complexity-theoretic, and physical dimensions analyzed thus far, Fig.&nbsp;5 presents the <b>Redefined Tractability Frontier</b>: a two-dimensional landscape illustrating that quantum computing does not erase computational intractability globally, but instead carves a decisive tractability peninsula specifically where high algebraic or physical structure meets large asymptotic scale.</p>

<div class="fig-wide">
  <img src="{fig_uri('fig10_tractability_frontier.png')}" alt="2D Redefined Tractability Frontier Map" />
  <div class="fig-cap"><b>Fig 5.</b> The Redefined Tractability Frontier mapping computational scale against exploitable mathematical or physical structure. Provable BQP advantage flourishes in high-structure regimes (Abelian HSP, Hamiltonian simulation, structured linear algebra), whereas unstructured NP-complete and QMA-complete problems retain an asymptotic intractability wall.</div>
</div>
</div>
<div class="ieee-body">

<!-- ===================== SECTION X (NEW DEEP-DIVE) ===================== -->
<h2 id="sec-x">X. Quantum Interactive Proofs, Fine-Grained Complexity, and Emerging Frontiers</h2>

<p>While the classical P vs. NP question focuses on deterministic computation versus static witness verification, modern complexity theory extends this framework along two dramatic frontiers: <b>quantum interactive proof systems</b> (where entanglement transforms verification power) and <b>fine-grained quantum complexity</b> (which sharpens polynomial-time distinctions inside P itself).</p>

<h3 id="sec-x-a">A. From QMA to QIP = PSPACE and MIP* = RE</h3>

<p>Replacing a single static quantum witness (QMA) with multi-round quantum message exchange between a polynomial-time quantum verifier (Arthur) and an all-powerful quantum prover (Merlin) defines <b>QIP</b> (Quantum Interactive Polynomial Time). Remarkably, Kitaev and Watrous proved that any polynomial-round quantum interactive protocol compresses to just 3 messages, and in 2011 Jain, Ji, Upadhyay, and Watrous proved the celebrated identity <b>QIP = IP = PSPACE</b> [29]&mdash;showing that single-prover quantum interaction does not transcend classical PSPACE!</p>

<p>A far more explosive separation emerges when a classical verifier interacts with <i>two or more non-communicating provers who share unbounded quantum entanglement</i> (the class <b>MIP*</b>). While classical multi-prover interactive proofs satisfy MIP = NEXP, Ji, Natarajan, Vidick, Wright, and Yuen proved in 2020 that <b>MIP* = RE</b> (the class of all recursively enumerable languages, including the undecidable Halting Problem!) [30]. This landmark theorem&mdash;simultaneously refuting Connes&rsquo; Embedding Problem in operator algebras&mdash;reveals that quantum entanglement across isolated provers amplifies verification power infinitely beyond PSPACE and NEXP. Venn Diagram&nbsp;3 maps this interactive hierarchy alongside intermediate classes such as QCMA and SZK.</p>

<div class="fig-wide">
  <img src="{fig_uri('fig11_quantum_oracle_venn.png')}" alt="Quantum Interactive Proof Hierarchy Venn Diagram" />
  <div class="fig-cap"><b>Venn Diagram 3.</b> Structural landscape of quantum interactive proof systems and zero-knowledge classes inside QIP = IP = PSPACE, highlighting the nested placement of P, BPP, SZK, BQP, QCMA, QMA, and QMA(2), while multi-prover entangled proofs (MIP* = RE) transcend PSPACE into undecidability.</div>
</div>

<h3 id="sec-x-b">B. Fine-Grained Quantum Complexity and QSETH</h3>

<p>Even for problems already residing inside P (such as Edit Distance, Orthogonal Vectors, or 3-SUM), practical big-data scalability depends crucially on the <i>polynomial exponent</i> (e.g., <i>O</i>(<i>n</i><sup>2</sup>) versus <i>O</i>(<i>n</i><sup>1.5</sup>)). Classical fine-grained complexity anchors quadratic lower bounds on the <b>Strong Exponential Time Hypothesis (SETH)</b>. Extending this paradigm to BQP, Buhrman, Patro, and Speelman formulated the <b>Quantum Strong Exponential Time Hypothesis (QSETH)</b> [31], conjecturing that no quantum algorithm solves <i>k</i>-SAT (for growing <i>k</i>) substantially faster than Grover&rsquo;s quadratic speedup:</p>

<div class="eq-row">
  <span class="eq-body">&forall;&delta; &gt; 0, &nbsp; &exist;<i>k</i> &isin; &Nopf; : &nbsp; Quantum-Time(<i>k</i>-SAT) &notin; <i>O</i>(2<sup>(1/2 &minus; &delta;)<i>n</i></sup>)</span>
  <span class="eq-num">(16)</span>
</div>

<p>Conditional on QSETH, fine-grained reductions establish sharp quantum polynomial lower bounds inside P&mdash;proving, for example, that Quantum Orthogonal Vectors requires &Omega;(<i>n</i><sup>1 &minus; <i>o</i>(1)</sup>) time and that Grover&rsquo;s acceleration cannot break sub-quadratic barriers for LCS or Edit Distance arbitrarily. Table&nbsp;7 contrasts these interactive and fine-grained complexity extensions.</p>

<ul class="l1">
  <li><b>Key Fine-Grained Consequences Inside P &cap; BQP:</b>
    <ul class="l2">
      <li><i>Orthogonal Vectors (OV):</i> Drops from classical <i>O</i>(<i>n</i><sup>2</sup>) to &Otilde;(<i>n</i>) via Grover, matching the QSETH lower bound.
        <ul class="l3">
          <li>Demonstrates that polynomial BQP speedups can yield decisive practical acceleration on massive datasets even without exponential separation.</li>
        </ul>
      </li>
      <li><i>3-SUM and All-Pairs Shortest Paths (APSP):</i> Quantum walks and amplitude amplification reduce classical <i>O</i>(<i>n</i><sup>2</sup>) / <i>O</i>(<i>n</i><sup>3</sup>) runtimes to &Otilde;(<i>n</i><sup>1.5</sup>) / &Otilde;(<i>n</i><sup>2.5</sup>), respectively.</li>
    </ul>
  </li>
</ul>

<div class="table-wide">
  <table>
    <thead>
      <tr>
        <th>Extended Class / Hypothesis</th>
        <th>Classical Counterpart</th>
        <th>Known Inclusion / Equivalence</th>
        <th>Significance for Tractability</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><b>QCMA</b></td>
        <td>NP / MA</td>
        <td>BQP &sube; QCMA &sube; QMA</td>
        <td>Tests whether classical proofs suffice for quantum verifiers (open).</td>
      </tr>
      <tr>
        <td><b>QMA(2)</b></td>
        <td>NP (Multiple Witnesses)</td>
        <td>QMA &sube; QMA(2) &sube; NEXP</td>
        <td>Unentangled promise strengthens verification; exact upper bound open.</td>
      </tr>
      <tr>
        <td><b>QIP</b> [29]</td>
        <td>IP = PSPACE</td>
        <td><b>QIP = PSPACE</b> (3 rounds)</td>
        <td>Single-prover quantum interaction adds no power beyond PSPACE.</td>
      </tr>
      <tr>
        <td><b>MIP*</b> [30]</td>
        <td>MIP = NEXP</td>
        <td><b>MIP* = RE</b> (Undecidable)</td>
        <td>Shared entanglement amplifies multi-prover verification infinitely.</td>
      </tr>
      <tr>
        <td><b>QSETH</b> [31]</td>
        <td>SETH (<i>O</i>(2<sup><i>n</i></sup>))</td>
        <td>Grover optimality on <i>k</i>-SAT</td>
        <td>Governs exact polynomial speedup limits inside P &cap; BQP.</td>
      </tr>
    </tbody>
  </table>
  <div class="table-cap"><b>Table 7.</b> Quantum Interactive Proof Systems, Entangled Multi-Prover Verification (MIP* = RE), and Fine-Grained Complexity Extensions.</div>
</div>

<h3 id="sec-x-c">C. Open Theoretical Conjectures: Quantum PCP, QCMA vs. QMA, and Circuit Lower Bounds</h3>

<p>Beyond established theorems, three grand open conjectures define the contemporary research frontier at the intersection of quantum information and computational complexity:</p>

<ul class="l1">
  <li><b>The Quantum PCP (Probabilistically Checkable Proofs) Conjecture:</b> Classical PCP theory proves that approximating the maximum number of satisfied clauses in 3-SAT within a constant factor remains NP-hard.
    <ul class="l2">
      <li><i>Quantum Generalization:</i> Asks whether estimating the ground-state energy of a local Hamiltonian <i>H</i> = &Sigma;<sub><i>i</i>=1</sub><sup><i>m</i></sup> <i>H</i><sub><i>i</i></sub> to within a <i>constant fraction</i> &gamma;<i>m</i> (rather than inverse-polynomial precision 1/poly(<i>n</i>)) remains QMA-hard.
        <ul class="l3">
          <li>Equivalently, it asks whether highly entangled quantum ground states can remain robust at constant non-zero temperature (the NLTS theorem, recently proven by Anshu, Breuckmann, and Nirkhe, resolves a major prerequisite!).</li>
          <li>If true, Quantum PCP would imply that even <i>approximate</i> ground-state preparation of generic many-body Hamiltonians is intractable for BQP.</li>
        </ul>
      </li>
    </ul>
  </li>
  <li><b>The QCMA vs. QMA Separation:</b> Does a quantum witness state |&psi;&rangle; strictly exceed the verification power of a classical bit-string witness <i>w</i> when verified by a BQP circuit?
    <ul class="l2">
      <li><i>Oracle Evidence:</i> Aaronson and Kuperberg established a quantum oracle separation between QCMA and QMA, yet no classical oracle separation is known without additional structure.
        <ul class="l3">
          <li>Resolving QCMA vs. QMA directly illuminates whether intrinsically entangled quantum proofs exist that admit no concise classical description.</li>
        </ul>
      </li>
    </ul>
  </li>
  <li><b>Non-Relativizing Circuit Lower Bounds and P &ne; BQP:</b> Just as proving P &ne; NP requires overcoming relativization [11], natural proofs, and algebrization barriers, proving P &ne; BQP unconditionally remains out of reach of existing proof techniques.
    <ul class="l2">
      <li><i>Unconditional vs. Conditional Progress:</i> While unconditional separation awaits breakthrough lower bounds in algebraic and Boolean circuit complexity, conditional separations grounded in factoring hardness, BosonSampling [14], and QEC-verified sampling [20] already provide compelling physical grounds for treating BQP as strictly richer than P.</li>
    </ul>
  </li>
</ul>

<!-- ===================== SECTION XI: CONCLUSION ===================== -->
<h2 id="sec-xi">XI. Conclusion</h2>

<p>The emergence of quantum computing and the formalization of Bounded-Error Quantum Polynomial Time (BQP) mark one of the most profound paradigm shifts in the history of theoretical computer science. Yet as this comprehensive analysis demonstrates, the impact of BQP on the P vs. NP landscape is far more subtle, structured, and intellectually rich than popular narratives suggesting that quantum computers &ldquo;solve NP-complete problems instantly.&rdquo;</p>

<p>First, quantum computation decisively challenges the classical Extended Church&ndash;Turing Thesis. Through coherent amplitude interference, entanglement, non-Clifford magic states, and the Quantum Fourier Transform, BQP elevates pivotal NP-intermediate problems&mdash;most notably integer factorization and discrete logarithms&mdash;as well as quantum many-body simulation and structured sampling tasks from classical intractability into polynomial-time feasibility. Conditional separations such as BosonSampling, the landmark Raz&ndash;Tal oracle separation placing BQP outside the entire Polynomial Hierarchy, and the extraordinary verification power of MIP* = RE further confirm that quantum mechanics fundamentally enriches computational complexity.</p>

<p>Second, BQP does <i>not</i> collapse NP into P. The Bennett&ndash;Bernstein&ndash;Brassard&ndash;Vazirani (BBBV) lower bound proves that black-box unstructured search cannot exceed Grover&rsquo;s quadratic &Theta;(&radic;<i>N</i>) speedup, leaving worst-case NP-complete problems exponential even on ideal quantum hardware. Moreover, the discovery of QMA-complete problems such as the 2-Local Hamiltonian problem establishes that quantum mechanics possesses its own intrinsic intractability frontier, while heuristic NISQ approaches (QAOA, VQE, and quantum annealing) remain constrained by overlap gaps, exponentially closing spectral gaps, and barren plateaus.</p>

<p>Third, bridging theoretical BQP tractability to engineering practice hinges upon scalable fault-tolerant quantum error correction below the surface-code threshold. While recent below-threshold QEC demonstrations validate physical scalability across superconducting and neutral-atom platforms, fault-tolerant cryptographic attacks still require millions of physical qubits&mdash;giving humanity a decisive window to complete global migration to NIST-standardized lattice-based post-quantum cryptography (ML-KEM and ML-DSA). Ultimately, quantum computing does not abolish the P vs. NP barrier; rather, it redraws the map of feasible computation around the deep interplay between algebraic symmetry, quantum interference, and physical law.</p>

<!-- ===================== REFERENCES ===================== -->
<h2 id="sec-refs">References</h2>

<ol class="refs-list">
  <li>S. A. Cook, &ldquo;The complexity of theorem-proving procedures,&rdquo; in <i>Proc. 3rd Annu. ACM Symp. Theory Comput. (STOC)</i>, Shaker Heights, OH, USA, 1971, pp. 151&ndash;158.</li>
  <li>R. M. Karp, &ldquo;Reducibility among combinatorial problems,&rdquo; in <i>Complexity of Computer Computations</i>, R. E. Miller and J. W. Thatcher, Eds. New York, NY, USA: Plenum, 1972, pp. 85&ndash;103.</li>
  <li>L. A. Levin, &ldquo;Universal sequential search problems,&rdquo; <i>Probl. Peredachi Inf.</i>, vol. 9, no. 3, pp. 115&ndash;116, 1973.</li>
  <li>E. Bernstein and U. Vazirani, &ldquo;Quantum complexity theory,&rdquo; <i>SIAM J. Comput.</i>, vol. 26, no. 5, pp. 1411&ndash;1473, Oct. 1997.</li>
  <li>P. W. Shor, &ldquo;Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer,&rdquo; <i>SIAM J. Comput.</i>, vol. 26, no. 5, pp. 1484&ndash;1509, Oct. 1997.</li>
  <li>L. K. Grover, &ldquo;A fast quantum mechanical algorithm for database search,&rdquo; in <i>Proc. 28th Annu. ACM Symp. Theory Comput. (STOC)</i>, Philadelphia, PA, USA, 1996, pp. 212&ndash;219.</li>
  <li>C. H. Bennett, E. Bernstein, G. Brassard, and U. Vazirani, &ldquo;Strengths and weaknesses of quantum computing,&rdquo; <i>SIAM J. Comput.</i>, vol. 26, no. 5, pp. 1510&ndash;1523, Oct. 1997.</li>
  <li>R. E. Ladner, &ldquo;On the structure of polynomial time reducibility,&rdquo; <i>J. ACM</i>, vol. 22, no. 1, pp. 155&ndash;171, Jan. 1975.</li>
  <li>M. Agrawal, N. Kayal, and N. Saxena, &ldquo;PRIMES is in P,&rdquo; <i>Ann. Math.</i>, vol. 160, no. 2, pp. 781&ndash;793, Sep. 2004.</li>
  <li>D. R. Simon, &ldquo;On the power of quantum computation,&rdquo; <i>SIAM J. Comput.</i>, vol. 26, no. 5, pp. 1474&ndash;1483, Oct. 1997.</li>
  <li>T. Baker, J. Gill, and R. Solovay, &ldquo;Relativizations of the P =? NP question,&rdquo; <i>SIAM J. Comput.</i>, vol. 4, no. 4, pp. 431&ndash;442, Dec. 1975.</li>
  <li>R. Raz and A. Tal, &ldquo;Oracle separation of BQP and PH,&rdquo; in <i>Proc. 51st Annu. ACM SIGACT Symp. Theory Comput. (STOC)</i>, Phoenix, AZ, USA, 2019, pp. 13&ndash;23.</li>
  <li>J. Kempe, A. Kitaev, and O. Regev, &ldquo;The complexity of the local Hamiltonian problem,&rdquo; <i>SIAM J. Comput.</i>, vol. 35, no. 5, pp. 1070&ndash;1097, 2006.</li>
  <li>S. Aaronson and A. Arkhipov, &ldquo;The computational complexity of linear optics,&rdquo; <i>Theory Comput.</i>, vol. 9, no. 4, pp. 143&ndash;252, 2013.</li>
  <li>S. Aaronson, &ldquo;BQP and the polynomial hierarchy,&rdquo; in <i>Proc. 42nd ACM Symp. Theory Comput. (STOC)</i>, Cambridge, MA, USA, 2010, pp. 141&ndash;150.</li>
  <li>D. Aharonov and M. Ben-Or, &ldquo;Fault-tolerant quantum computation with constant error rate,&rdquo; <i>SIAM J. Comput.</i>, vol. 38, no. 4, pp. 1207&ndash;1282, 2008.</li>
  <li>J. Preskill, &ldquo;Quantum computing in the NISQ era and beyond,&rdquo; <i>Quantum</i>, vol. 2, p. 79, Aug. 2018.</li>
  <li>F. Arute <i>et al.</i>, &ldquo;Quantum supremacy using a programmable superconducting processor,&rdquo; <i>Nature</i>, vol. 574, no. 7779, pp. 505&ndash;510, Oct. 2019.</li>
  <li>A. G. Fowler, M. Mariantoni, J. M. Martinis, and A. N. Cleland, &ldquo;Surface codes: Towards practical large-scale quantum computation,&rdquo; <i>Phys. Rev. A</i>, vol. 86, no. 3, p. 032324, Sep. 2012.</li>
  <li>Google Quantum AI and Collaborators, &ldquo;Quantum error correction below the surface code threshold,&rdquo; <i>Nature</i>, vol. 638, pp. 920&ndash;926, Dec. 2024.</li>
  <li>E. Farhi, J. Goldstone, and S. Gutmann, &ldquo;A quantum approximate optimization algorithm,&rdquo; <i>arXiv:1411.4028</i>, Nov. 2014.</li>
  <li>J. R. McClean, S. Boixo, V. N. Smelyanskiy, R. Babbush, and H. Neven, &ldquo;Barren plateaus in quantum neural network training landscapes,&rdquo; <i>Nature Commun.</i>, vol. 9, no. 1, p. 4812, Nov. 2018.</li>
  <li>E. Tang, &ldquo;A quantum-inspired classical algorithm for recommendation systems,&rdquo; in <i>Proc. 51st Annu. ACM SIGACT Symp. Theory Comput. (STOC)</i>, Phoenix, AZ, USA, 2019, pp. 217&ndash;228.</li>
  <li>C. Gidney and M. Eker&aring;, &ldquo;How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits,&rdquo; <i>Quantum</i>, vol. 5, p. 433, Apr. 2021.</li>
  <li>National Institute of Standards and Technology (NIST), &ldquo;Module-Lattice-Based Key-Encapsulation Mechanism Standard (FIPS 203) and Digital Signature Standard (FIPS 204),&rdquo; U.S. Dept. of Commerce, Gaithersburg, MD, USA, Aug. 2024.</li>
  <li>R. P. Feynman, &ldquo;Simulating physics with computers,&rdquo; <i>Int. J. Theor. Phys.</i>, vol. 21, no. 6&ndash;7, pp. 467&ndash;488, Jun. 1982.</li>
  <li>D. Deutsch and R. Jozsa, &ldquo;Rapid solution of problems by quantum computation,&rdquo; <i>Proc. R. Soc. Lond. A</i>, vol. 439, no. 1907, pp. 553&ndash;558, Dec. 1992.</li>
  <li>L. Babai, &ldquo;Graph isomorphism in quasipolynomial time,&rdquo; in <i>Proc. 48th Annu. ACM Symp. Theory Comput. (STOC)</i>, Cambridge, MA, USA, 2016, pp. 684&ndash;697.</li>
  <li>R. Jain, Z. Ji, S. Upadhyay, and J. Watrous, &ldquo;QIP = PSPACE,&rdquo; <i>J. ACM</i>, vol. 58, no. 6, Art. no. 30, Dec. 2011.</li>
  <li>Z. Ji, A. Natarajan, T. Vidick, J. Wright, and H. Yuen, &ldquo;MIP* = RE,&rdquo; <i>Commun. ACM</i>, vol. 64, no. 11, pp. 131&ndash;138, Nov. 2021.</li>
  <li>H. Buhrman, S. Patro, and F. Speelman, &ldquo;A framework of quantum strong exponential-time hypotheses,&rdquo; in <i>Proc. 38th Int. Symp. Theor. Aspects Comput. Sci. (STACS)</i>, 2021, pp. 19:1&ndash;19:19.</li>
  <li>D. Gottesman, &ldquo;The Heisenberg representation of quantum computers,&rdquo; in <i>Proc. XXII Int. Colloq. Group Theor. Methods Phys.</i>, Hobart, Australia, 1998, pp. 32&ndash;43.</li>
</ol>

</div>
<div class="ieee-body end-page-wrap">
<!-- ===================== BIBLIOGRAPHY ===================== -->
<h2 id="sec-bib">Bibliography</h2>

<p class="bib-intro">The following foundational textbooks, monographs, and survey volumes provide comprehensive background on classical computational complexity, quantum information theory, and post-quantum cryptography consulted during the preparation of this paper:</p>

<ul class="bib-list">
  <li>S. Arora and B. Barak, <i>Computational Complexity: A Modern Approach</i>. Cambridge, U.K.: Cambridge Univ. Press, 2009.</li>
  <li>M. A. Nielsen and I. L. Chuang, <i>Quantum Computation and Quantum Information</i>, 10th Anniversary Ed. Cambridge, U.K.: Cambridge Univ. Press, 2010.</li>
  <li>M. Sipser, <i>Introduction to the Theory of Computation</i>, 3rd Ed. Boston, MA, USA: Cengage Learning, 2012.</li>
  <li>S. Aaronson, <i>Quantum Computing Since Democritus</i>. Cambridge, U.K.: Cambridge Univ. Press, 2013.</li>
  <li>A. Y. Kitaev, A. H. Shen, and M. N. Vyalyi, <i>Classical and Quantum Computation</i>, Graduate Studies in Mathematics, vol. 47. Providence, RI, USA: Amer. Math. Soc., 2002.</li>
  <li>J. Watrous, <i>The Theory of Quantum Information</i>. Cambridge, U.K.: Cambridge Univ. Press, 2018.</li>
  <li>R. de Wolf, <i>Quantum Computing: Lecture Notes</i>. Amsterdam, The Netherlands: CWI &amp; Univ. of Amsterdam, 2023.</li>
  <li>D. J. Bernstein, J. Buchmann, and E. Dahmen, Eds., <i>Post-Quantum Cryptography</i>. Berlin, Germany: Springer-Verlag, 2009.</li>
  <li>C. H. Papadimitriou, <i>Computational Complexity</i>. Reading, MA, USA: Addison-Wesley, 1994.</li>
  <li>O. Goldreich, <i>Computational Complexity: A Conceptual Perspective</i>. Cambridge, U.K.: Cambridge Univ. Press, 2008.</li>
</ul>

<div class="thankyou-section">
  <div class="thankyou-rule"></div>
  <div class="thankyou-en">Thank You</div>
  <div class="thankyou-bn">ধন্যবাদ</div>
</div>
"""
