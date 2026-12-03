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

Tabela e plotë për çdo algoritëm: `results/RESULTS.md`.

* **Score i vet** = −HV i 20 pikave më të mira vetëm nga zgjidhjet që i gjeti ai algoritëm (për krahasim mes algoritmeve).
* **Score kumulativ** = −HV i arkivit të përbashkët (të gjithë algoritmet deri në atë hap); nuk përkeqësohet kurrë.

### Final

| Instanca | n | Faza 1 (HC→NE) | Faza 2 (+ITLS) | Maksimumi teorik (−n²) |
|---|---:|---:|---:|---:|
| easy (small-graph) | 1357 | −1 818 799 | **−1 821 669** | −1 841 449 |
| medium (medium-graph) | 1399 | −1 619 377 | **−1 622 806** | −1 957 201 |
| hard (large-graph) | 2426 | −5 059 986 | **−5 197 288** | −5 885 476 |

Score-t janë rillogaritur nga JSON-at me `verify.py`.

### Nga cili algoritëm vjen rezultati i Fazës 1

Finalja nuk vjen nga një algoritëm i vetëm: janë 20 pika (width, t), secila nga algoritmi që e gjeti më të mirën.

* **easy**: pika kryesore **(19, 0)** (width i tërë grafit, sipërfaqja më e madhe) → **Neuro-evolution**;
  18 pikat e ndërmjetme (1, 1351) … (18, 1034) → **EA**; (0, 1356) → greedy fillestar.
* **medium**: pika kryesore **(266, 0)** → **Neuro-evolution** (width i grafit ra nga ~285 në 266, prandaj NE dha kërcimin më të madh, +8 000);
  7 pikat e para (11–87) → **VNS**, nga një pikë → **SA** dhe **HC**; 10 pika të tjera janë nga arkivat e algoritmeve,
  por jashtë top-20 të ruajtura në summary, kështu që burimi i saktë nuk dihet.
* **hard**: 19 pika → **EA** (renditje ku width bie shpejt me rritjen e t, p.sh. (354, 998), (478, 71));
  pika (499, 0) → e gjetën të gjithë që nga greedy; askush nuk e uli width-in e tërë grafit.

**Përfundimi:** Neuro-evolution ishte më i miri për pikën kryesore (width i tërë grafit),
EA për trade-off-et (pikat me t të ndryshme); kombinimi i tyre jep score-in final.
Në hard neuro-evolution nuk përmirësoi (σ e ES-së ra në 0 pas pak gjeneratave).

## Faza 2: Iterated Targeted Local Search (`improve.py`)

```
python improve.py easy --minutes 15
python improve.py medium --minutes 20
python improve.py hard --minutes 30
```
Nis nga `results/<instanca>_submission.json` dhe e mbishkruan vetëm kur score-i përmirësohet.

**Ideja:** score-i është sipërfaqja nën 20 pika (width, t). Faza 1 optimizonte kryesisht pikën me t = 0.
Këtu **secila pikë optimizohet veçmas**: për një width target w minimizohet
`t_w = 1 + (pozita e fundit ku degree > w)`, pra pragu më i vogël ku ajo renditje e arrin width-in w.
Lëvizjet: nyja që e shkel targetin nxirret nga torso-ja dhe futet më herët (në head), shift dhe swap random.
Në çdo raund: 4 width nga 20 pikat e zgjedhura + 2 width random + një slot për pikën t = 0.

**Përshpejtimi:** vlerësim inkremental. Një lëvizje që ndryshon vetëm pozitat ≥ i nuk e ndryshon eliminimin para i,
prandaj fillohet nga një checkpoint i ruajtur (çdo 48 hapa) e jo nga hapi 0.

**Analiza e kufijve (pse fitimet ishin aty ku ishin):**
* **hard** përmban një **klikë me 500 nyje** dhe ka degeneracy 499, prandaj width 499 në t = 0 është **optimal**.
  Gjithë fitimi (+137 302) erdhi nga pikat e ndërmjetme, p.sh. width 354 nga t = 998 në t = 302, width 311 nga t ≈ 1600 në 559.
* **easy**: width 19 në t = 0 (kufiri i poshtëm MMD+ është 5). +2 870, kryesisht pika (18, 597) dhe t më të vogla për width 2–17.
* **medium**: klika më e madhe ka vetëm 26 nyje, por grafi është i dendur. Width 266 në t = 0 nuk u ul as nga min-fill,
  as nga ITLS. +3 429 erdhi nga pikat (253, 978) dhe (257, 931).
