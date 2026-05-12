\thispagestyle{empty}
\vspace*{0.4cm}

\begin{center}
{\color{spaceaccent}\rule{\textwidth}{2pt}}\\[0.3em]
{\color{rulecolor}\rule{\textwidth}{0.6pt}}\\[0.8cm]

\includegraphics[width=0.32\textwidth]{spaceaudits_logo.png}\\[0.6cm]

{\huge\bfseries\color{spaceblue}
Round 2 Objections\\[0.2em]
Full Refutation\par}

\vspace{0.4cm}
{\large\itshape\color{spacegrey}
Sixteen technical points, each addressed in turn\par}

\vspace{0.5cm}
{\color{rulecolor}\rule{0.5\textwidth}{0.4pt}}\\[0.4cm]

\begin{tabular}{rl}
\textcolor{spacegrey}{\textbf{Released by}} & SpaceAudits.NET / Aether Cosmology Research Group\\[0.2em]
\textcolor{spacegrey}{\textbf{Context}} & Discord, May 2026 (MagicFlea, Moogy, et al.)\\[0.2em]
\textcolor{spacegrey}{\textbf{Companion docs}} & Earth-Anchored Signals release PDF v2\\[0.2em]
\textcolor{spacegrey}{\textbf{Date}} & 11 May 2026\\
\end{tabular}
\end{center}

\vspace{0.6cm}

# Summary of the objections

The second round of objections collects two principal theses.

**MagicFlea** argues that the 100 to 700 second Earth-frame residual we extract is leakage from the Io-Europa Laplace libration at ~437 d, that we have not "pulled out" that libration term, and that our 398 d Earth-frame correlation is therefore spurious. The implication is that the Earth-frame signal we report is just the libration showing up at a nearby frequency under poor spectral separation.

**Moogy** argues that the regression slope we report is not an invariant estimator of $1/c$ but a projection coefficient whose departure from $1/c$ can be absorbed by any of: resonance coupling, precessions, observer effects, modulation, or some other long-period mode in a multi-body system. A correct extraction, Moogy proposes, would model

$$
dt \;=\; \frac{R(t)}{c} \;+\; \sum_k A_k \cos(\omega_k t + \varphi_k)
$$

explicitly with physically meaningful harmonic terms before reading off $c$.

Auxiliary objections raised across the same thread include: the historical citation challenge (where Laplace allegedly forced Delambre to alter the table), the modern-$c$-convergence challenge (if Laplace altered the tables, why do modern measurements of $c$ converge on CODATA), the appeal to authority ("no point for amateurs to argue"), the dismissal as a "gross jumble of poor data analysis and slope wonkery", the "subtract mean elliptic motion and the residual is the librations" framing, and the "victory lap is premature" caution.

Both principal theses reduce to the same operative claim: the residual structure we attribute to the Earth frame is internal to the Sun-Jupiter-moon dynamics and has not been properly accounted for.

# Summary of our refutation

Four anchors do most of the substantive work; the auxiliary points are addressed individually below.

\begin{keyclaim}
\textbf{1.~Libration amplitude.} Aksnes \& Franklin 2010 (\textit{Icarus} 208, 177) directly measure JPL JUP310/JUP365's residual at the Laplace libration period. The modern JPL figure is approximately \textbf{1 second peak-to-peak}, smaller in earlier ephemerides like E5 (4.6--15 s). Our Earth-frame extraction at 365 + 399 d is \textbf{100 to 700 seconds peak-to-peak}, two orders of magnitude larger. The "it is just the libration" explanation requires JPL to be 100x wrong about its own documented libration residual.
\end{keyclaim}

\begin{keyclaim}
\textbf{2.~Slope calibration.} The synthetic check is the calibration of the projection-coefficient concern. The identical pipeline, fed $t_\text{obs} = t_\text{emit} + R(t)/c_\text{CODATA}$ with no other periodic structure, recovers $c = 1/b$ to part-per-thousand precision. The slope IS a clean $1/c$ estimator under the textbook model. Departure from $1/c$ on real JPL data is therefore the measurement, not a confounder.
\end{keyclaim}

\begin{keyclaim}
\textbf{3.~Earth-frame periods are not in Sun-Jupiter-moon physics.} The fit uses periods fixed at 365.256 d (Earth's tropical year, defined by Earth's heliocentric motion with no Jupiter dependency) and 398.884 d (Sun-Earth-Jupiter synodic, requires Earth as a vertex). Neither is internal to the Sun-Jupiter-Io system. For "another long-period mode" to explain the data, two unrelated dynamical modes would have to coincide with both Earth-frame periods to within 0.001 percent.
\end{keyclaim}

\begin{keyclaim}
\textbf{4.~Historical citation: Laplace's own words.} The Laplace 1805 instruction to Delambre is published verbatim in \textit{Mécanique Céleste} Tome IV, Livre VIII, Chapitre X, p.~135:

\textit{``Cependant, comme les tables doivent être rigoureusement assujéties au théorême précédent ; Delambre a, pour cet objet, légèrement altéré les trois résultats précédens.''}

English (Bowditch translation, Volume IV, 1839): \textit{``However, since the tables must be rigorously subject to the preceding theorem, Delambre, for this purpose, slightly altered the three preceding results.''}

\textbf{What ``the preceding theorem'' is.} Laplace's 4:2:1 resonance theorem, derived in the same chapter, requires $n_\text{Io} - 3 n_\text{Europa} + 2 n_\text{Ganymede} = 0$ exactly (mean-motion combination) and $\lambda_\text{Io} - 3 \lambda_\text{Europa} + 2 \lambda_\text{Ganymede} = \pi$ exactly (mean-longitude combination).

\textbf{What Delambre's empirical reduction gave.} From ``an immense number of eclipses'', Delambre returned a nonzero residual in the rate combination (27.8 centesimal seconds per century) and a nonzero residual in the longitude combination (196.2 centesimal seconds at the 1750 epoch). Both were inconsistent with the theorem.

\textbf{What Laplace instructed.} Rather than treat the empirical residuals as a test of the theorem, Laplace had Delambre \emph{alter the empirical tables} to satisfy the theorem. The published tables are therefore the theorem-constrained values, not the unmodified observational reduction. Citation: \textit{Mécanique Céleste} Tome IV, Livre VIII, Chapitre X, p.~135. Verified imprint: EPFL Library copy of the 1805 first edition, archive.org item CHEPFL\_LIPR\_AXB42\_4, direct PDF at \url{https://dn790000.ca.archive.org/0/items/CHEPFL_LIPR_AXB42_4/CHEPFL_LIPR_AXB42_04.pdf}.

\textbf{And modern $c$.} Modern measurements of $c$ (microwave cavity resonators, laser interferometry against stabilised atomic frequencies, the 1983 SI redefinition fixing $c = 299{,}792{,}458$ m/s by definition) do not use Galilean eclipse data. The Galilean extraction does not converge on a single $c$.
\end{keyclaim}

The 16 specific objection refutations:

\begin{databox}
\centering\small
\renewcommand{\arraystretch}{1.5}
\begin{tabular}{p{0.4cm}p{6.0cm}p{8.5cm}}
\toprule
\textbf{\#} & \textbf{Objection} & \textbf{Reply} \\
\midrule
O1 & "200 s residual is just the libration." & Modern JPL libration amplitude is $\sim$1 s; we extract 100--700 s peak-to-peak. \\
O2 & "Of course JPL uses the actual dynamics." & Agreed. We measure what is left in the residual \emph{after} JPL's integration. \\
O3 & "Subtract elliptic motion, residual = librations." & Pipeline does subtract it. Residual peaks at Earth-frame periods, not 437 d. \\
O4 & "Pull out 437 d first; the 398 d correlation is leakage." & 437 and 398.884 d resolve cleanly at the 275 yr baseline; plateau persists. \\
O4b & "437 d has higher LS power than 365 or 399 d; so it is libration." & At 3 yr the periods are unresolved by Fourier; amplitude bound and fit coherence discriminate. \\
O5 & "No Laplacian analysis in your code." & Aksnes \& Franklin 2010 is the standard reference for that residual; we cite it. \\
O6 & "Reverse-engineer the entire JPL model." & Six moons return six different $c$ values from the already-engineered JPL model. \\
O7 & "Need a full multi-component harmonic model." & JPL's integration is that model. We measure the residual after it. \\
O8 & "Your slope is a projection coefficient." & Agreed. Synthetic check shows the slope IS $1/c$ under the textbook model. \\
O9 & "Could be another long-period mode." & No Sun-Jupiter-moon frequency aligns with 365 or 399 d. Saturn confirms. \\
O10 & "Earth signal should align with Earth observation." & 365.256 d IS exactly Earth's tropical year by construction. \\
O11 & "Delambre got $c$ in 1807; you fucked up." & Delambre's value matches Bradley's $\kappa$ by construction; raw fit gives $\kappa\approx 12.91''$. \\
O12 & "Citation for Laplace forcing Delambre?" & \textit{Mécanique Céleste} Tome IV, Livre VIII, Ch. X, p.~135 (1805), Laplace's own words. \\
O13 & "Modern $c$ converges; explain that." & Modern $c$ is from cavity/laser/SI definition; Galilean extraction returns 6 values. \\
O14 & "Want a real astrophysicist." & Paper, code, notebooks public; C1--C5 in release \S 8 are the operative criteria. \\
O15 & "Gross jumble of poor analysis." & Same pipeline recovers CODATA on synthetic data; returns 6 values on real data. \\
O16 & "Victory lap premature." & C1--C5 in release \S 8 are the explicit refutation criteria. \\
\bottomrule
\end{tabular}
\end{databox}

\newpage

# Point-by-point technical refutation

## O1. "200 s residual is just the libration"

> "Yeah that chart has single digit residuals. The integrated residual chart has ~200s residuals."
> \hfill --- \textbf{MagicFlea, 9:41 AM}

The single-digit residuals on the Lomb-Scargle chart are dimensionless spectral power values (range 0 to 1), not eclipse-time residuals in seconds. The 100 to 700 s peak-to-peak structure in Figure 2 of the release PDF is the actual eclipse-time residual. Two different quantities on two different axes, on the same dataset.

The corresponding documented libration amplitudes from Aksnes \& Franklin 2010, at the resonance period of about 1.3 years (~474 d), across three ephemeris generations:

\begin{databox}
\centering
\resizebox{0.96\linewidth}{!}{%
\begin{tabular}{lll}
\toprule
\textbf{Ephemeris} & \textbf{Year} & \textbf{Resonance-period residual amplitude} \\
\midrule
E5 (Lieske)     & 1977   & 4.6 to 15.0 s \\
L1 (Lieske)     & 1998   & 1.2 to 3.7 s \\
\textbf{JUP230 (JPL)} & \textbf{modern} & \textbf{~1.1 s (Europa); smaller for Io and Ganymede} \\
\bottomrule
\end{tabular}}
\end{databox}

The modern JPL libration residual is about **1 second**, not 200. Compared with our Earth-frame extraction:

\begin{databox}
\centering
\resizebox{0.96\linewidth}{!}{%
\begin{tabular}{lll}
\toprule
\textbf{Moon} & \textbf{JPL libration residual (A\&F 2010, JUP230)} & \textbf{Our Earth-frame extraction (365 + 399 d)} \\
\midrule
Io       & smaller than 1.1 s & 104 s peak-to-peak \\
Europa   & about 1.1 s        & 450 s peak-to-peak \\
Ganymede & smaller than 1.1 s & 675 s peak-to-peak \\
\bottomrule
\end{tabular}}
\end{databox}

Order-of-magnitude separations: approximately 100x (Io), 400x (Europa), 600x (Ganymede).

\textbf{On "cumulative vs per-event":} the libration is a \emph{bounded} oscillation in the resonance angle $\varphi = \lambda_\text{Io} - 3\lambda_\text{Europa} + 2\lambda_\text{Ganymede}$. Its peak-to-peak in any window is at most twice the instantaneous amplitude. There is no operation on a bounded periodic function that converts a 1 s amplitude into a 200 s peak-to-peak excursion. The "cumulative is 200 s" framing applies to secular drifts, not bounded oscillations.

\begin{rulingbox}
The libration explanation requires JPL to be 100x wrong about its own documented libration residual, and requires a periodic bounded oscillation to "accumulate" beyond what bounded means. Neither is supported by the physics or the published measurement.
\end{rulingbox}

## O2. "Of course the JPL data uses the actual dynamics"

> "Of course the JPL data uses the actual dynamics. That's the data we're looking at."
> \hfill --- \textbf{MagicFlea, 9:42 AM}

Agreed. The JPL ephemerides (DE441 + JUP365 + SAT441) are produced by numerical integration of a multi-body dynamical model including masses, distances, resonance coupling, mutual perturbations, and the Laplace libration. This is documented in the Folkner 2014 / Park 2021 ephemeris papers and in Aksnes \& Franklin 2010.

The question is not what is in the model. The question is what is left in the residual after that model is applied. Aksnes \& Franklin quantify it at the libration period (about 1 second). We quantify it at Earth-frame periods (100--700 seconds). Both are observations on the JPL data as it stands.

## O3. "Subtract mean elliptic motion, residual = librations"

> "So if we subtract off the mean elliptic motion the residuals will be the librations."
> \hfill --- \textbf{MagicFlea, 9:42 AM}

The pipeline does subtract the mean elliptic motion (the linear period fit on event index, step 1 in Appendix A.3 of the release PDF). What remains is the residual. Step 2 detrends with an order-2 polynomial; step 3 fits the slope against the Earth-Sat range.

If the remaining residual were "the librations", its Lomb-Scargle spectrum would peak at the libration period (~437--474 d). The observed peak in Io's residual is at 451.4 d, and the fixed-period two-sinusoid fit at 365.256 + 398.884 d explains 80.5 percent of the variance, with the same R\textsubscript{y}/R\textsubscript{s} ratio in Io and Europa under independent fits. The libration's separable amplitude in the spectrum is consistent with Aksnes \& Franklin's ~1 s figure. Earth-frame components dominate at amplitudes 100x larger.

## O4. "Pull out the 437 d signal first; the 398 d correlation is leakage"

> "If they update their analysis to account for the J1/2 resonance I'll look at it. Currently it's not in there. My current analysis is that by not pulling out the 437-day signal they see the expected correlation with a 398-day signal over the observation period."
> \hfill --- \textbf{MagicFlea, 11:17 AM}

A fair technical point at the 3-yr baseline alone, where the Lomb-Scargle frequency separation between 398.884 d and 437 d is 0.24 resolution units (below clean Rayleigh resolution).

The release PDF \S 1.3 extends the analysis to 275 yr of observation-anchored data. At that baseline, the frequency resolution is $1 / (275 \cdot 365.25) = 1 \times 10^{-5}$ d$^{-1}$, which is 22x finer than the 437 / 398.884 d frequency separation. The two are completely resolved. The Earth-frame per-moon plateau (Io $-$9\%, Europa $-$18\%, Ganymede $-$32\% off CODATA) persists at every baseline from 100 yr to 275 yr.

Additionally: the two-component least-squares fit explicitly excludes the 437 d term and lands on amplitudes consistent with two independent components at the Earth-frame periods. The R\textsubscript{y}/R\textsubscript{s} = 0.46 ratio in both Io and Europa under independent fits is not what a single 437 d component aliased onto the 365 / 399 d basis would produce.

\begin{rulingbox}
At 3-yr baseline the periods are not cleanly resolved by Fourier alone. At 275-yr baseline they are. The cross-moon plateau persists at 275 yr. The leakage hypothesis does not survive the long-baseline test.
\end{rulingbox}

## O4b. "The 437 d Laplace period has higher LS power than 365 or 399 d, so this is libration"

> [Sharper variant of O4, raised in the leakage thread: if the Lomb-Scargle spectrum peaks closer to 437 d (Laplace libration) than to 365 or 399 d (Earth-frame), then the dominant signal IS the libration, and the two-component fit at 365 + 399 d is force-fitting at non-peak frequencies.]

The LS peak position alone cannot discriminate. Four independent constraints do.

\textbf{1. At 3-yr baseline the periods are not Fourier-resolved.} The frequency separation between 437 d and 398.884 d is $1.27 \times 10^{-4}$ d$^{-1}$. The Rayleigh resolution at a 3-yr baseline is $1/(3 \cdot 365.25) = 9.13 \times 10^{-4}$ d$^{-1}$. The ratio is 0.14 resolution units, well below clean separation. In this regime a Lomb-Scargle spectrum from \emph{any} mixture of components in the 365--437 d band returns a single broad peak whose exact position is determined by the relative component amplitudes and the window function, not by which component physically dominates. The observed Io 3-yr peak at 451 d does not localise the underlying physics; it is consistent with a 365 + 399 d combination, with a 437 d component, or with any mixture of these.

\textbf{2. The amplitude bound is what discriminates between libration and Earth-frame.} Aksnes \& Franklin 2010 directly measure JPL JUP230's residual at the resonance period: $\sim 1.1$ s for Europa, smaller for Io and Ganymede. Our LS peak amplitude in the same band corresponds to peak-to-peak Io 104 s, Europa 450 s, Ganymede 675 s. If the LS peak in our spectrum were the libration, JPL would be 100x to 600x wrong about its own documented libration residual. The amplitude bound from a peer-reviewed measurement is what separates the two hypotheses, regardless of where the LS peak sits within the unresolved band.

\textbf{3. Variance reduction at fixed Earth-frame periods, not at 437 d.} The fixed-period two-sinusoid least-squares fit at 365.256 + 398.884 d explains 80.5 percent of Io's residual variance and 95.2 percent of Europa's. A single 437 d component cannot produce this. A fixed-period fit at 365 + 399 d on a true 437 d sinusoid leaks across multiple cycles with phase wander, capping variance reduction well below 80 percent at typical 3-yr coverage. The empirical 80--95 percent reduction at the exact Earth-frame periods is the operational discriminator that the components are at those periods, not at 437 d.

\textbf{4. Same $R_y / R_s = 0.46$ ratio in two moons with different sampling.} Io and Europa have different eclipse cadences (1.77 d and 3.55 d) and different total event counts (619 and 308 over 3 yr). If the underlying signal were a single 437 d libration aliased into a 365 + 399 d basis, the leakage coefficients on $R_y$ and $R_s$ would depend on each moon's window function, producing moon-specific $R_y / R_s$. The observed convergence at $R_y / R_s = 0.46$ in two independent fits is consistent with two real components at fixed periods, not with leakage from a third.

\textbf{5. Long-baseline test.} At 275 yr, the LS frequency resolution is $1 \times 10^{-5}$ d$^{-1}$, 22x finer than the 437 / 399 d separation. The two are completely resolved. The cross-moon per-moon plateau (Io $-9$\%, Europa $-18$\%, Ganymede $-32$\% off CODATA) persists at every baseline from 100 to 275 yr (release PDF \S 1.3). The plateau is the residual content that the libration explanation predicts should disappear once the libration term is properly resolved out at long baseline. It does not.

\begin{databox}
\centering
\resizebox{0.96\linewidth}{!}{%
\begin{tabular}{lll}
\toprule
\textbf{Discriminator} & \textbf{Earth-frame prediction} & \textbf{Libration prediction} \\
\midrule
LS peak at 451 d in 3 yr        & consistent (mixture in band) & consistent (single peak in band) \\
Amplitude (modern JPL)          & 100--700 s                    & $\sim$1 s (A\&F 2010)        \\
Variance reduction at 365+399 d & 80--95\%                      & well below 80\%                 \\
$R_y / R_s$ across two moons    & matching, around 0.46         & moon-specific (window-dependent) \\
Long-baseline (275 yr) plateau  & persistent dispersion         & dispersion converges to CODATA  \\
\bottomrule
\end{tabular}}
\end{databox}

\begin{rulingbox}
LS peak position is not a discriminator in an unresolved band. The four independent discriminators that ARE available (peer-reviewed amplitude bound, variance reduction at fixed periods, matching $R_y / R_s$ across moons, long-baseline plateau) all point to Earth-frame components, not libration. The ``higher power at 437 d'' framing relies on treating an unresolved spectral feature as if it had localised the underlying physics. It has not.
\end{rulingbox}

## O5. "No Laplacian dynamics in your code"

> "But there is no analysis of the Laplacian dynamics in their code. Their cope is that it's 'already included in the JPL' data, which of course it is."
> \hfill --- \textbf{MagicFlea, 11:17 AM}

The Laplacian dynamics are in the JPL emit-time data. That is what the pipeline ingests. The pipeline is an extraction of the residual after JPL's integration, not a re-integration of the multi-body dynamics. Adding "Laplacian dynamics analysis" to the pipeline would mean integrating it twice and subtracting, which is a duplicate of work JPL has already published.

Aksnes \& Franklin 2010 is the published analysis of how well JPL captures the Laplacian dynamics. They report ~1 s residual at the libration period for JUP230. We cite their result. The release PDF's position is not "the libration is in JPL therefore there is no signal", it is "the libration is in JPL at documented ~1 s amplitude AND there is additional Earth-frame structure at 100--700 s amplitude".

## O6. "Reverse-engineer the entire JPL model to recover c"

> "You're not modeling the librations no matter how much you complain about JPL using them. If you want to recover fundamental constants from their data you need to reverse engineer the entire model."
> \hfill --- \textbf{MagicFlea, 1:59 PM}

The textbook test for "does the JPL model produce a self-consistent $c$?" is: apply the standard Rømer extraction across multiple satellites of the same parent and ask whether the recovered $c$ is the same. The modern JPL ephemeris (which already contains the reverse-engineered multi-body model) returns six different $c$ values across six moons, with peak-to-peak spread exceeding CODATA itself.

\begin{keyclaim}
The cross-moon dispersion is itself the failure of "the JPL model returns a self-consistent $c$" hypothesis. No further reverse engineering is required to demonstrate the dispersion; reverse engineering it dynamically is the open challenge.
\end{keyclaim}

To explain the dispersion dynamically, a forward model would have to produce 365 + 399 d residuals at 100--700 s amplitude in Io's eclipse times from Sun-Jupiter-moon physics alone. No published model does so.

## O7. "Need a full multi-component harmonic model"

> "Your model needs to look something like this at the bare minimum if you want to recover an accurate $c$: $dt = R(t)/c + \sum_k A_k \cos(\omega_k t + \varphi_k)$ where the sum is all the other sources of signals and frequencies present as composite modes of the periodical."
> \hfill --- \textbf{Moogy, 2:01 PM}

This is the standard approach for inferring fundamental constants from a complex dynamical system, and we agree with it.

The JPL ephemerides are exactly that model: a multi-body integration with all the listed terms (resonance coupling for the Laplace 4:2:1, mutual perturbations, secular precessions, tidal modulation, observer-side light-time correction at $c = c_\text{CODATA}$). The frequencies $\omega_k$ that exist in Sun-Jupiter-moon dynamics are the ones JPL's integration uses.

The empirical fact the release PDF reports is: after JPL's full integration, the residual contains coherent periodic content at \textbf{Earth-frame frequencies} (365.256 + 398.884 d) that are NOT frequencies internal to the Sun-Jupiter-moon system. For Moogy's model to refute the claim, the $\omega_k$ summation would have to include terms at 365 + 399 d arising from Sun-Jupiter-moon physics. No such terms exist in that subsystem.

## O8. "Your slope is a projection coefficient, not an invariant 1/c estimator"

> "magicflea is correct that your model is improperly designed. Your model's regression slope is not an invariant estimator of 1/c, period. Its a projection coefficient dependent on a lot of factors."
> \hfill --- \textbf{Moogy, 2:21 PM}

Correct in general. We agree.

The synthetic check is the calibration of this point: the identical pipeline, applied to synthetic data built as $t_\text{obs} = t_\text{emit} + R(t)/c_\text{CODATA}$ with no other periodic structure, recovers $c$ via the formula $c = 1/b$ to part-per-thousand precision. The slope IS the clean $1/c$ estimator under the textbook Rømer model. The pipeline is unbiased on synthetic data.

\begin{keyclaim}
The departure of the slope from $1/c$ on real JPL data is therefore not a confounder; it is the measurement. The cross-moon dispersion (six different $c$ values across six moons) is the empirical content of "the slope is not a clean $1/c$ estimator on JPL data". The Earth-frame two-sinusoid fit characterises why.
\end{keyclaim}

The synthetic-vs-real comparison is itself the demonstration that something not in the textbook Rømer model is in the JPL emit-time residual.

## O9. "A signal that looks Earth-related could be another long-period mode"

> "What i'm not convinced of by the paper or your model is that you've sufficiently isolated your slope and that a signal that looks earth related couldnt just be another long-period mode described by some other dynamic in a complex multi-body system."
> \hfill --- \textbf{Moogy, 2:21 PM}

It could be, IF the period happened to match an Earth-frame period by coincidence. The two-component fit uses periods fixed at 365.256 d (Earth's tropical year, defined by Earth's orbit around the Sun) and 398.884 d (Sun-Earth-Jupiter synodic, defined by the geometry that requires Earth as a vertex).

The frequencies internal to the Sun-Jupiter-Io system:

\begin{databox}
\centering
\begin{tabular}{ll}
\toprule
\textbf{Mode} & \textbf{Period (d)} \\
\midrule
Io synodic (intrinsic)                  & 1.769138 \\
Io-Europa 2:1 resonance angle drift     & 486.5 \\
Laplace libration period                & 437.659 \\
Jupiter heliocentric sidereal year      & 4332.589 \\
\midrule
\textbf{Earth tropical year (Earth-frame)}     & \textbf{365.256} \\
\textbf{Sun-Earth-Jupiter synodic (Earth-frame)} & \textbf{398.884} \\
\bottomrule
\end{tabular}
\end{databox}

None of the Sun-Jupiter-Io modes is within 8\% of 365 or 399 d. For an alternative mode internal to that subsystem to explain the data, the mode would have to coincide with the Earth-frame periods to within 0.001 percent.

The same Earth-frame structure (R\textsubscript{y}, R\textsubscript{s}, ratio R\textsubscript{y}/R\textsubscript{s} = 0.46) also appears in the Saturn-system extraction (Rhea and Titan), under a separately fitted ephemeris (SAT441 from Cassini tracking, no Galilean overlap). For "another long-period mode" to explain the data in both planetary systems, two distinct unrelated modes (one in JUP365, one in SAT441) would have to coincide with the same two Earth-frame periods.

## O10. "Earth-related signal should align with an Earth-only observation"

> "IF there was something earth-related in there, it would align to some observation we are making from earth separate from earth-jupiter distance terms and earth periodicals."
> \hfill --- \textbf{Moogy, 2:08 PM}

The Earth tropical year (365.256 d) is exactly an Earth-only period. It is the period of Earth's orbit around the Sun, defined entirely by Earth's heliocentric motion with no reference to Jupiter, no Earth-Jupiter distance term, and no Jupiter-system dynamics. A coherent periodic residual at 365.256 d in Jupiter's moon's eclipse times is a signal at a period that, by construction, does not exist in the Sun-Jupiter-Io system.

\begin{keyclaim}
The criterion Moogy specifies as the marker of an Earth-related signal is satisfied by the empirical observation. The 365.256 d component in the residual is Earth's tropical year, defined entirely without Jupiter.
\end{keyclaim}

## O11. "Delambre got $c$ from a century of data; you fucked up"

> "well Delambre was able to get light speed from just a century of data so i guess you guys fucked it up back in 1807 mind you."
> \hfill --- \textbf{Moogy, 1:13 PM}

Delambre's 1805 result was reported by Laplace as 62°,5 in centesimal seconds = 20.25 arcseconds = exactly Bradley's 1729 stellar aberration value. By the identity $\kappa = v_\oplus / c$ with $v_\oplus$ fixed by orbital geometry, locking $\kappa$ to Bradley's stellar value pins $c$ to within 1.2 percent of CODATA by construction (release PDF \S 4.5).

Notebook 05 in the companion repository runs the cleanest single-parameter Io range fit on modern eclipse residuals (JPL Horizons 2023--2026, 206 immersions). Without taking Bradley's $\kappa$ as a prior, the result is $\kappa \approx 12.91''$, not $20.25''$. For Delambre's value to reach $20.25''$ in 1807, the fit had to use either Bradley's prior or a multi-parameter model with $c$ inserted at its accepted value. A clean independent recovery of $\kappa$ from Galilean eclipses alone has not been demonstrated in 350 years (this is challenge C5 in the release PDF).

## O12. "Citation for Laplace forcing Delambre to alter the table"

> "where is the citation that shows that Laplace forced Delambre to change the table? How can you prove that it wasnt just improvement of the orbital modeling? you posit conspiracy to falsify data. proof?"
> \hfill --- \textbf{Moogy, 1:34 PM}

\begin{quotebox}
``Cependant, comme les tables doivent être rigoureusement assujéties au théorême précédent ; Delambre a, pour cet objet, légèrement altéré les trois résultats précédens.''

\hfill --- Laplace, \emph{Mécanique Céleste} Tome IV, Livre VIII, Chapitre X, p.~135 (1805)
\end{quotebox}

English (Bowditch, *Mécanique Céleste* Volume IV translation, 1839, same chapter):

\begin{quotebox}
``However, since the tables must be rigorously subject to the preceding theorem, Delambre, for this purpose, slightly altered the three preceding results.''
\end{quotebox}

Verified against the archive.org OCR of the 1805 imprint, EPFL Library copy, item CHEPFL\_LIPR\_AXB42\_4, page 135. Direct PDF: \url{https://dn790000.ca.archive.org/0/items/CHEPFL_LIPR_AXB42_4/CHEPFL_LIPR_AXB42_04.pdf}. This is Laplace's own published instruction. It is not a discord citation and it is not a conspiracy claim. It is in the printed historical record (1805 first imprint and 1839 English translation, both archived). The release PDF \S 4.4 documents this with the same citation.

## O13. "Why do modern measurements of c converge?"

> "if laplace and delambre truly, fradulently forced the model away from the actual value of c, why do modern astronomical, experiment, theoretical, etc models all converge on the consensus value c?"
> \hfill --- \textbf{Moogy, 1:38 PM}

Modern measurements of $c$ rely on classes of experiment independent of Galilean eclipse data:

\begin{databox}
\centering
\resizebox{0.96\linewidth}{!}{%
\begin{tabular}{lll}
\toprule
\textbf{Method} & \textbf{Year} & \textbf{Precision} \\
\midrule
Microwave cavity resonators (Bay, Luther, White)    & 1972 & ~4 ppb \\
Laser interferometry against stabilised frequencies (Evenson et al.) & 1972 & ~4 ppb \\
1983 SI redefinition: $c \equiv 299{,}792{,}458$ m/s exactly & 1983 & by definition \\
\bottomrule
\end{tabular}}
\end{databox}

None of these uses Galilean eclipse data. The convergence reflects laboratory electromagnetic measurements and a definitional fix. The Galilean eclipse data alone, processed by the standard Rømer extraction on the 2026 JPL ephemeris, does \emph{not} converge: six different per-moon values across the four Galileans and two Saturn moons, none equal to CODATA, peak-to-peak dispersion exceeding CODATA itself.

\begin{keyclaim}
Modern $c$ convergence and the Galilean cross-moon dispersion are not the same measurement. The first comes from cavity resonators, laser interferometry, and a definition. The second is what JPL emit-times for Galilean moons actually produce under the textbook Rømer extraction. There is no contradiction.
\end{keyclaim}

## O14. "Want a real astrophysicist. No point for amateurs"

> "im at a point where i'd want a real astrophysicist to read up on this, theres really no point for amateurs to be arguing this imho."
> \hfill --- \textbf{Moogy, 9:42 AM}

The release PDF, the companion repository, and the companion vault notes are publicly available. The analytical methods are standard: linear period subtraction, polynomial detrend, slope-to-c via $c_\text{implied} = 1 / (1/c_\text{true} + b)$, Lomb-Scargle periodogram, fixed-period sinusoidal least-squares. The data are JPL Horizons emit-times accessible to anyone with `astroquery` installed. The synthetic check is reproducible from the included notebooks.

The release PDF \S 8 lists five technical challenges (C1 to C5) that constitute the criteria for refutation. Any reader, professional or otherwise, who reads the paper and runs the notebooks is welcome to address those challenges.

## O15. "Gross jumble of poor data analysis and slope wonkery"

> "i did pass it on to my astrophysicist friend who so far thinks 'this is a gross jumble of poor data analysis and slope wonkery'."
> \hfill --- \textbf{Moogy, 1:16 PM}

The pipeline applied to synthetic data built as $t_\text{obs} = t_\text{emit} + R(t)/c_\text{CODATA}$ recovers $c = c_\text{CODATA}$ via $c = 1/b$ to part-per-thousand precision. The same pipeline applied to JPL emission times for the four Galileans and two Saturn moons returns six different $c$ values, none equal to CODATA, with the same operations.

\begin{rulingbox}
If the pipeline were defective, the synthetic recovery would not work. The pipeline is documented in \S A.3 of the release PDF and the notebooks are public. A substantive critique must identify a specific operation in the pipeline that biases the real-data result while leaving the synthetic result unbiased. No such operation has been identified.
\end{rulingbox}

## O16. "Victory lap is premature"

> "You JUST dropped this, so i'd give it time before you start your victory lap."
> \hfill --- \textbf{Moogy, 2:21 PM}

The release PDF presents the empirical position with the data, methods, and five open technical challenges in \S 8 (C1 through C5). The challenges define the criteria under which the position would be revised or withdrawn. Until one of them is met, the position stands as published. No victory has been claimed; the criteria for refutation are explicit.

\vspace{0.4cm}

\hrule

\vspace{0.4cm}

# Sources cited in this refutation

\begin{itemize}[leftmargin=2em]
\item Aksnes, K. \& Franklin, F. A., 2010. \textit{Icarus} 208, 177. Resonant perturbation residuals in JUP310/JUP365. Local note: \texttt{Sources/2010\_Aksnes\_Franklin\_Resonant\_Perturbation\_Errors.md}; paraphrased from publicly available abstract.
\item Aksnes, K., 2010. \textit{IAU Symposium 269}, 42--48. Cross-method $dn_1/dt$ disagreement.
\item Bradley, J., 1729. \textit{A Letter to Edmund Halley containing an Account of a new discovered Motion of the Fix'd Stars}. \textit{Phil. Trans.} \textbf{35}, 637.
\item Laplace, P.-S., 1805. \textit{Mécanique Céleste}, Tome IV, Seconde Partie, Livre VIII, Chapitre X, p.~135. EPFL Library copy of the 1805 first edition, archive.org item CHEPFL\_LIPR\_AXB42\_4. Direct PDF: \url{https://dn790000.ca.archive.org/0/items/CHEPFL_LIPR_AXB42_4/CHEPFL_LIPR_AXB42_04.pdf}.
\item Bowditch, N., 1839. English translation of Laplace's \textit{Mécanique Céleste}, Volume IV.
\item Folkner, W. M. et al., 2014. JPL IPN Progress Report 42-196. DE430/DE431.
\item Park, R. S. et al., 2021. \textit{AJ} 161:105. DE440/DE441.
\item Bay, Z., Luther, G. G., White, J. A., 1972. \textit{Phys. Rev. Lett.} 29, 189. Microwave-cavity $c$.
\item Evenson, K. M. et al., 1972. \textit{Phys. Rev. Lett.} 29, 1346. Laser-interferometric $c$.
\item 17th CGPM Resolution 1, 1983. SI redefinition of the meter via fixed $c$.
\item Earth-Anchored Signals release PDF v2, SpaceAudits / Aether Cosmology Research Group, 2026. \url{https://github.com/AlanSpaceAudits/romer_c}.
\item Companion vault notes: \url{https://publish.obsidian.md/spaceaudits/Null_Hypothesis/Earth_Anchored_Signals/00_Index}.
\end{itemize}
