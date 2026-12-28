"""Render both proof files. Send stdout to modules.tex in a build directory."""
from pathlib import Path
import re
src=Path(__file__).resolve().parents[1]/'extra'
files={n:(src/(n+'.lean')).read_text(encoding='utf-8').splitlines() for n in ['Witness','Threshold']}
printed={n:[] for n in files}
def block(n,first,last,fs,lead):
    print(r'\begingroup\linespread{1.0}\fontsize{'+fs+'pt}{'+lead+r'pt}\selectfont')
    print(r'\begin{verbatim}')
    for k in range(first,last+1):
        s=files[n][k-1]
        if n=='Witness' and 16<=k<=19:
            a,b,c,d=s.split(', ')
            s=f'{a}, {b},\n  {c}, {d}'
        if n=='Witness' and k in (86,87):
            s=s.replace(') (h',')\n      (h',1)
        printed[n].append(s)
        print(s)
    print(r'\end{verbatim}')
    print(r'\endgroup')
print(r'''\clearpage
\section{The two new Lean modules in full}\label{app:modules}
\subsection{Witness.lean \enspace\textbar\enspace The four samples and the recurrence}
The listings preserve all tokens, including the original revision tags. A few long lines are wrapped for print. The files in \ttf{extra/} import the standard library and the certificate built from \ttf{code/run/proofs}. In the four records, \ttf{negFirst} stores the negative of the first signed center. Adding it to \ttf{second} therefore gives the positive difference used in Appendix~\ref{app:four}.''')
block('Witness',1,39,'9.7','11.9')
print(r'''\clearpage
\subsection{Witness.lean \enspace\textbar\enspace Integer bounds and collisions}
The lower comparison is weak and the upper one is strict. A value on the next integer boundary would give a different floor. The kernel evaluates the four concrete comparisons before the finite scan over precisions.''')
block('Witness',41,74,'9.3','12.9')
print(r'''\head{Reading the scan}
The expression \ttf{List.range 42} enumerates 0 through 41. The disjunction in \ttf{cover} asks whether at least one pair collides at each precision. The lists returned by \ttf{exceptions} record the precisions at which each pair separates.''')
print(r'''\clearpage
\subsection{Witness.lean \enspace\textbar\enspace Why a decoder cannot exist below 42}
If a decoder is correct on all four samples, equality of the readings of a colliding pair forces equality of two distinct indices. The two cases below correspond to the two possible pairs.''')
block('Witness',76,96,'9.6','12.0')
print(r'''\subsection{Threshold.lean \enspace\textbar\enspace The first matching index}
The decoder scans closed integer ranges in order. The certificate establishes uniqueness on the actual table. An unused reading returns zero.''')
block('Threshold',1,13,'9.6','12.0')
print(r'''\clearpage
\subsection{Threshold.lean \enspace\textbar\enspace Decoding and the first precision}
The proof of \ttf{decode_eq} proceeds by induction on the list. The proof of \ttf{first42} then constructs a decoder from the certificate and excludes each smaller precision using \ttf{noDecoder}.''')
block('Threshold',15,59,'9.5','11.5')
print(r'''\noindent\small The reported dependencies of \ttf{decode_eq} are limited to \ttf{propext}. Both \ttf{first42} and \ttf{noDecoder} use \ttf{propext} and \ttf{Quot.sound}. Lean reports no axioms for the other six theorems.\normalsize''')
for n in files:
    assert '\n'.join(printed[n]).split()=='\n'.join(files[n]).split()
