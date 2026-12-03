# Blocked N-Queens me A* Search

Zgjidhës për problemin **Blocked N-Queens**: vendosen N mbretëresha në tabelë NxN pa u kërcënuar mes tyre, ku disa qeliza janë të bllokuara. Algoritmi është **A\*** (`f(n) = g(n) + h(n)`) me `heapq`.

Skedari kryesor: `blocked_queens_astar.py`.

## Modeli i problemit

| Element | Përkufizimi |
|---|---|
| Gjendja | tuple me kolonat e mbretëreshave të vendosura rresht pas rreshti |
| Veprimi | vendos mbretëreshën e rreshtit tjetër në një kolonë të sigurt |
| Kostoja `g(n)` | numri i mbretëreshave të vendosura (kosto 1 për veprim) |
| Qëllimi | të gjitha N rreshtat të plotësuar |
| Qelizat e bllokuara | nuk lejojnë vendosje mbretëreshe. Me `--block-lines` ato ndërpresin edhe vijat e sulmit (kolona/diagonale) |

Në barazim të `f`, A* zgjedh gjendjen më të thellë (`-g` në heap). Pa këtë, `f` është konstante për heuristikat me kosto uniforme dhe kërkimi do të sillej si BFS.

**Shënim:** sipas benchmark-ut, qelizat e bllokuara ndalojnë vendosjen e mbretëreshës (parazgjedhja). `--block-lines` është variant shtesë, jo pjesë e detyrës.

## Përdorimi

```bash
python blocked_queens_astar.py -n 8 -b "[1,1,2,4]" --heuristic h2 --all   # rreshtat/kolonat numërohen nga 1
python blocked_queens_astar.py -n 8 --block-lines
python blocked_queens_astar.py --asp example_instance.lp --all   # instancë në formatin e benchmark-ut
python blocked_queens_astar.py --compare            # tabela krahasuese
python blocked_queens_astar.py --check-admissible   # kontroll empirik h <= h*
```

### Formati i benchmark-ut (ASP-competition)

Me `--asp` programi lexon instancat në formatin zyrtar: `num(1). ... num(N).` për madhësinë dhe `block(i,j).` për qelizat e bllokuara (numërohen nga 1). Zgjidhja shtypet edhe si atome `queen(i,j).`. Për shembullin e faqes (`example_instance.lp`) programi jep `queen(1,3). queen(2,1). queen(3,4). queen(4,2).`, që përputhet me zgjidhjen e dhënë në benchmark.

## Tri heuristikat

Të gjitha vlerësojnë koston e mbetur nga gjendja `s` (me `row = len(s)`).

- **h1: rreshtat e mbetur.** `h1(s) = N - row`.
- **h2: forward checking.** `h2(s) = N - row`, por `∞` nëse ndonjë rresht i mbetur nuk ka asnjë kolonë të lirë dhe të sigurt. Pra h2 priret gjendjet e vdekura.
- **h3: mungesa e kolonave të lira.** `h3(s) = (N - row) + Σ 1/k_r`, ku `k_r` është numri i kolonave të lira të rreshtit `r`, dhe `∞` nëse `k_r = 0`. Favorizon gjendjet ku rreshtat kanë më shumë liri.

## Heuristika admissible

Një heuristikë është admissible nëse `h(s) ≤ h*(s)` për çdo gjendje, ku `h*(s)` është kostoja reale e mbetur deri te qëllimi.

Me modelin e kostos më sipër, çdo rrugë nga `s` te qëllimi vendos saktësisht `N - row` mbretëresha, ndaj `h*(s) = N - row` nëse `s` mund të plotësohet dhe `h*(s) = ∞` përndryshe.

- **h1 është admissible:** `h1(s) = N - row ≤ h*(s)` në të dyja rastet.
- **h2 është admissible:** kthen `N - row` kur gjendja mund të plotësohet, dhe `∞` vetëm kur një rresht nuk ka kolonë të lirë, që do të thotë se gjendja realisht nuk ka zgjidhje (`h* = ∞`). Nuk mbivlerëson kurrë. Gjithashtu `h2 ≥ h1`, pra h2 është më e informuar.
- **h3 nuk është admissible:** shuma `Σ 1/k_r` e shton vlerën mbi `N - row`, ndaj mbivlerëson koston.

**Propozimi: h2.** Është admissible dhe zgjeron më pak nyje në eksperimente. Megjithatë, në këto madhësi h1 është më e shpejtë në kohë, sepse h2 kushton më shumë për çdo nyje.

## Rezultate eksperimentale

Të gjeneruara me `--compare` (qelizat e bllokuara zgjidhen rastësisht me seed 42). Numrat e zgjidhjeve përputhen me ato të njohura (92 për 8x8, 724 për 10x10 pa bllokime).

| N | bllokuara | mënyra | heuristika | nyje të zgjeruara | zgjidhje |
|---|---|---|---|---|---|
| 8 | 0 | e para | h1 | 113 | 1 |
| 8 | 0 | e para | h2 | 53 | 1 |
| 8 | 0 | e para | h3 | 230 | 1 |
| 8 | 0 | të gjitha | h1 | 1965 | 92 |
| 8 | 0 | të gjitha | h2 | 1073 | 92 |
| 8 | 0 | të gjitha | h3 | 1073 | 92 |
| 10 | 0 | e para | h1 | 102 | 1 |
| 10 | 0 | e para | h2 | 53 | 1 |
| 10 | 0 | e para | h3 | 1387 | 1 |
| 10 | 10 | e para | h2 | 39 | 1 |
| 10 | 10 | e para | h3 | 431 | 1 |
| 10 | 10 | të gjitha | h1 | 15263 | 193 |
| 10 | 10 | të gjitha | h2 | 6556 | 193 |

Të dhënat e plota prodhohen nga `--compare`.

**Vëzhgime:**

1. **h2 zgjeron rreth gjysmën e nyjeve të h1** (p.sh. 1073 kundrejt 1965 për 8x8, të gjitha zgjidhjet), sepse pret herët degët pa zgjidhje.
2. **h3 është më e keqe për zgjidhjen e parë** (p.sh. 1387 kundrejt 53 për 10x10): mbivlerësimi e shtyn kërkimin drejt gjendjeve që duken "të lira" por jo domosdoshmërisht drejt qëllimit.
3. **Kur kërkohen të gjitha zgjidhjet**, h2 dhe h3 zgjerojnë të njëjtat nyje, sepse kërkimi duhet të shteroj hapësirën e gjendjeve të pa-prera.
4. Meqë të gjitha zgjidhjet kanë të njëjtën kosto N, heuristika jo-admissible nuk e prish optimalitetin këtu, vetëm efikasitetin.

Kontrolli `--check-admissible` krahason çdo heuristikë me `h*` mbi të gjitha gjendjet e arritshme për N=6: h1 dhe h2 kanë 0 shkelje, h3 ka 21 (pa bllokime) dhe 11 (me 4 qeliza të bllokuara).
