\thispagestyle{empty}
\vspace*{0.4cm}

\begin{center}
{\color{spaceaccent}\rule{\textwidth}{2pt}}\\[0.3em]
{\color{rulecolor}\rule{\textwidth}{0.6pt}}\\[0.8cm]

\includegraphics[width=0.30\textwidth]{spaceaudits_logo.png}\\[0.6cm]

{\huge\bfseries\color{spaceblue}
Libration amplitude:\\[0.2em]
per-event or cumulative?\par}

\vspace{0.4cm}
{\large\itshape\color{spacegrey}
Aksnes \& Franklin 2010, clarified\par}

\vspace{0.5cm}
{\color{rulecolor}\rule{0.5\textwidth}{0.4pt}}\\[0.4cm]

\begin{tabular}{rl}
\textcolor{spacegrey}{\textbf{Released by}} & SpaceAudits.NET / Aether Cosmology Research Group\\[0.2em]
\textcolor{spacegrey}{\textbf{Context}} & Round 2 Discord objection (libration leakage)\\[0.2em]
\textcolor{spacegrey}{\textbf{Date}} & 11 May 2026\\
\end{tabular}
\end{center}

\vspace{0.8cm}

# The question

A challenger argues that the per-event libration residuals reported by Aksnes & Franklin 2010 are small (single digits of seconds), but that **cumulatively, over the observation period, the libration adds up to hundreds of seconds** and is therefore what we are extracting at 100–700 s amplitude in the Galilean eclipse residual. The framing is: "the integrated residual chart has ~200 s residuals; that is the libration."

The answer comes in three parts.

\begin{keyclaim}
The Aksnes \& Franklin amplitudes are \textbf{per-event bounded oscillation amplitudes}, not cumulative drifts. Libration is by definition a bounded angular oscillation; it cannot accumulate to 100x its own peak deviation. The modern JPL libration residual is approximately \textbf{1 second peak-to-peak}, not 200 seconds.
\end{keyclaim}

# 1. The actual numbers, by ephemeris generation

The earlier draft of the refutation cited a single figure of "4.6 s for Io" as if it were the modern JPL libration residual. That was sloppy. Aksnes & Franklin 2010 (*Icarus* 208, 177) report different residual amplitudes for **three different ephemeris generations**, and the figure for the modern JPL ephemeris is smaller, not larger.

\begin{databox}
\centering
\begin{tabular}{lll}
\toprule
\textbf{Ephemeris} & \textbf{Year} & \textbf{Resonance-period residual} \\
\midrule
E5 (Lieske) & 1977 & 4.6 to 15.0 s \\
L1 (Lieske) & 1998 & 1.2 to 3.7 s \\
\textbf{JUP230 (JPL)} & \textbf{modern} & \textbf{about 1.1 s (Europa), smaller for Io and Ganymede} \\
\bottomrule
\end{tabular}
\end{databox}

Successive ephemeris improvements drop the residual by an order of magnitude each generation. The current JPL ephemerides (the ones our analysis uses, JUP365 + SAT441) are even newer than JUP230 and are expected to be smaller still.

Compared to our extraction at the Earth-frame periods (365.256 + 398.884 d), peak-to-peak amplitudes are 104 s for Io, 450 s for Europa, 675 s for Ganymede. So the comparison, properly stated, is:

\begin{databox}
\centering
\begin{tabular}{lll}
\toprule
 & \textbf{Modern JPL libration residual} & \textbf{Our Earth-frame extraction} \\
 & \textbf{(Aksnes \& Franklin 2010, JUP230)} & \textbf{(JUP365, our pipeline)} \\
\midrule
Io       & smaller than 1.1 s & 104 s peak-to-peak \\
Europa   & about 1.1 s        & 450 s peak-to-peak \\
Ganymede & smaller than 1.1 s & 675 s peak-to-peak \\
\bottomrule
\end{tabular}
\end{databox}

Ratio: order-of-magnitude separations of approximately 100x for Io, 400x for Europa, 600x for Ganymede. Two orders of magnitude. Not borderline.

# 2. Libration does not accumulate. Bounded means bounded.

The Laplace libration is the resonance angle

$$\varphi \;=\; \lambda_\text{Io} \;-\; 3\,\lambda_\text{Europa} \;+\; 2\,\lambda_\text{Ganymede}$$

which oscillates around its equilibrium value with a small amplitude. Laplace's theorem fixes the equilibrium at $\varphi = \pi$ exactly. The libration is the residual oscillation around that equilibrium.

An eclipse-time deviation produced by libration is

$$\Delta t_\text{libration}(n) \;=\; A \cos(\omega_\text{lib}\, t_n + \phi_0)$$

where $A$ is the libration amplitude in eclipse-time units, $\omega_\text{lib} = 2\pi / 437.659$ d$^{-1}$ is the libration angular frequency, and $n$ indexes successive eclipses. This function is **periodic and bounded**. Across any window containing many cycles, the maximum minus minimum of $\Delta t_\text{libration}$ is $2 A$. Not $2 A \times \sqrt{N}$. Not $2 A \times N$. Exactly $2 A$.

\begin{keyclaim}
Libration is a periodic oscillation in the resonance angle. It returns to its starting value every 437 days. Its peak-to-peak amplitude in any window is at most twice its instantaneous amplitude. There is no operation on a bounded periodic function that turns a 1 second amplitude into a 200 second peak-to-peak excursion.
\end{keyclaim}

For the libration to produce 100–700 s peak-to-peak structure in the eclipse residual, the underlying libration amplitude itself would have to be 50 to 350 s per event. Aksnes & Franklin's JUP230 measurement directly bounds this from above at about 1.1 s for Europa. The factor between the bound and the required amplitude is **at least 50 to 350x**.

The "cumulative is 200 s" framing applies to **secular drifts** (terms that grow linearly with time, such as a wrong mean motion), not to **bounded periodic perturbations** (which is what libration is). Aksnes & Franklin's *Icarus* abstract explicitly states the residual is at the resonance period; that fixes it as an oscillation, not a drift.

# 3. The period mismatch is also fatal

Even setting amplitude aside, the periods do not match.

\begin{databox}
\centering
\begin{tabular}{lr}
\toprule
\textbf{Signal} & \textbf{Period (d)} \\
\midrule
Laplace libration theoretical period (1805 theorem) & 437.659 \\
Aksnes \& Franklin observed residual peak (2010) & approximately 474 (1.3 yr) \\
\midrule
\textbf{Our Earth-frame extraction component 1} & \textbf{365.256} (Earth tropical year) \\
\textbf{Our Earth-frame extraction component 2} & \textbf{398.884} (Sun-Earth-Jupiter synodic) \\
\bottomrule
\end{tabular}
\end{databox}

Our 365.256 d component sits 16 percent below the libration period in frequency. Our 398.884 d component sits 9 percent below. At a 275 yr baseline (which is what the v2 release demonstrates), Lomb-Scargle resolves both Earth-frame periods cleanly from the libration period; they are not the same line.

For libration leakage to explain the Earth-frame signal:

\begin{enumerate}[label=\textbf{(\arabic*)},leftmargin=2em]
\item The libration amplitude would have to be 50 to 350x larger than Aksnes \& Franklin measured.
\item The libration period would have to coincide with 365.256 d (Earth's tropical year) and 398.884 d (Sun-Earth-Jupiter synodic) within 0.001 percent. Neither is a frequency internal to the Sun-Jupiter-Io system.
\item The same leakage would have to also produce the same Earth-frame structure in the Saturn-system extraction (Rhea and Titan), under an independently fitted ephemeris with no Galilean overlap.
\end{enumerate}

\begin{rulingbox}
There is no single libration physics that can simultaneously be one order of magnitude larger than its own peer-reviewed measurement, sit at two Earth-frame periods rather than at its own theoretical period, and appear in the independently fitted Saturn ephemeris. The libration leakage hypothesis fails on all three counts.
\end{rulingbox}

# Bottom line

- Modern JPL libration residual: approximately **1 second**, per Aksnes \& Franklin 2010, JUP230.
- Earth-frame residual we extract: **100 to 700 seconds** peak-to-peak.
- Libration is **bounded periodic**, not cumulative. It does not grow with the observation window.
- Periods do not match. **437 d** is not **365** or **399** d.

What the "cumulative is 200 s" framing was conflating: a periodic bounded oscillation with a secular drift. They are different mathematical objects with different scaling laws. The libration is the former. Our extracted signal is at periods the libration does not produce, at amplitudes the libration does not reach.

\vspace{0.4cm}

\hrule

\vspace{0.4cm}

\textit{Companion repository:} \url{https://github.com/AlanSpaceAudits/romer_c}\\
\textit{Companion vault notes:} \url{https://publish.obsidian.md/spaceaudits/Null_Hypothesis/Earth_Anchored_Signals/00_Index}\\
\textit{Source paraphrased from:} Aksnes, K. \& Franklin, F. A., 2010. \textit{Icarus} 208, 177. Local note: \texttt{Sources/2010\_Aksnes\_Franklin\_Resonant\_Perturbation\_Errors.md}.
