# Detyra 3: Teoria e lojërave – MiniMax dhe Alpha-Beta Pruning në shah

Implementimi i algoritmit MiniMax dhe i optimizimit Alpha-Beta për analizën e një pozite fundore në shah, gjetjen e lëvizjes optimale për të dy lojtarët dhe krahasimin e performancës në thellësi të ndryshme të kërkimit.

## Pozita fillestare

```
FEN: 8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1

8 . . . . . . . .
7 . . . . . p k .
6 . . . . . . p .
5 . . . q . . . .
4 . . . P . . . .
3 . . . . . Q . .
2 . . . . . P K .
1 . . . . . . . .
  a b c d e f g h
```

- **E Bardha:** Mbreti g2, Dama f3, pionët d4 dhe f2
- **E Zeza:** Mbreti g7, Dama d5, pionët f7 dhe g6

Pozita analizohet në dy skenarë: **e Bardha në lëvizje** (`w`) dhe **e Zeza në lëvizje** (`b`, i njëjti FEN me fushën e radhës së ndryshuar).

## Struktura

| Skedari | Përmbajtja |
| --- | --- |
| `chess_minimax.py` | Funksioni i vlerësimit, MiniMax, Alpha-Beta, matja dhe gjenerimi i rezultateve |
| `requirements.txt` | Varësitë (`chess`, `matplotlib`) |
| `results/RESULTS.md` | Tabelat me rezultatet e matura |
| `results/results.json` | Rezultatet e papërpunuara |
| `results/nodes.png`, `results/time.png` | Grafikët e krahasimit |
| `visualize.py`, `demo_template.html` | Gjenerimi i faqes interaktive nga `results.json` |
| `results/demo.html` | Faqja interaktive (hapet direkt në shfletues) |
| `results/demo-*.png` | Pamjet nga faqja interaktive |

## Ekzekutimi

```bash
cd detyra3
pip install -r requirements.txt
python chess_minimax.py                  # të dy skenarët, thellësitë 1..4, të dy algoritmet
python chess_minimax.py --max-depth 3    # më shpejt
python chess_minimax.py --side b --depth 4 --algo alphabeta
python visualize.py --open               # krijon dhe hap faqen interaktive
```

Benchmark-u i plotë zgjat rreth 2 minuta, pothuajse e gjithë koha shkon te MiniMax në thellësinë 4.

## Algoritmet

### MiniMax

Pema e lojës eksplorohet plotësisht deri në thellësinë `d`. E Bardha është lojtari **MAX**, e Zeza lojtari **MIN**. Në gjethe (thellësia 0) thirret funksioni i vlerësimit; në nyjet e brendshme MAX zgjedh vlerën më të madhe dhe MIN më të voglën të fëmijëve. Kompleksiteti është `O(b^d)`, ku `b` është faktori i degëzimit (numri i lëvizjeve legale).

### Alpha-Beta Pruning

I njëjti kërkim, me dy kufij:

- **α**: vlera më e mirë që MAX e ka të garantuar deri tani,
- **β**: vlera më e mirë që MIN e ka të garantuar deri tani.

Kur `α ≥ β`, lëvizjet e mbetura të nyjes nuk mund ta ndryshojnë vendimin në rrënjë dhe priten (*cutoff*). Rezultati (vlera dhe lëvizja) është identik me MiniMax, por me shumë më pak nyje. Në rastin ideal kompleksiteti bie në `O(b^(d/2))`.

### Renditja e lëvizjeve

Efikasiteti i Alpha-Beta varet nga renditja: sa më herët të shqyrtohet lëvizja më e mirë, aq më shumë prerje. Lëvizjet renditen kështu:

1. promovimet,
2. kapjet sipas **MVV-LVA** (viktima më e vlefshme, sulmuesi më pak i vlefshëm),
3. lëvizjet që japin shah.

Për krahasim të drejtë, **e njëjta renditje përdoret edhe te MiniMax**. Kështu te MiniMax nuk ndryshon numri i nyjeve, dhe të dy algoritmet zgjedhin të njëjtën lëvizje edhe kur disa lëvizje kanë vlerë të barabartë.

### Variacioni kryesor (PV)

Çdo thirrje rekursive kthen `(vlera, pv)`, ku `pv` është vargu i lëvizjeve optimale nga ajo nyje. Në rrënjë fitohet variacioni kryesor i plotë, që tregon lojën e pritur kur të dy lojtarët luajnë optimalisht.

### Nyjet terminale

- **Mat**: `±(100000 − ply)`. Mati më i shpejtë vlerësohet më lart.
- **Pat, material i pamjaftueshëm, rregulli i 50 lëvizjeve, përsëritja e trefishtë**: `0`.

## Funksioni i vlerësimit

Vlerësimi jepet në **centipion** nga perspektiva e të Bardhës: `+100` do të thotë që e Bardha është një pion përpara.

| Komponenti | Përshkrimi |
| --- | --- |
| **Materiali** | P = 100, N = 320, B = 330, R = 500, Q = 900 |
| **Vendosja e figurave** | Tabela pozicionale (piece-square tables) për çdo lloj figure; mbreti përdor tabelën e lojës fundore (preferon qendrën) |
| **Pionët e lirë** | Bonus sipas rreshtit, nga 10 deri në 120 |
| **Siguria e mbretit** | Mburoja e pionëve (+12 / +6), fushat rreth mbretit të sulmuara nga kundërshtari (−10 secila), afërsia e damës kundërshtare (−4 × (7 − distanca)), shahu aktual (−25) |
| **Mobiliteti i damës** | +2 për çdo fushë që sulmon dama |

Vlerësimi statik i pozitës fillestare është **+0.40**: materiali është i barabartë dhe e Bardha ka avantazh të vogël pozicional (dama më aktive, pion d4 i lirë).

## Rezultatet

Matjet më poshtë janë marrë nga një ekzekutim i `chess_minimax.py`. Koha varet nga kompjuteri, kurse nyjet, lëvizjet dhe vlerësimet janë deterministe. Tabelat e plota janë në [results/RESULTS.md](results/RESULTS.md).

### E Bardha në lëvizje

| Thellësia | Algoritmi | Nyje | Koha (ms) | Lëvizja | Vlerësimi | PV |
|---|---|---:|---:|---|---:|---|
| 1 | MiniMax | 9 | 3.1 | Qxd5 | +10.13 | 1. Qxd5 |
| 1 | Alpha-Beta | 9 | 3.7 | Qxd5 | +10.13 | 1. Qxd5 |
| 2 | MiniMax | 214 | 59.5 | Qxd5 | +10.07 | 1. Qxd5 g5 |
| 2 | Alpha-Beta | 25 | 6.2 | Qxd5 | +10.07 | 1. Qxd5 g5 |
| 3 | MiniMax | 4,547 | 1,380.1 | Qxd5 | +10.59 | 1. Qxd5 f6 2. Qf7+ |
| 3 | Alpha-Beta | 140 | 27.0 | Qxd5 | +10.59 | 1. Qxd5 f6 2. Qf7+ |
| 4 | MiniMax | 109,986 | 30,038.3 | Qxd5 | +10.05 | 1. Qxd5 f5 2. Qe5+ Kh6 |
| 4 | Alpha-Beta | 526 | 121.6 | Qxd5 | +10.05 | 1. Qxd5 f5 2. Qe5+ Kh6 |

**Lëvizja më e mirë: `1. Qxd5`**, në të gjitha thellësitë. Dama e zezë në d5 nuk mbrohet nga asnjë figurë, kështu që e Bardha fiton damën falas dhe del rreth +10 pionë përpara. Dama e bardhë është e lidhur (pin) në diagonalen d5–g2, prandaj e Bardha ka vetëm 8 lëvizje legale dhe pema është e vogël.

### E Zeza në lëvizje

| Thellësia | Algoritmi | Nyje | Koha (ms) | Lëvizja | Vlerësimi | PV |
|---|---|---:|---:|---|---:|---|
| 1 | MiniMax | 29 | 7.5 | Qxf3+ | -10.00 | 1... Qxf3+ |
| 1 | Alpha-Beta | 29 | 7.6 | Qxf3+ | -10.00 | 1... Qxf3+ |
| 2 | MiniMax | 508 | 155.7 | Qg5+ | +0.47 | 1... Qg5+ 2. Kf1 |
| 2 | Alpha-Beta | 90 | 21.8 | Qg5+ | +0.47 | 1... Qg5+ 2. Kf1 |
| 3 | MiniMax | 12,720 | 3,607.2 | Qxd4 | -2.67 | 1... Qxd4 2. Kh3 Qxf2 |
| 3 | Alpha-Beta | 661 | 178.9 | Qxd4 | -2.67 | 1... Qxd4 2. Kh3 Qxf2 |
| 4 | MiniMax | 289,748 | 87,162.3 | Qxd4 | -0.82 | 1... Qxd4 2. Kh3 Qd7+ 3. Qf5 |
| 4 | Alpha-Beta | 1,929 | 435.0 | Qxd4 | -0.82 | 1... Qxd4 2. Kh3 Qd7+ 3. Qf5 |

**Lëvizja më e mirë (thellësia 4): `1... Qxd4`**. E Zeza fiton pionin d4, e cila sulmon edhe f2, dhe e mban damën larg këmbimit. Lëvizja ndryshon me thellësinë, sepse në kërkim pa *quiescence search* shfaqet **efekti i horizontit**:

- **d = 1**: `Qxf3+` duket sikur fiton damën (−10.00), sepse algoritmi nuk e sheh rimarrjen `Kxf3`.
- **d = 2**: rimarrja shihet; `Qxf3+ Kxf3` është këmbim i barabartë, kështu që zgjidhet `Qg5+`.
- **d = 3 dhe 4**: shihet se `Qxd4` fiton material. Thellësia 3 mendon se fitohet edhe pioni f2 (−2.67); thellësia 4 sheh përgjigjen e të Bardhës (`Qd7+ Qf5`) dhe e korrigjon vlerësimin në −0.82.

Kjo tregon pse thellësia më e madhe jep vendime më të besueshme, edhe pse kushton eksponencialisht më shumë.

### Krahasimi i performancës

| Thellësia | Skenari | Nyje MiniMax | Nyje Alpha-Beta | Ulja e nyjeve | Përshpejtimi | Prerje | Rezultat i njëjtë |
|---|---|---:|---:|---:|---:|---:|---|
| 1 | E Bardha | 9 | 9 | 0.0% | 0.8× | 0 | Po |
| 2 | E Bardha | 214 | 25 | 88.3% | 9.6× | 7 | Po |
| 3 | E Bardha | 4,547 | 140 | 96.9% | 51.1× | 13 | Po |
| 4 | E Bardha | 109,986 | 526 | 99.5% | 247.0× | 168 | Po |
| 1 | E Zeza | 29 | 29 | 0.0% | 1.0× | 0 | Po |
| 2 | E Zeza | 508 | 90 | 82.3% | 7.2× | 25 | Po |
| 3 | E Zeza | 12,720 | 661 | 94.8% | 20.2× | 61 | Po |
| 4 | E Zeza | 289,748 | 1,929 | 99.3% | 200.4× | 690 | Po |

![Nyjet e eksploruara](results/nodes.png)

![Koha e ekzekutimit](results/time.png)

### Ndikimi i thellësisë

- Te **MiniMax** nyjet rriten afërsisht me faktorin e degëzimit për çdo nivel: ×21–24 për të Bardhën dhe ×17–25 për të Zezën. Koha rritet në të njëjtin ritëm, nga milisekonda në thellësinë 1 deri në 30–87 sekonda në thellësinë 4.
- Te **Alpha-Beta** rritja është shumë më e butë: ×3–7 për nivel. Në thellësinë 4 ajo shqyrton më pak nyje se MiniMax në thellësinë 3.
- Në **thellësinë 1** nuk ka përfitim, sepse çdo lëvizje e rrënjës duhet vlerësuar njëherë dhe nuk ka nivel më të thellë për t'u prerë.
- Përfitimi rritet me thellësinë: ulja e nyjeve shkon nga 82–88% në d = 2 deri në mbi 99% në d = 4.

## Demo interaktive

Faqja `results/demo.html` i shfaq rezultatet e ruajtura në `results/results.json`. Llogaritjet bëhen në Python, faqja vetëm i paraqet.

**Lëvizja më e mirë dhe PV.** Zgjidhet lojtari dhe thellësia, pastaj variacioni kryesor luhet hap pas hapi në tabelë. Në foto: e Zeza në lëvizje, thellësia 4, pas `1... Qxd4`.

![Lëvizja më e mirë për të Zezën në thellësinë 4](results/demo-lojtari-zi.png)

**Krahasimi i algoritmeve.** Nyjet dhe koha për të Zezën në thellësinë 4.

![Krahasimi i MiniMax dhe Alpha-Beta](results/demo-krahasimi.png)

**Si funksionon prerja.** Shembull i vogël ilustrues, jo nga pozita e shahut. Degët me `?` nuk kontrollohen, sepse nuk mund ta ndryshojnë rezultatin.

![Prerja e degëve me Alpha-Beta](results/demo-prerja.png)

## Përfundimi

1. **Alpha-Beta ul ndjeshëm numrin e nyjeve.** Në thellësinë 4 eksploron vetëm 0.5–0.7% të nyjeve të MiniMax (526 kundrejt 109,986 për të Bardhën; 1,929 kundrejt 289,748 për të Zezën).
2. **Rezultati optimal ruhet.** Në të 8 krahasimet (2 skenarë × 4 thellësi) lëvizja, vlerësimi dhe variacioni kryesor janë identike, sepse prerjet heqin vetëm degë që nuk mund ta ndryshojnë vendimin.
3. **Efikasiteti përmirësohet 200–250 herë** në thellësinë 4, gjë që lejon kërkime më të thella brenda të njëjtës kohë. Kjo ka rëndësi të madhe sepse, siç tregon skenari i të Zezës, thellësia më e madhe zvogëlon efektin e horizontit dhe jep vendime më të sakta.
4. Renditja e mirë e lëvizjeve (MVV-LVA dhe shahet) është arsyeja kryesore që prerjet janë kaq efektive. Me renditje të rastësishme, përfitimi do të ishte më i vogël, por rezultati do të mbetej i njëjtë.
