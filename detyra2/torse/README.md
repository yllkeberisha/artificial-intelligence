# SpOC-3 Torso Decompositions – Metaheuristika (Local Search → Neuro-evolution)

Problemi: https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About
Të dhënat zyrtare: `easy.gr` (small-graph, n=1357), `medium.gr` (medium-graph, n=1399),
`hard.gr` (large-graph, n=2426) nga https://github.com/esa/SpOC3

## Si ekzekutohet

```
python run_torso.py easy
python run_torso.py medium
python run_torso.py hard
python verify.py results/easy_submission.json easy.gr     # kontroll i pavarur i score-it
```
Vetëm Python 3.10+ (pa numpy/pygmo). `--scale 0.2` për ekzekutim më të shpejtë, `--seed N` për seed tjetër.
Rezultatet: `results/<instanca>_submission.json` (gati për dorëzim në ESA),
`results/<instanca>_summary.json` (score për çdo algoritëm) dhe `results/<instanca>_log.txt`.

## Modeli i problemit

* **Zgjidhja**: `x = [p_1, ..., p_n, t]`, pra një permutacion i nyjeve plus pragu `t`.
* **Eliminimi**: nyjet skanohen sipas renditjes; fqinjtë "pasardhës" të secilës nyje bëhen klikë (fill-in edges).
  `deg[i]` = out-degree i hapit i.
* **Objektivat** (minimizohen të dyja): `width = max(deg[t:])` dhe `t`. Torso = n−t nyjet e fundit.
  Kufiri: asnjë hap nuk guxon të ketë degree > 500 (përndryshe zgjidhja nuk vlen).
* **Score i garës** = −hypervolume i deri në 20 pikave (width, t) me pikë reference (n, n).
  Sa më negativ, aq më mirë. Maksimumi teorik është −n² (p.sh. −1 841 449 për easy).

### Funksioni evaluues (çka është "score" i një zgjidhjeje)
Me një kalim të vetëm mbi permutacionin nxjerrim `deg[i]` për çdo hap, prandaj **të gjitha vlerat e t
vlerësohen njëherësh**: `width(t) = max(deg[t:])`. Një permutacion jep një "shkallë" të tërë pikash Pareto.
Fitness-i i një permutacioni (maksimizohet, leksikografik):
1. HV i shkallës së vet,
2. −(sa hapa e arrijnë width-in maksimal) për të dalë nga platotë,
3. −Σdeg² (preferon renditje më të "buta").

Të gjitha pikat e vlerësuara shkojnë në një **arkiv Pareto** (për çdo width ruhet t-ja më e vogël).
Në fund zgjidhen **20 pikat optimale** me programim dinamik (Hypervolume Subset Selection, ekzakt në 2D).

## Zinxhiri i algoritmeve (secili ndërton mbi të mëparshmin)

| # | Algoritmi | Ideja |
|---|-----------|-------|
| 0 | Zgjidhja iniciale | Permutacion random vs. greedy **min-degree** / min-fill (eliminon nyjen me më pak fqinjë) |
| 1 | **Hill Climbing** | Operatorët: swap, **shift random** (nxirret një nyje dhe futet në pozitë random), bottleneck-shift (lëviz nyjen që shkakton width-in max), reverse i një blloku. Pranon edhe lëvizje të barabarta (ecje në plato) |
| 2 | **Simulated Annealing** | Nis nga HC; pranon edhe përkeqësime me prob. e^(Δ/T), T ftohet gjeometrikisht |
| 3 | **GRASP** | Ndërtim greedy i randomizuar (RCL mbi shkallët e degree + tie-break me fill-in) + local search i shkurtër |
| 4 | **VNS** | Shaking me k shift-e random (k=1..6), pastaj descent; nëse përmirësohet, k=1 |
| 5 | **Kombinimi** | Bashkimi i arkivave HC+SA+GRASP+VNS, pikat më të mira nga renditje të ndryshme |
| 6 | **Evolutionary Algorithm** | Popullatë e mbjellë me zgjidhjet e mëparshme; Order Crossover (OX) + position-crossover; mutacion me operatorët e HC; elitizëm |
| 7 | **Neuro-evolution** | Një **rrjet neural (MLP 7→8→1, tanh)** vendos cilën nyje ta eliminojë në çdo hap (features: degree aktual, diferenca nga min-degree, degree origjinal, raporti i fqinjëve të eliminuar, fill-in, progresi). Peshat e rrjetit evoluohen me Evolution Strategy (mesatare e μ më të mirëve, σ adaptive). Rrjeti vetëm "kalon" (forward pass), nuk trajnohet me gradient |
| 8 | **Finalja** | Unioni i të gjitha arkivave → 20 vektorë optimalë → JSON |

## Rezultatet

Shih tabelën në `results/RESULTS.md` (krijohet pas ekzekutimit).
