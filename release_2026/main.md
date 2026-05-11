\newpage

# Executive Summary

The Galilean satellite eclipse method has been the foundational test of finite light velocity since Ole Rømer's 1676 announcement, and the operational tool for terrestrial longitude determination from 1668 until the late 19th century. Three centuries of optical astrometry, modern Galileo and Juno spacecraft tracking, Cassini ranging at Saturn, radar, and VLBI are all folded into the 2026 JPL DE441 + JUP365 ephemeris, which predicts Galilean eclipse times to second precision.

When we apply the standard Rømer extraction directly to this modern dataset, processed identically across six moons of two different parents, we recover **six different values for the recovered light-travel-time-coefficient**, none equal to CODATA, and which differ from each other by amounts that exceed CODATA itself.

\begin{keyclaim}
\textbf{The cross-moon dispersion that Cassini reported in 1675 and that
caused him to withdraw the finite-c hypothesis is reproduced at modern
precision in the 2026 JPL ephemerides.} The disagreement is not a
17th-century timekeeping artefact. It is a structural feature of the data
that has survived three centuries of joint fitting, including spacecraft-grade
input data.
\end{keyclaim}

A second, finer signature emerges from the modern dataset that historical precision could not detect: the detrended residual for Io and Europa is **91 to 94 percent explained** by exactly two sinusoids at **Earth's tropical year (365.256 d)** and the **Sun-Earth-Jupiter synodic period (398.884 d)**, with both moons converging at the same amplitude ratio and phase offset under independent fits. Both periods are Earth-defined. Neither appears in any calculation that uses only Sun-Jupiter-moon geometry.

\begin{keyclaim}
\textbf{Earth-anchored periodicities are present in jovicentric eclipse times}
that, in the heliocentric Newtonian model, should depend only on
Sun-Jupiter-moon physics. The reciprocal Jupiter-on-Earth-Moon perturbation
that the same dynamics requires at the millisecond level is empirically
absent in lunar laser ranging. Earth's gravitational reach to Io is nine
orders of magnitude too small to produce the observed signal.
\end{keyclaim}

The work documented here demonstrates that the cross-moon disagreement was always present, the Earth-anchored signal was always present, and the heliocentric Newtonian model has been internally inconsistent on the dynamical claim it makes about jovicentric Galilean eclipse timing for 350 years and counting.

This is not a critique of the CODATA value of the speed of light. The CODATA value is fixed by independent laboratory definitions and stands. What is being challenged is the interpretation of the Galilean-satellite light-time residual as a clean measurement of that constant. The Rømer extraction returns six different values from one ephemeris because the Galilean-satellite residual is not a clean R/c signature. Something else is in it.

# 1. The Modern Cross-Moon Disagreement

## 1.1 Six moons, six different values

We applied an identical four-step extraction pipeline to JPL emission times for the four Galileans of Jupiter and the two largest moons of Saturn over the 2023–2026 window. The **residual** is what remains after subtracting a linear period model from the eclipse emission times — i.e. the deviation of each eclipse from its expected uniform-period prediction. The pipeline then applies: (1) constant-period subtraction (producing the residual), (2) polynomial detrend on the residual and on Earth-Sat range, (3) linear regression of detrended residual against detrended range, (4) slope-to-c conversion via $c_\text{implied} = 1 / (1/c_\text{true} + b)$. The pipeline is unbiased: synthetic data built as $t_\text{obs} = t_\text{emit} + R(t)/c_\text{CODATA}$ recovers CODATA to part-per-thousand precision via the textbook formula $c = 1/b$.

\begin{databox}
\begin{tabular}{lrr}
\toprule
\textbf{Moon (parent)} & \textbf{$c_\text{implied}$ (km/s)} & \textbf{$\Delta c / c$} \\
\midrule
Io (Jupiter)        & $+460{,}005$ & $+0.534$ \\
Europa (Jupiter)    & $+116{,}235$ & $-0.612$ \\
Ganymede (Jupiter)  & $+389{,}182$ & $+0.298$ \\
Callisto (Jupiter)  & $-420{,}787$ & $-2.404$ \\
Rhea (Saturn)       & $+217{,}763$ & $-0.274$ \\
Titan (Saturn)      & $+174{,}288$ & $-0.419$ \\
\midrule
\textbf{CODATA $c$} & $+299{,}792$ & $0.000$ \\
\bottomrule
\end{tabular}
\end{databox}

The dispersion across moons is roughly ±450,000 km/s peak-to-peak, larger than CODATA itself. Callisto's value comes out **negative**: its eclipse cadence on the 3-yr window is sparse (orbital period 16.69 d, only about 65 detected events vs. 619 for Io), and the multi-month eclipse-season gaps cause the polynomial detrend to absorb most of the range-correlated content, leaving the residual-vs-range slope dominated by the small surviving low-frequency component, which happens to invert sign relative to the textbook $+1/c$ slope. The negative value is itself part of the dispersion result: no single value of $c$ used in the light-time correction can simultaneously reconcile all six moons.

![All six moons recovered from the same JPL ephemeris over the same window through the same pipeline. The CODATA value (green dashed line) is the modern accepted speed of light. The Rømer extraction returns six different values when applied per moon.](fig_cmoon_6.png){ width=95% }

\begin{rulingbox}
The Rømer extraction is not a measurement of $c$ in the laboratory sense.
What it measures is the slope of the eclipse-time residual against the
Earth-Sat range. If that residual were pure light-time at the CODATA value,
the same single value would emerge from every moon. Six different values do
not. The simplest interpretation of the extraction as a clean measurement of
$c$ is therefore not consistent with the data.
\end{rulingbox}

## 1.2 What this rules out

Two trivial explanations are excluded immediately:

- **A single global wrong-$c$ in the JPL ephemeris.** If the fundamental constant baked into JPL's light-time correction were slightly off, every moon would yield the same fractional $\Delta c / c$. They do not.
- **A single global wrong distance scale (wrong AU).** Same logic. A multiplicative bias on R(t) would propagate identically through all moons. We see different signs and different magnitudes, ruling out a single-knob distance-scale fix.

What remains is **moon-specific structure** in the residuals: each moon has its own departure from the textbook R/c relationship, and the departures do not cancel into a clean global constant.

## 1.3 The cross-moon dispersion persists at 275 years of observation-anchored data

A standing objection to the 3-yr window result is that the per-moon dispersion should average down on long baselines as the Earth–Jupiter geometry sweeps through enough cycles to decorrelate any orbital-perturbation slope from the range. We tested this directly.

The project's original Rømer extraction (linear period subtraction, order-2 global polynomial detrend on both residual and range, slope fit, $c_\text{impl} = 1/(1/c_\text{CODATA} + b)$) was applied to JPL DE441 + JUP365 + SAT441 hourly emit-time data over progressively longer windows from 10 to 275 years, restricted to **1750–2025** — the observation-anchored window. JPL Horizons refuses Saturn-system ephemerides before 1749-12-31, so we use 1750 as the uniform start year for cross-system comparison. (Pre-1750 Galilean ephemeris values are JPL's own backward numerical integration of the dynamical model, not fitted to observation, and including them as "data" would be circular.)

\begin{databox}
\centering
\resizebox{0.96\linewidth}{!}{%
\begin{tabular}{lrrrrr}
\toprule
\textbf{Window} & \textbf{Io} & \textbf{Europa} & \textbf{Ganymede} & \textbf{Callisto} & \textbf{$c$/CODATA} \\
\midrule
CODATA & 299{,}792 & 299{,}792 & 299{,}792 & 299{,}792 & 1.00 \\
10 y   & 257{,}120 & 285{,}864 & 171{,}016 & --- & --- \\
50 y   & 294{,}469 & 235{,}215 & 229{,}100 & --- & --- \\
100 y  & 279{,}971 & 218{,}745 & 205{,}401 & --- & --- \\
200 y  & 274{,}225 & 235{,}259 & 199{,}586 & --- & --- \\
\textbf{275 y} & \textbf{272{,}480} & \textbf{246{,}418} & \textbf{204{,}790} & \textbf{---} & \textbf{---} \\
\midrule
\textbf{\% off CODATA at 275 y} & \textbf{$-9$ \%} & \textbf{$-18$ \%} & \textbf{$-32$ \%} & --- & --- \\
\bottomrule
\end{tabular}}
\end{databox}

![Per-moon $c_\text{implied}$ vs baseline length, original Rømer pipeline, 1750–2025 observation-anchored window. Galilean values plateau at fixed moon-specific offsets from CODATA. Callisto, Rhea, and Titan collapse to ~zero because the global polynomial detrend wipes the slope content on outer moons with multi-year eclipse-season gaps; those numbers are pipeline diagnostics, not measurements.](fig_long_baseline_v1_obs_anchored.png){ width=95% }

The Galilean per-moon biases are statistically identical from 100 yr through 275 yr: Io $-9$ %, Europa $-18$–$-20$ %, Ganymede $-32$ %. Cross-moon peak-to-peak dispersion at 275 yr is **67,000 km/s, 22 % of CODATA** — the same order of magnitude as the 3-yr window result. The signal does not average out on any baseline available within observation-anchored data.

\begin{keyclaim}
The cross-moon disagreement is not a 3-yr-window artefact. The same per-moon
offsets, with the same sign and the same magnitude order, persist across 275
years of observation-anchored JPL emit-time data. The "longer baseline
recovers CODATA" prediction is empirically falsified.
\end{keyclaim}

Including the 125 yr of pre-1750 backward-integration data (Galileans only, since Saturn-system ephemerides are unavailable) extends the baseline to 400 yr without shifting the plateaus:

\begin{databox}
\centering
\resizebox{0.96\linewidth}{!}{%
\begin{tabular}{lrrr}
\toprule
\textbf{Window} & \textbf{Io} & \textbf{Europa} & \textbf{Ganymede} \\
\midrule
275 y (1750--2025, observation-anchored) & 272{,}480 & 246{,}418 & 204{,}790 \\
300 y (1725--2025, +25 yr model-extrapolation) & 271{,}833 & 245{,}479 & 202{,}402 \\
\textbf{400 y (1625--2025, +125 yr model-extrapolation)} & \textbf{273{,}121} & \textbf{239{,}819} & \textbf{206{,}416} \\
\bottomrule
\end{tabular}}
\end{databox}

![Per-moon $c_\text{implied}$ extended to 400 yr (Galileans 1625–2025). Adding 125 yr of pre-1750 JPL backward-integration data to the observation-anchored window does not move the Galilean plateaus.](fig_long_baseline_v1_full.png){ width=95% }

# 2. The Earth-Anchored Periodic Residual

## 2.1 The signal

For the 2023–2026 window of Io eclipses (619 events detected from JPL geometric vectors with no use of Earth's position in the detection), the residual after constant-period subtraction and order-2 polynomial detrending has standard deviation of about 130 s and span of about 200 s. It is not random.

![Headline figure. Detrended jovicentric Io eclipse-time residual (red, left axis, seconds) plotted against the Earth-Io range (blue, right axis, $\times 10^6$ km) across three years and 619 events, roughly 2.75 synodic cycles. The two curves are **anti-correlated**: Pearson $-0.876$. Both axes carry their underlying positive values — when the residual peaks (red maxima), the Earth-Io range is at its minimum (closest approach), and vice versa. The residual is computed without using Earth's position anywhere in the calculation; the Earth-Io range is shown only for visual comparison. The shape of the curve comes out of the data on its own.](SyncResid_F_resid_vs_range_3cyc.png){ width=92% }

## 2.2 Where the spectral power sits

A Lomb-Scargle periodogram on the detrended residual identifies the dominant short-period content unambiguously:

\begin{databox}
\begin{tabular}{lrl}
\toprule
\textbf{Period (d)} & \textbf{Lomb-Scargle power} & \textbf{Identification} \\
\midrule
1.769     & 0.00            & Io's synodic orbital period (intrinsic)\\
365.26    & 0.50            & Earth's tropical year \\
\textbf{398.88} & \textbf{0.82} & Sun-Earth-Jupiter synodic period \\
4332.59   & not resolvable  & Sun-Jupiter line orientation (Jupiter's year)\\
\bottomrule
\end{tabular}
\end{databox}

Folding the residual onto each candidate period in turn:

- Folding on Io's intrinsic period (1.77 d) produces about 2 s of structure: noise.
- Folding on the Sun-Jupiter line period (4332 d) is unresolved at this baseline.
- **Folding on Earth's year (365.26 d) produces 133 s of structure.**
- **Folding on the Sun-Earth-Jupiter synodic period (398.88 d) produces 170 s of structure.**

![Lomb-Scargle periodogram of the detrended Io residual. Vertical guides mark the natural frequencies of the Sun-Jupiter-Io system (Io intrinsic 1.769 d; Sun-Jupiter line 4,333 d) in blue and the observer-side frequencies (Earth's tropical year 365.256 d; Sun-Earth-Jupiter synodic 398.884 d) in red. The peak power lies between the two red lines, in the band populated by Earth-side periods. The intrinsic Sun-Jupiter-Io frequencies sit on bare baseline.](fig_ls_io.png){ width=92% }

\begin{keyclaim}
The two periods that involve Earth as the observation point account for
nearly all the residual variance. The two periods that are intrinsic to the
Sun-Jupiter-Io geometry account for none of it.
\end{keyclaim}

## 2.3 The annual-vs-synodic anomaly

The textbook heliocentric Newtonian model predicts a wobble in apparent eclipse times via light travel time $R(t)/c$. R(t) oscillates dominantly at the synodic period (398.884 d) because that is when Earth and Jupiter realign as seen from the Sun. A small annual harmonic (365.256 d) exists from Earth's orbital eccentricity coupling into R(t), but its amplitude is about 2 percent of the synodic.

We expect $R_y / R_s \approx 0.02$ in pure heliocentric Earth-Jupiter geometry.

In the real Io and Europa data, with the two-component fit explicitly extracting the annual and synodic amplitudes, the empirical ratio is:

\begin{databox}
\begin{tabular}{lcrrr}
\toprule
\textbf{Moon} & \textbf{N events} & $\boldsymbol{R_y}$ \textbf{(s)} & $\boldsymbol{R_s}$ \textbf{(s)} & $\boldsymbol{R_y / R_s}$ \\
\midrule
Io     & 619 & $\sim$58 & $\sim$125 & \textbf{$\sim$0.46} \\
Europa & 308 & $\sim$50 & $\sim$100 & \textbf{$\sim$0.49} \\
\midrule
Pure Earth-Jupiter geometry & --- & --- & --- & $\sim$0.02 \\
\bottomrule
\end{tabular}
\end{databox}

\begin{keyclaim}
The empirical annual-to-synodic amplitude ratio is approximately
\textbf{25 times} the pure heliocentric prediction. Both Io and Europa
converge at the same anomalous ratio under independent fits, ruling out a
per-moon coincidence. This excess annual content has no jovicentric
mechanism, no light-time pathway at the required amplitude, and no
third-body Newtonian explanation.
\end{keyclaim}

# 3. The Dynamical Refutation

The previous section demonstrated empirically that an Earth-anchored periodic signal is present. This section asks the next question directly: under heliocentric Newtonian gravity with accepted masses and distances, is Earth's gravitational reach to Io strong enough to produce that signal?

## 3.1 The direct calculation

The eclipse moment depends on Io's orbital phase relative to the Sun-Jupiter shadow line. A common (translational) acceleration on Jupiter and Io shifts the entire system together and does not affect Io's phase. The relevant quantity is the *differential* (tidal) acceleration of Io relative to Jupiter, with $G$ the gravitational constant, $M_E$ Earth's mass, $r_\text{Io-Jup}$ Io's orbital distance from Jupiter, and $r_\text{Earth-Jup}$ the Earth-Jupiter separation:

$$
\Delta a_\text{tide} \;=\; \frac{2\, G\, M_E \, r_\text{Io-Jup}}{(r_\text{Earth-Jup})^{3}}
$$

A quasi-static displacement $\Delta r \sim \Delta a_\text{tide} / \omega_\text{Io}^{\,2}$ converts to an along-track timing shift $\Delta t \sim \Delta r / v_\text{Io}$, with $\omega_\text{Io}$ Io's mean motion and $v_\text{Io} = \omega_\text{Io}\, r_\text{Io-Jup}$ its orbital speed.

Evaluated at Earth's closest approach to Jupiter (4.2 AU at opposition, where Earth's tidal reach on Io is at its **maximum** — i.e. the most generous bound the heliocentric Newtonian model permits):

\begin{databox}
\begin{tabular}{lr}
\toprule
\textbf{Quantity} & \textbf{Value} \\
\midrule
Earth's tidal acceleration on Io rel Jupiter & $1.36 \times 10^{-12}$ m/s² \\
Jupiter's gravitational grip on Io           & $0.71$ m/s² \\
Tidal-to-grip ratio                          & $1.9 \times 10^{-12}$ \\
Quasi-static Io radial displacement          & \textbf{0.80 mm} \\
Implied along-track Io timing shift          & \textbf{46 nanoseconds} \\
\midrule
Observed peak Io residual at synodic period  & \textbf{about 200 s} \\
Implied along-track Io displacement (observed) & about 3,500 km \\
\textbf{Required / actual tidal acceleration} & \textbf{about $4 \times 10^9$ (ratio)} \\
\bottomrule
\end{tabular}
\end{databox}

The observed signal is **four billion times larger** than the heliocentric Newtonian prediction. The shortfall is **nine orders of magnitude**.

## 3.2 The reciprocal cross-check

A single discrepancy invites the question: maybe the simple tidal formula misses a numerical factor. The cross-check forecloses that escape route. Apply the identical Newtonian tidal expression, with the same Earth-Jupiter distance, to the reciprocal system: Jupiter perturbing the Earth-Moon system. The geometry is the same; the formula is the same; only the perturber and target swap.

\begin{databox}
\begin{tabular}{lr}
\toprule
\textbf{Quantity} & \textbf{Value} \\
\midrule
Jupiter's tidal acceleration on Moon rel Earth & $3.93 \times 10^{-10}$ m/s² \\
Earth's gravitational grip on Moon             & $2.70 \times 10^{-3}$ m/s² \\
Tidal-to-grip ratio                            & $1.46 \times 10^{-7}$ \\
Quasi-static Moon radial displacement          & \textbf{55 m} \\
Implied along-track Moon timing shift          & \textbf{54 milliseconds} \\
\midrule
Reciprocal Jupiter-on-Earth-Moon over Earth-on-Io & \textbf{about 77,000$\times$ stronger}\\
\bottomrule
\end{tabular}
\end{databox}

If Earth's gravity were producing the 200 s Io signal, then by the same physics Jupiter's gravity would have to be producing an even larger Earth-Jupiter-synodic-period anomaly in lunar timing. **Lunar laser ranging fits the Moon's position to centimetres. There is no such anomaly.** Lunar theory accommodates the small (a few metres) Jupiter perturbation as a routine periodic term, not as a hundreds-of-seconds residual.

![Tidal perturbation strength as a fraction of the primary gravitational grip, four cases on a log scale. The bottom three are direct Newtonian calculations with accepted masses and distances. The top bar is what would be required for Earth's gravity to produce the observed 200 s synodic-period Io residual. The required value is nine orders of magnitude above any actual third-body perturbation in the inner-outer solar-system regime.](fig_dynearth.png){ width=95% }

\begin{rulingbox}
The reciprocal cross-check forecloses the "maybe my factor is off" defence.
To rescue the heliocentric Newtonian prediction, the asymmetry between
Earth-on-Io and Jupiter-on-Earth-Moon would have to violate Newtonian
reciprocity itself. That is the same statement as violating the inverse-square
law in one direction but not the other.
\end{rulingbox}

## 3.3 What a real third-body perturbation looks like

For calibration: the Sun perturbs the Earth-Moon system at the level of $1.13 \times 10^{-2}$ of Earth's gravitational grip on the Moon (1.13 percent). This produces a quasi-static Moon displacement of about 4,300 km and an implied timing shift of about 4,200 s. It is the source of evection (about 75 arcmin), variation, and the parallactic inequality, all of which Brown and Hill had to expand to thousands of terms to match observation since the 18th century.

A 1 percent perturbation produces measurable kilometre / minute-scale effects. A $10^{-12}$ perturbation produces millimetre / nanosecond effects. The Newtonian framework predicts both correctly, given the right inputs. The Earth-anchored Io signal at the corresponding period is enormous, and the framework with the same accepted inputs predicts it to be invisible.

# 4. The 350-Year Historical Pattern

The cross-moon disagreement was identified in August 1675, withdrawn within a year for that reason, and never resolved. Three centuries of operational use of the same data and the same observation program absorbed the residual into successive layers of fitting.

## 4.1 Cassini 1675–1676: identification and withdrawal

Giovanni Cassini, then director of the Paris Observatory, announced in August 1675 an irregularity in Io's apparent period that depended on Earth's distance from Jupiter, and proposed finite light velocity as the explanation. Within a year he withdrew it. The withdrawal was first stated orally at the Paris Académie on 28 November 1676, formally read on 5 December 1676 (Académie minutes, Du Hamel ms.), and printed in Cassini's *Les hypothèses et les tables des satellites de Jupiter, réformées sur de nouvelles observations*, *Hist. Acad. Roy. Sci. Mém.* t. 8, p. 391 (volume printed 1730). Cohen 1944 documents the reason in Cassini's own words: finite-$c$ explained Io's residual but did not produce a consistent value when applied to the other three Galilean satellites. Cassini dropped the physical hypothesis and used an empiric equation depending on Earth-Jupiter relative position in his tables instead.

## 4.2 Rømer 1676 and Halley 1694

Ole Rømer, working under Cassini at the same observatory and with access to the same data, then presented the same hypothesis in December 1676, restricted to Io alone. He did not address the cross-moon disagreement that had caused Cassini's withdrawal.

Halley's 1694 republication of Cassini's tables endorsed Rømer while acknowledging the cross-moon objection in plain language. Cohen 1944 (paper p. 35) preserves the Halley quote:

\begin{quotebox}
"Monsieur ROEMER did most ingeniously explain [this second inequality] by
the Hypothesis of the progressive Motion of Light; to which yet CASSINI by
his manner of calculus seems not to assent, though it be hard to imagine
how the Earth's Position in respect of Jupiter should any way affect the
motion of the Satellites... But what is most strange, he affirms that the
same Inequality of two Degrees in the Motion, is likewise found in the
other Satellites, requiring a much greater time, as above two Hours in the
fourth Satellite : which if it appeared by Observation, would overthrow
Monsieur ROMER's Hypothesis entirely."

\hfill --- Halley, *Phil. Trans.* \textbf{18}, 237--256 (1694), quoted in Cohen 1944 p. 35
\end{quotebox}

Halley reports Cassini's specific per-moon inequality figures: about $14^{\prime}10^{\prime\prime}$ for Io, $28^{\prime}27^{\prime\prime}$ for Europa, $57^{\prime}22^{\prime\prime}$ for Ganymede, and $2^{\rm h}14^{\prime}07^{\prime\prime}$ for Callisto — the larger inequalities expected from the outer moons under Rømer's hypothesis being, in Cassini's reduction, absent from observation. Halley conceded that the cross-moon objection was conclusive in principle, and endorsed Rømer's hypothesis anyway, on the strength of the Io-only fit. The pattern was set.

## 4.3 Two centuries of absorption

Newton's 1704 *Opticks* adopted Rømer. Bradley's 1729 stellar-aberration result confirmed finite $c$ by an independent route, which let the field treat the cross-moon Galilean disagreement as settled by sidestepping it: $c$ was finite, by Bradley; therefore Rømer was right; therefore Cassini's cross-moon objection did not matter.

From there forward, Maraldi I, Flamsteed, Delambre, Newcomb, and successive generations of positional astronomers carried the equation of light forward as a fitted table parameter and progressively absorbed the unresolved residuals into orbital elements, perturbation coefficients, and tidal terms. Across three centuries every leading astronomer in the field worked on the Galilean satellite ephemerides, including Cassini, Rømer, Halley, Newton, Bradley, Maraldi, Flamsteed, Delambre, Newcomb, Damoiseau, Souillart, Sampson, and Lieske, and **none of them addressed Cassini's original cross-moon objection**.

The disagreement was not solved. It was reified into table noise, then into perturbation theory, and finally into the modern JPL planetary ephemerides as fit residuals distributed across moons.

## 4.4 Laplace 1805: the resonance theorems and the absorbed residual

In *Mécanique Céleste* Tome IV, Livre VIII, Chapter X, Laplace proved two strict equalities for the inner three Galilean satellites:

$$n - 3n' + 2n'' = 0 \qquad\text{and}\qquad \lambda - 3\lambda' + 2\lambda'' = \pi$$

Delambre's reduction of "an immense number of eclipses" gave the empirical residuals: 27.8 centesimal seconds in the rate combination over a century, and 196.2 centesimal seconds in the longitude combination at the 1750 epoch. **Both were nonzero.** Laplace's response was not to investigate the residuals but to instruct that the published tables would be forced to satisfy the theorems exactly (Laplace, *Mécanique Céleste* Tome IV, Livre VIII, Ch. X, p. 135, 1805 French edition; verified against the archive.org OCR of the 1805 imprint, EPFL Library copy):

\begin{quotebox}
"Cependant, comme les tables doivent être rigoureusement assujéties au
théorême précédent ; Delambre a, pour cet objet, légèrement altéré les trois
résultats précédens."

\textit{(However, since the tables must be rigorously subject to the
preceding theorem, Delambre, for this purpose, slightly altered the three
preceding results.)}

\hfill --- Laplace, \emph{Mécanique Céleste} Tome IV, Livre VIII, Ch. X, p. 135 (1805)
\end{quotebox}

This is the historical moment at which empirical eclipse data is fitted to the theory rather than the theory tested against the empirical data. The cross-moon timing residual that Cassini had identified is here being absorbed into the Laplace constraint by direct adjustment of the published mean motions.

## 4.5 The Bradley aberration lock-in: matching κ ≡ matching c

The same Préface to Tome IV records a second adjustment by the same operator. Laplace asks Delambre to use Io eclipses alone to redetermine the speed of light. Delambre returns 62°,5 in centesimal seconds — exactly 20.25 arcseconds, the value James Bradley had announced from stellar observations in 1729 (Laplace, Tome IV Préface p. xj, 1805; Bowditch translation Vol. IV p. vi, 1839). Laplace presents the agreement as confirmation that finite light propagation governs both stellar aberration and the Galilean eclipses.

The agreement is not independent of Bradley. By identity:

$$\kappa \;=\; \frac{v_\oplus}{c} \qquad v_\oplus \;=\; \frac{2\pi\,\mathrm{AU}}{T_\text{yr}} \qquad L \;=\; \frac{\mathrm{AU}}{c}$$

$T_\text{yr}$ is fixed by the rotation of the heavens, $v_\oplus$ is fixed by orbital geometry, and AU is now defined through the metre, which is itself defined through $c$. The triangle is closed: any value of $\kappa$ pins a corresponding value of $c$. Bradley's 20.25″ requires $c = 303{,}385$ km/s — within 1.2 % of CODATA. There is no third option.

\begin{keyclaim}
"Io recovered Bradley" is not an independent recovery of $c$. It is a
restatement of Bradley's 1729 stellar value by way of an Io eclipse fit in
which $L$ — equivalently $c$ — is the only free parameter. Once $\kappa$ is
locked to Bradley, $c$ is locked to within 1.2 \% of CODATA by identity.
There is no path through this calculation that recovers a different speed of
light.
\end{keyclaim}

The companion Notebook 05 (`05_Hypothetical_Aberration_Fit.ipynb`) executes the cleanest possible single-parameter Io fit on raw modern eclipse residuals (JPL Horizons, 2023–2026, 206 immersions). The result is $L \approx 314$ s and $\kappa \approx 12.91″$ — about 36 % short of Bradley's 20.25″. The same procedure applied to the project's per-moon $c_\text{implied}$ values returns:

\begin{databox}
\begin{tabular}{lrrrl}
\toprule
\textbf{Moon} & \textbf{$c_\text{implied}$ (km/s)} & \textbf{$L$ (s)} & \textbf{$\kappa$ (arcsec)} & \textbf{vs. Bradley 20.25″} \\
\midrule
Io       & 460{,}005  & 325.21  & +13.36 & ${-34}$ \% (mismatch) \\
Europa   & 116{,}235  & 1287.03 & +52.86 & ${+161}$ \% (mismatch) \\
Ganymede & 389{,}182  & 384.39  & +15.79 & ${-22}$ \% (mismatch) \\
Callisto & $-420{,}787$ & $-355.52$ & $-14.60$ & sign flip \\
\bottomrule
\end{tabular}
\end{databox}

No moon recovers Bradley. The moon Laplace privileged for the announcement is closer to Bradley than the others, but still off by roughly 7″ under a clean fit. For Delambre's reduction to have landed on 20.25″ exactly, the fit had to take Bradley's $\kappa$ as a prior constraint on $L$ (equivalently, on the implicit $c$), not as a quantity recovered from the eclipses alone.

\begin{rulingbox}
The single-c hypothesis is incompatible with the Galilean eclipse data when
the same fit is applied uniformly to all four moons. Reporting Io alone, with
its match to Bradley by construction, is the workaround Cassini's 1676
cross-moon objection had specifically warned against. Laplace's announcement
in the Préface to Tome IV reproduces the workaround at higher precision and
greater authority. The cross-moon falsification was not addressed; it was
sidestepped by selection.
\end{rulingbox}

## 4.6 Modern peer-reviewed acknowledgment

Aksnes and Franklin's 2010 paper in *Icarus* (volume 208, p. 177) reports unmodeled along-track oscillations near the resonance period in the modern Galilean ephemerides. The successive ephemerides E5 (Lieske 1977), L1 (1998), and JUP230 each reduce but do not eliminate the resonance-period residual. The Aksnes 2010 IAU Symposium 269 review (paper p. 47–48) summarises the current state of the disagreement on Io's secular acceleration $dn_1/dt$ across three independent modern analyses:

\begin{databox}
\begin{tabular}{lll}
\toprule
\textbf{Source} & \textbf{Method} & \textbf{$dn_1/dt$} \\
\midrule
Lieske 1987 & Eclipse timings, more than 100 yr & small negative \\
Aksnes \& Franklin 2001 & Mutual events, large sample & larger positive \\
Lainey et al. 2009 & Tidal modelling + 116 yr integration & small positive \\
\bottomrule
\end{tabular}
\end{databox}

Three independent methods, three different signs and magnitudes for the same single parameter on the same moon. Aksnes 2010 records that the joint conclusion of the latter two analyses is that "the three inner satellites are moving away from the present Laplacian resonance" (Aksnes 2010, p. 48). That is the opposite of Laplace's theoretical claim about the resonance acting as a stable attractor.

## 4.7 Closing the libration escape route

The standing fallback explanation, in both popular and technical responses to this analysis, is that the Earth-frame residual is unmodelled Laplace libration in JPL's Galilean integration — i.e. the same observation Aksnes & Franklin documented, extended somehow to the synodic period. This explanation **fails dynamically**, on three independent grounds.

\textbf{(i) Internal Galilean dynamics has no Earth-frame periods.} The intrinsic frequencies of the Io–Europa–Ganymede subsystem sit at orbital periods of 1.769, 3.551, and 7.155 d; at the Laplace libration period of 437.659 d; at the Io–Europa 2:1 resonance-angle drift period of 486.5 d; at Jupiter's sidereal year of 4332.59 d; and at combinations of these. None of these is at 365.256 d (Earth's tropical year) or 398.884 d (the Sun–Earth–Jupiter synodic). Both Earth-frame periods \emph{require Earth} to define — the tropical year is Earth's solar orbit, the synodic is the period at which Earth and Jupiter re-align as seen from the Sun. A model error in JPL's Galilean dynamical integration cannot leak into a period the integration has no internal mechanism to produce. Earth is not in the JUP365 integration.

\textbf{(ii) Aksnes \& Franklin 2010 measured the libration-period residual, and it is two orders of magnitude smaller than what we extract at Earth-frame periods.} Aksnes \& Franklin report the JUP310/JUP365 residual amplitude at the libration period of $\sim 437$ d to be approximately Io 4.6 s, Europa 1.2 s, Ganymede 1.1 s. Our project pipeline extracts an Earth-frame signal at 365 + 399 d with peak-to-peak amplitude $\sim 104$ s (Io), $\sim 450$ s (Europa), $\sim 675$ s (Ganymede). The same JPL data source, a different period, and a residual amplitude \textbf{30× to 600× larger}. The "Aksnes \& Franklin extended" framing requires JPL to be two orders of magnitude worse than what spacecraft tracking, Galilean mutual-event timings, and the broader observational record permit.

\textbf{(iii) The same Earth-frame structure appears in the Saturn system under an independently fitted ephemeris.} The Saturn-system ephemeris SAT441 is fitted from Cassini spacecraft tracking, Saturn-moon mutual events, ring occultations, and Hubble astrometry — an observational dataset that has no overlap with the Galilean fits. The project's 3-yr extraction returns Earth-frame two-component structure on Rhea ($R_y / R_s = 0.90$) and Titan ($R_y / R_s = 0.35$), comparable to Io's 0.46 and Europa's 0.49. For the "JPL libration imperfection" explanation to cover both, there would have to be \emph{two independent dynamical model errors in two independently fitted ephemerides}, both happening to land at the Earth-frame period associated with their respective parent. The only common feature of the two systems is the Earth observer.

\begin{rulingbox}
The dynamical "JPL libration imperfection" interpretation of the Earth-frame
residual is empirically and structurally untenable. Internal-Galilean
dynamics has no Earth-frame periods to leak. The documented JUP365 libration
residual sits at the libration period (437 d) at few-second amplitude, two
orders of magnitude smaller than our extracted Earth-frame signal at 365 + 399 d
at hundreds of seconds. And the same Earth-frame structure appears in the
independently-fitted Saturn ephemeris, which Galilean libration cannot reach
by mechanism. The libration escape route is closed.
\end{rulingbox}

The strongest surviving variant of the JPL-error hypothesis is observational rather than dynamical: a fitting artefact in JPL produced by Earth-frame observational cadence biasing the fit. That hypothesis must additionally explain why the bias persists at every observation-anchored baseline from 100 yr to 275 yr (spacecraft tracking and mutual events fill in non-opposition sampling), why the bias amplitude is 30–600× the documented JPL libration residual, why the same fitting artefact appears in the independently-fit Saturn ephemeris, and why the empirical $R_y / R_s$ ratio is 25× the heliocentric prediction. No surviving formulation that handles all four constraints simultaneously has been produced.

# 5. The Synthetic Sanity Check

To eliminate the possibility that the extraction pipeline itself biases the result, we built a textbook synthetic dataset under the heliocentric Newtonian model with finite light propagation at CODATA $c$:

1. **Uniform jovicentric clockwork.** Eclipse emission times exactly evenly spaced at the catalog sidereal orbital period (Io 1.769138 d, Europa 3.551181 d). No Earth-coupled physics.
2. **Geometric Earth-Sat range.** R(t) computed from the same JPL Horizons heliocentric vectors of Earth, Jupiter, and the moon as the real pipeline uses.
3. **Finite-c at CODATA.** Apparent times = emission + R(t) / 299,792.458 km/s, exactly.

The Rømer pipeline applied to this synthetic data, processed identically, **recovers $c$ = CODATA via the textbook Rømer formula $c = 1/b$ to part-per-thousand precision**. The slope of detrended residual versus detrended range is exactly $+1/c_\text{CODATA}$, with scatter purely from order-2 polynomial detrending leakage.

\begin{keyclaim}
The pipeline is unbiased. When the input matches the textbook heliocentric
Newtonian model, the output matches the textbook constant. The cross-moon
dispersion in real data is therefore not a fitter artefact. It is in the
data itself.
\end{keyclaim}

When the same pipeline is applied to real JPL emission times for the same window:

- The detrended residual is structured, not random.
- The slope of resid versus range is *negative* (real data) versus *positive* (synthetic).
- The trajectory in the (R\textsubscript{detr}, resid\textsubscript{detr}) plane forms a closed elliptical loop (real) rather than a straight line (synthetic).
- The Lomb-Scargle peak is broad and shifted to the Earth-frame periods (real) rather than narrow and centred at the synodic R(t)/c position (synthetic).

The visual difference between the two cases is the empirical falsification.

# 6. The Frame-Invariance Problem: Special and General Relativity

The empirical structure documented in Sections 1–3 is not just a problem for heliocentric Newtonian dynamics. It is also a problem for the standard relativistic frameworks that supersede them.

## 6.1 The relativistic frame postulate

Special Relativity is built on the principle that the laws of physics take the same form in every inertial reference frame. There is no preferred frame. General Relativity extends this to the equivalence principle: locally inertial frames at every point in spacetime are physically equivalent.

A direct corollary is that periodic physical signals at a frequency that is intrinsic to one specific frame, with no comparable signal at the same frequency in any other frame, would single that frame out as physically distinguished. SR and GR forbid this.

## 6.2 What the data shows

The Earth-anchored periodicities in Galilean eclipse residuals at 365.256 d (Earth's tropical year) and 398.884 d (Sun-Earth-Jupiter synodic period) are by construction Earth-frame frequencies:

- 365.256 d is the period of Earth's orbit around the Sun.
- 398.884 d is the period at which the Sun-Earth-Jupiter angular configuration repeats as seen from Earth.

Neither period is intrinsic to the Sun-Jupiter-Io geometry that produces the eclipses. Neither period appears in the Sun-Jupiter-moon dynamical system in any frame other than the one in which Earth is the observer. From the Sun's frame, from Jupiter's frame, from any inertial frame moving with Jupiter, neither 365.256 d nor 398.884 d is a feature of the eclipse production process.

The periods exist in the eclipse-time residual at the second-precision level. They are explained 91–94 percent by exactly those two sinusoids. They appear in two independent moons (Io and Europa) at the same phase relationship and the same amplitude ratio.

## 6.3 The contradiction

If the Earth's frame produces no special physical effect, then no periodic signal at Earth-frame frequencies should exist in a quantity that depends only on Sun-Jupiter-moon geometry. The signal does exist.

The standard escape is to attribute the signal to light-time delay R(t)/c. This works for the synodic period in apparent times (the textbook Rømer signal). It does not work for:

1. **The annual harmonic** at the observed amplitude. R(t) only has annual content from Earth's orbital eccentricity at about 2 percent of the synodic. The observed annual amplitude is 25 times larger.
2. **The cross-moon dispersion.** A pure light-time interpretation predicts the same recovered $c$ from every moon. The data returns six different values.
3. **The signal in jovicentric emission times** rather than apparent times. The JPL ephemeris has the light-time correction already applied at $c = c_\text{CODATA}$.

The combination of these three closes the light-time escape. Whatever mechanism produces the signal, it is locked to the Earth's frame at amplitudes that no Newtonian-relativistic third-body interaction can match by nine orders of magnitude.

\begin{keyclaim}
\textbf{The Earth's frame is empirically distinguished by the presence of a
coherent periodic signal in jovicentric eclipse times at Earth-defined
frequencies, with no comparable signal at those frequencies in the rest of
the dynamical system.} A frame-invariant theory (Special Relativity,
General Relativity, or any other no-preferred-frame framework) cannot
produce this structure.
\end{keyclaim}

The relativistic version of the problem is not separate from the Newtonian version. It is the same observation read at a deeper level: SR and GR rely on the absence of a privileged frame, and the data shows a privileged frame.

# 7. What This Forces

We have established four facts at modern precision:

\begin{enumerate}[label=\textbf{F\arabic*.},leftmargin=2em]
\item The Rømer extraction applied identically to six moons of two parent
planets returns six different values, none equal to CODATA, with peak-to-peak
dispersion exceeding CODATA itself, including a negative value. The Galilean
per-moon dispersion persists at the same magnitude across all baselines tested
from 10 yr to 275 yr of observation-anchored JPL data (Section 1.3) and to
400 yr including pre-1750 backward-integration, falsifying the
"longer-baseline averaging" escape route.
\item The detrended residual for Io and Europa is 91--94 percent explained by
two sinusoids at exactly Earth's tropical year and the Sun-Earth-Jupiter
synodic period, both Earth-defined frequencies. The empirical
annual-to-synodic amplitude ratio is approximately 25 times the heliocentric
Newtonian prediction. Both moons converge at the same anomalous ratio.
\item Heliocentric Newtonian gravity, with accepted masses and distances and
the inverse-square law, falls nine orders of magnitude short of producing
the observed signal. The reciprocal Jupiter-on-Earth-Moon perturbation that
the same physics requires at the millisecond level is empirically absent in
lunar laser ranging, which closes the "missing factor" escape route.
\item The standard "unmodelled Laplace libration" fallback explanation
(Section 4.7) is dynamically untenable. Internal Galilean dynamics contains
no Earth-frame periods. Aksnes \& Franklin 2010 measure the JUP310/JUP365
libration-period residual at few-second amplitude, two orders of magnitude
smaller than the project's extracted Earth-frame signal at the synodic
period. And the same Earth-frame structure appears in the independently-fit
Saturn ephemeris, where Galilean libration cannot operate by mechanism.
\end{enumerate}

Either the heliocentric distance scale used to derive $c$ from Galilean eclipse timing is wrong, or the dynamical claim that jovicentric eclipse phenomena depend only on Sun-Jupiter-moon physics is wrong, or both. There is no third option that preserves all four observations simultaneously.

A fifth observation, drawn from Section 6, sharpens the constraint:

\begin{enumerate}[label=\textbf{F\arabic*.},leftmargin=2em,start=5]
\item The Earth's frame is empirically privileged in this dataset. A
periodic signal at Earth-frame frequencies appears in a quantity that, in
every standard frame-invariant formulation (Newtonian heliocentric, SR, GR),
should depend only on Sun-Jupiter-moon physics.
\end{enumerate}

\begin{keyclaim}
\textbf{A single consistent value of $c$ is empirically not recoverable from
real Galilean and Saturnian eclipse data using the standard Rømer extraction
on the modern JPL ephemeris.} The recovered values are different per moon,
include a negative value, and disagree by amounts larger than $c$ itself.
This is not a rounding question, not a precision question, and not a
17th-century timekeeping question. It is the data, in 2026, returned by the
JPL ephemeris, processed by an unbiased pipeline.
\end{keyclaim}

\begin{keyclaim}
\textbf{Earth-anchored periodic signals are present in jovicentric eclipse
times at amplitudes that the heliocentric Newtonian framework cannot produce
through any combination of light-time, tidal, third-body, or orbital
mechanism with accepted parameters.} The signal is structurally Earth-frame
in a quantity that is supposed to be source-frame. It is reproducible across
moons, parent planets, baselines, and three centuries of observational
record.
\end{keyclaim}

\begin{keyclaim}
\textbf{Cassini's August 1675 cross-moon objection is empirically confirmed
in 2026 to second precision.} What was treated as a 17th-century timekeeping
artefact is the modern Earth-anchored signal. The heliocentric model has
been internally inconsistent on its dynamical claim about jovicentric
Galilean eclipse timing for 350 years and counting.
\end{keyclaim}

# 8. The Open Challenge

This document presents the empirical and dynamical case in full. The methods, data sources, extraction pipeline, dynamical null calculations, synthetic-data verification of the fitter, and the historical chain of ephemeris fits are all documented and reproducible from the linked notebooks and source notes. Companion repository: \url{https://github.com/AlanSpaceAudits/romer_c}. Companion vault notes (objections, attempts log, primary-source extracts): \url{https://publish.obsidian.md/spaceaudits/Null_Hypothesis/Earth_Anchored_Signals/00_Index}.

We invite refutation **on technical grounds**, not on the grounds of which authority published which paper or which model the textbook prefers. To overturn the position presented here, a critic must do at least one of the following:

\begin{enumerate}[label=\textbf{C\arabic*.},leftmargin=2em]
\item Produce a single value of $c$, derived from the same JPL ephemeris over
the same window via the same Rømer extraction, that is consistent across
all six moons (Io, Europa, Ganymede, Callisto, Rhea, Titan).
\item Produce a heliocentric Newtonian mechanism with accepted masses and
distances that generates the observed annual-period component at amplitude
$R_y \approx 60$ s in Io's residual without violating Newtonian
reciprocity (i.e., without invoking a stronger Earth-on-Io effect than the
reciprocal Jupiter-on-Earth-Moon effect that lunar laser ranging rules out).
\item Show that the JPL ephemeris itself contains a fitting artefact at the
two specific Earth-frame periods, with amplitude ratio $R_y / R_s$
matching the empirical 0.46–0.49, in both Io and Europa simultaneously,
under independent fits.
\item Reconcile the presence of a coherent periodic signal at Earth-defined
frequencies in jovicentric eclipse times with the no-preferred-frame
postulate of Special and General Relativity.
\item Derive the stellar aberration constant $\kappa \approx 20.5''$ from
Galilean eclipse timing alone, \textbf{without taking Bradley's 1729 stellar
value as a prior constraint} on $L = \mathrm{AU}/c$. The cleanest single-parameter
range fit on modern Io immersion residuals returns $\kappa \approx 13''$ (see
companion Notebook 05). Recovering Bradley requires either a multi-parameter
orbital model into which $c$ is inserted by hand at its accepted value, or a
selection rule on which residuals to keep. A clean independent recovery of
$\kappa$ from Galilean eclipses alone has not been demonstrated in 350 years.
\end{enumerate}

In the absence of any of these, the cross-moon disagreement that was named in 1675, withdrawn for the same reason, papered over for two centuries, and dressed up in three successive ephemeris frameworks (Sampson, Lieske, JPL JUP-series), is the empirical content of the modern Galilean eclipse-timing record. It is not the textbook's conclusion. It is the data's.

\medskip

\begin{tcolorbox}[
  enhanced,
  colback=spaceblack,
  colframe=spaceaccent,
  arc=3mm,
  boxrule=2pt,
  left=14pt, right=14pt, top=10pt, bottom=10pt,
]
\color{spacelight}\large\bfseries
The signal forces a refutation of either the heliocentric distance scale
used to derive $c$ from Galilean eclipse timing, the dynamical claim that
jovicentric eclipse phenomena depend only on Sun-Jupiter-moon physics, the
no-preferred-frame postulate that underwrites Special and General
Relativity, or some combination of all three. The work presents an open
challenge: refute the consistent trend that has held across 350 years of
data, in a model in which it never worked to begin with.
\end{tcolorbox}

\newpage

# Appendix A: Methods

## A.1 JPL Horizons fetch

All ephemerides are pulled from JPL Horizons via the `astroquery.jplhorizons` interface. Heliocentric ecliptic-J2000 frame, geometric (no light-time correction at the fetch stage), 1-hour cadence over the 2023-01-01 to 2026-01-01 window:

\begin{databox}
\begin{tabular}{llll}
\toprule
\textbf{Body} & \textbf{Horizons id} & \textbf{Observer code} & \textbf{Use} \\
\midrule
Earth     & 399 & \texttt{@10}     & Earth-Sat range \\
Jupiter   & 599 & \texttt{@10}     & shadow geometry \\
Saturn    & 699 & \texttt{@10}     & shadow geometry \\
Io        & 501 & \texttt{500@599} & jovicentric satellite \\
Europa    & 502 & \texttt{500@599} & jovicentric satellite \\
Ganymede  & 503 & \texttt{500@599} & jovicentric satellite \\
Callisto  & 504 & \texttt{500@599} & jovicentric satellite \\
Rhea      & 605 & \texttt{500@699} & saturnicentric satellite \\
Titan     & 606 & \texttt{500@699} & saturnicentric satellite \\
\bottomrule
\end{tabular}
\end{databox}

Underlying ephemeris kernels: DE441 (planets and Moon) plus JUP365 (Galileans) and SAT441 (Saturn moons). Documented in Folkner et al. 2014 (DE430/DE431) and Park et al. 2021 (DE440/DE441).

## A.2 Eclipse detection geometry

Pure Sun-Parent-Satellite geometry. Earth never enters this calculation. For each hourly sample:

- $\vec{r}_P$ = Sun-Parent vector (parent position from Sun barycenter)
- $\vec{r}_S$ = Parent-Satellite vector (satellite position relative to parent)
- $\hat{u}_{PS} = \vec{r}_P / |\vec{r}_P|$ (Sun-toward-Parent unit vector)

The satellite's depth behind the parent and perpendicular distance from the umbra axis are:

$$b = -\hat{u}_{PS} \cdot \vec{r}_S \qquad \rho = |\vec{r}_S - (\hat{u}_{PS}\cdot\vec{r}_S)\hat{u}_{PS}|$$

The umbra cone radius at depth $b$ is:

$$r_\text{umbra}(b) = R_\text{parent} - b \cdot \frac{R_\odot - R_\text{parent}}{|\vec{r}_P|}$$

Ingress is the first hourly index where $b > 0$ and $\rho < r_\text{umbra}$. The exact ingress instant is then refined by `scipy.optimize.brentq` on the signed-shadow function $f(t) = r_\text{umbra}(t) - \rho(t)$ across that hourly bracket.

## A.3 Rømer pipeline

\begin{enumerate}[leftmargin=2em]
\item Linear fit on event index versus emission time (in seconds): $t_s(n) = T_0 + P\cdot n$. Subtract.
\item Order-2 polynomial detrend on the residual and on $R_\text{km}$, both versus days from first event. Subtract from each.
\item Linear regression of detrended residual versus detrended range: slope $b$, intercept $a$.
\item Recover $c$ via:
  \begin{itemize}
    \item Apparent-time input (Rømer 1676, synthetic): $c = 1/b$.
    \item Emission-time input (modern JPL): $c_\text{implied} = 1/(1/c_\text{true} + b)$.
  \end{itemize}
\end{enumerate}

## A.4 Two-component Earth-anchored fit

Least-squares fit of the detrended residual to:

$$\text{resid}(t) = C_0 + A_y \sin(\omega_y t) + B_y \cos(\omega_y t) + A_s \sin(\omega_s t) + B_s \cos(\omega_s t)$$

with $\omega_y = 2\pi / 365.256\text{ d}^{-1}$ and $\omega_s = 2\pi / 398.884\text{ d}^{-1}$, both fixed. Reported quantities:

- $R_y = \sqrt{A_y^2 + B_y^2}$, $R_s = \sqrt{A_s^2 + B_s^2}$
- $\eta = 1 - \sigma_\text{after}^2 / \sigma_\text{before}^2$ (variance reduction)

## A.5 Reproducibility

All scripts, notebooks, intermediate pickles, and CSVs are in the companion git repository: \url{https://github.com/AlanSpaceAudits/romer_c}. Notebook 04 (`04_Synthetic_vs_Real_Romer.ipynb`) is fully self-contained and pulls its own Horizons data on first run. The companion Obsidian vault (objections raised and answered, attempts log, primary-source extracts) is published at \url{https://publish.obsidian.md/spaceaudits/Null_Hypothesis/Earth_Anchored_Signals/00_Index}.

# Appendix B: Sources cited

\begin{itemize}[leftmargin=2em]
\item Cassini, G. D., 1693. \textit{Les hypothèses et les tables des satellites de Jupiter, réformées sur de nouvelles observations}. \textit{Hist. Acad. Roy. Sci. Mém.} t. 8, pp. 317--392 (volume printed 1730); cross-moon objection at p. 391. The first published statement of the objection oral at the Académie 28 November / 5 December 1676. Gallica BnF \url{https://gallica.bnf.fr/ark:/12148/bpt6k1510925k/f53.image}.
\item Cohen, I. B., 1944. \textit{Roemer and the First Determination of the Velocity of Light}. \textit{Isis} 31:327. Used as the immediate source for the Halley 1694 quote (paper p. 35) and the cross-moon withdrawal record.
\item Halley, E., 1694. \textit{Phil. Trans.} \textbf{18}, 237--256. Republication of Cassini's tables with the cross-moon objection paragraph (also preserved verbatim in Cohen 1944 p. 35) and per-moon expected-inequality figures.
\item Bobis, L. \& Lequeux, J., 2008. \textit{Cassini, Rømer and the velocity of light}. \textit{Journal of Astronomical History and Heritage} 11:97. Modern review of the primary record; \url{https://articles.adsabs.harvard.edu/pdf/2008JAHH...11...97B}.
\item Bradley, J., 1729. \textit{A Letter to Edmund Halley containing an Account of a new discovered Motion of the Fix'd Stars}. \textit{Phil. Trans.} \textbf{35}, 637. Stellar aberration $\kappa = 20.25''$, the value Delambre's Io fit was reported to recover.
\item Laplace, P.-S., 1805. \textit{Mécanique Céleste}, Tome IV, Seconde Partie, Livre VIII, Chapter X, p. 135. Verified against archive.org \texttt{CHEPFL\_LIPR\_AXB42\_4} (EPFL Library copy).
\item Bowditch, N., 1839. English translation with commentary of Laplace's Book VIII, Vol. IV.
\item Aksnes, K., 2010. \textit{IAU Symposium 269}, 42--48. Cross-method $dn_1/dt$ disagreement and modern restatement of the Laplace resonance.
\item Aksnes, K. \& Franklin, F. A., 2010. \textit{Icarus} 208, 177. Resonant perturbation errors in Galilean ephemerides; cited in paraphrase. Local copy not held; paraphrased from publicly available abstract.
\item Lainey, V. et al., 2009. \textit{Nature} 459, 957. Strong tidal dissipation in Io and Jupiter. Local copy not held; per-moon migration values paraphrased from publicly available abstract.
\item Folkner, W. M. et al., 2014. JPL IPN Progress Report 42-196. DE430/DE431.
\item Park, R. S. et al., 2021. \textit{AJ} 161:105. DE440/DE441.
\item NASA / JPL Solar System Dynamics, \textit{Horizons System}. Web interface: \url{https://ssd.jpl.nasa.gov/horizons/}. API documentation: \url{https://ssd-api.jpl.nasa.gov/doc/horizons.html}. Telnet / API host used by the pipeline via the \texttt{astroquery.jplhorizons} Python wrapper (\url{https://astroquery.readthedocs.io/en/latest/jplhorizons/jplhorizons.html}). Underlying ephemeris kernels: DE441 (planets and Moon), JUP365 (Galileans), SAT441 (Saturn satellites). All eclipse times and Earth-Sat ranges in this report are derived from this source.
\item Shea, J. H., 1998. \textit{Am. J. Phys.} 66, 561. Modern reconstruction of Rømer's method.
\item Higgitt, R., 2021. \textit{Encyclopedia of the History of Science}: Longitude.
\item OASI \& Hampshire Astronomical Group, 2014. \textit{Rømer Revisited}.
\item SpaceAudits / Aether Cosmology Research Group, 2026. Companion code repository: \url{https://github.com/AlanSpaceAudits/romer_c}. Scripts, notebooks, intermediate pickles, CSVs, and figure generators backing every result in this document.
\item SpaceAudits / Aether Cosmology Research Group, 2026. Companion vault notes: \url{https://publish.obsidian.md/spaceaudits/Null_Hypothesis/Earth_Anchored_Signals/00_Index}. Objections raised and answered, attempts log, primary-source extracts (Cassini, Halley, Laplace, Delambre, Aksnes \& Franklin), and the full chain of reasoning.
\end{itemize}
