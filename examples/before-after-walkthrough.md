# Synthetic Walkthroughs: Prose Revision, Proof Orientation, and Structural Triage

All examples below are **synthetic teaching illustrations**, not excerpts from real unpublished manuscripts.

---

## Example 1: Stripping AI Throat-Clearing Without Strengthening Claims (Epistemic Lock)

### Input draft
```latex
\subsubsection{The Dual-Stage Synergistic Calibration Paradigm}
It is worth noting that computer model calibration plays a pivotal role in modern uncertainty quantification; moreover, delving into discrepancy projection sheds light on complex physical dynamics \cite{wahba1990spline,santner2003design}. It is important to emphasize that while our estimator does not claim to universally dominate under arbitrary heavy-tailed noise, under mild regularity conditions our simulations prove that the framework is robust and insensitive to the smoothing parameter $\lambda$.
```

### Revised text (`stats-journal` profile)
```latex
In computer experiments, calibration estimates unknown simulator parameters $\theta \in \Theta$ from noisy physical observations \cite{wahba1990spline,santner2003design}. Projecting the nonparametric regression estimate onto the simulator manifold separates smoothing error from parametric curvature. Under the Gaussian and Student-$t$ settings evaluated in Section~5, the plug-in estimator maintains empirical coverage close to the nominal level when $\lambda$ is selected by generalized cross-validation.
```

### Diagnostic triage accompanying the edit
- **`[Empirical Evidence]`**: The draft claimed universal robustness and insensitivity to $\lambda$, whereas simulations only evaluate GCV-selected $\lambda$ under two noise laws. The revision scopes the sentence strictly to the reported settings (0 new runs needed). If general $\lambda$-insensitivity is an intended claim, add a sensitivity check over $\lambda / \hat{\lambda}_{\mathrm{GCV}} \in \{0.25, 0.5, 1, 2, 4\}$.

---

## Example 2: Same-Scope Symbol Collision and Unmapped Proof Triage

### Input draft
```latex
Let $m > d/2$ denote the Sobolev smoothness of $\mathcal{H}$. For expensive simulators, we run $m$ computer experiments to build the surrogate $\tilde{\hat{y}}^s$.

\begin{proof}
Let $\epsilon > 0$. $v \in \mathcal{H}$ satisfies $\|v\|_{\mathcal{H}} \le 1$.
\begin{align*}
|T_1(v)| &\le A_1 n^{-1/2} \|v\|_n \\
&\le A_2 n^{-1/2} \|v\|_{L_2}^\delta \|v\|_{\mathcal{H}}^{1-\delta} \\
&\le A_3 n^{-1/2} \lambda^{\delta/2}.
\end{align*}
Moreover, $R_n^2 \le B_1 \lambda$; furthermore, combining bounds yields $|\hat{\theta}_n - \theta^*| \le C_1 R_n^2 + C_2 \sup_v |T_1(v)|$, which underscores the rate.
\end{proof}
```

### Diagnostic triage and revised proof exposition
- **`[Notation]`**: Symbol `$m$` collides within the same section (Sobolev smoothness order vs. number of simulator runs). *Proposal*: Keep `$m$` for Sobolev smoothness and rename the simulator run count to `$N$` (and flatten `\tilde{\hat{y}}^s` to `\hat{y}_N^s` unless two distinct estimation stages are simultaneously active).
- **`[Proof Structure]`**: Prepend a 3-step outline matched to the actual derivation, fix the symbol-initial sentence `$v \in \mathcal{H}$...`, and annotate the display inequalities:

```latex
\begin{proof}
We bound $\|\hat{\theta}_n - \theta^*\|$ in three steps: (1) restrict to the empirical-to-$L_2$ norm-comparability event $\Xi_\epsilon$, (2) bound the linear noise process $T_1(v)$ via Sobolev interpolation, and (3) combine $T_1(v)$ with the quadratic smoothing remainder $R_n^2$ under $\lambda \asymp n^{-1}$.

Fix $\epsilon > 0$ and work on $\Xi_\epsilon$. For any function $v \in \mathcal{H}$ satisfying $\|v\|_{\mathcal{H}} \le 1$ and $\|v\|_{L_2(\Omega)} \le \lambda^{1/2}$, sub-Gaussian concentration conditional on the design and the Sobolev interpolation inequality yield
\begin{align*}
|T_1(v)| &\le A_1 n^{-1/2} \|v\|_n && \text{(sub-Gaussian Hoeffding bound)}\\
&\le A_2 n^{-1/2} \|v\|_{L_2(\Omega)}^\delta \|v\|_{\mathcal{H}}^{1-\delta} && \text{(on $\Xi_\epsilon$ and interpolation)}\\
&\le A_3 n^{-1/2} \lambda^{\delta/2}.
\end{align*}
On $\Xi_\epsilon$, penalized least-squares risk bounds give $R_n^2 \le B_1 \lambda$. Expanding the first-order optimality condition around $\theta^*$ gives $\|\hat{\theta}_n - \theta^*\| \le C_1 R_n^2 + C_2 \sup_{\|v\|_{\mathcal{H}} \le 1} |T_1(v)|$, so choosing $\lambda \asymp n^{-1}$ yields the desired rate.
\end{proof}
```

---

## Example 3: Statistically Sound Experiment Design in Triage

Suppose a draft claims: *"Although Assumption 2 requires sub-Gaussian errors, our confidence intervals remain valid under heavy-tailed noise."* (with only $N(0, \sigma^2)$ simulations in Table 1).

- **Option A (Zero new runs)**: Delete the unsupported heavy-tail sentence or move it to Discussion as an open extension.
- **Option B (Variance-matched stress check)**: Duplicate Table 1 using scaled Student-$t_3$ errors $\varepsilon_i = (\sigma / \sqrt{3})\, T_i$ with $T_i \sim t_3$, matching the variance $\sigma^2$ of the Gaussian baseline so tail thickness is not confounded with a $3\times$ variance increase, and report empirical coverage alongside its Monte Carlo standard error $\sqrt{0.95 \times 0.05 / B}$.
