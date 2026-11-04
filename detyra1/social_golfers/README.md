# Detyra 1 — Social Golfers Problem

32 lojtarë golfi luajnë një herë në javë, në 8 grupe me nga 4 lojtarë. Për sa javë mund të luajnë pa u takuar ndonjë çift lojtarësh më shumë se një herë në të njëjtin grup?

Në përgjithësi, kërkojmë të planifikojmë `n = g × p` lojtarë në `g` grupe me nga `p` lojtarë për `w` javë.

Shembull i një jave të vlefshme:

| Java | Grupi 1 | Grupi 2 | Grupi 3 | Grupi 4 | Grupi 5 | Grupi 6 | Grupi 7 | Grupi 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0,1,2,3 | 4,5,22,23 | 6,7,20,21 | 8,25,26,27 | 9,10,11,24 | 12,13,15,30 | 14,28,29,31 | 16,17,18,19 |

Për demonstrim mjafton të synohen 5–7 javë. Kufiri teorik 10 shpjegon matematikën e problemit; nuk është rezultat që duhet patjetër të arrihet gjatë demonstrimit. Numri i javëve të raportuara duhet të jetë ai që programi ka gjetur dhe verifikuar.

## 1. Modeloni problemin

Përcaktojmë:

- `w`: numri i javëve;
- `g`: numri i grupeve për javë;
- `p`: numri i lojtarëve në grup;
- `n = g × p`: numri total i lojtarëve.

Një orar është i vlefshëm kur çdo javë përmban saktësisht `g` grupe me nga `p` lojtarë, çdo lojtar luan saktësisht një herë në javë dhe asnjë çift lojtarësh nuk luan së bashku më shumë se një herë gjatë gjithë orarit.

Gjendja fillestare konceptuale është orari bosh. Një veprim shton një grup të vlefshëm në javën aktuale. Kur plotësohen të gjitha grupet, kërkimi vazhdon në javën tjetër. Gjendja përfundimtare për objektivin e fiksuar përmban `w` javë të plota.

Çdo grup gjeneron çifte sipas formulës:

$$\binom{x}{y}=\frac{x!}{y!(x-y)!}.$$

Një kusht i nevojshëm për ekzistencën e orarit është:

$$w g\binom{p}{2}\leq\binom{n}{2}.$$

Për më shumë se një javë duhet gjithashtu `p ≤ g`: lojtarët e një grupi të javës së parë duhet të vendosen në grupe të ndryshme në javën e dytë. Këto janë kushte të nevojshme; plotësimi i tyre nuk provon vetvetiu ekzistencën e një orari.

Për 32 lojtarë, 8 grupe dhe 4 javë kemi 496 çifte të mundshme dhe `4 × 8 × 6 = 192` takime çiftesh. Meqë `192 ≤ 496`, ky rast nuk përjashtohet nga kufiri; një orar konkret i vlefshëm dëshmon realizueshmërinë.

Për 11 javë do të duheshin `11 × 8 × 6 = 528` takime çiftesh. Meqë `528 > 496`, ky rast është i pamundur.

## 2. Tregoni reprezentimin e problemit (variabla, domain, etj.)

Bashkësia e lojtarëve është:

$$P=\{0,1,\ldots,n-1\}.$$

Variabla matematikore `X[t,k]` përfaqëson grupin `k` të javës `t`. Domain-i i saj është bashkësia e të gjitha nënbashkësive me `p` lojtarë:

$$D=\{A\subseteq P:|A|=p\}.$$

Për çdo javë, grupet janë pa mbivendosje dhe bashkimi i tyre është `P`. Për çdo çift lojtarësh, numri i grupeve në gjithë orarin ku ata paraqiten bashkë është më së shumti një. Ky është përshkrimi matematikor; algoritmi i implementuar është DFS me backtracking pa heuristika.

Në kod përdoren:

| Elementi | Reprezentimi |
| --- | --- |
| Orari | `schedule`: listë javësh |
| Java në ndërtim | `current`: listë grupesh |
| Grupi | Tuple me identifikuesit e lojtarëve |
| Lojtarët e pacaktuar këtë javë | `remaining` |
| Çiftet e përdorura | `used`: një bitmask për çdo lojtar |
| Orari më i gjatë i gjetur | `best`: kopje e javëve të përfunduara |

Bitmask është një numër që përdor shifrat binare 0 dhe 1 për të shënuar cilët lojtarë janë takuar. Kjo shërben për kontroll të shpejtë të çifteve; nuk vlerësojnë cilën degë duhet ta preferojë kërkimi.

## 3. Formuloni Objective function

Objektivi është të maksimizohet numri i javëve të vlefshme:

$$\max W$$

nën kufizimet e përshkruara më sipër. Për një numër të fiksuar `w`, detyra është të gjendet një orar me `w` javë pa shkelje.

Çdo lojtar takon `p−1` lojtarë të rinj çdo javë, nga gjithsej `n−1` lojtarë të tjerë. Prandaj:

$$W\leq\left\lfloor\frac{n-1}{p-1}\right\rfloor.$$

Për rastin tonë:

$$W\leq\left\lfloor\frac{31}{3}\right\rfloor=10.$$

Programi, si parazgjedhje, synon këtë kufi dhe ruan orarin më të gjatë të gjetur. Ky objektiv nuk përdoret si heuristikë për renditjen e degëve. Gjetja e një orari me 10 javë do të provonte maksimumin. Nëse kërkimi ndërpritet nga kufiri kohor ose i nyjeve, rezultati është vetëm më i miri i gjetur, jo domosdoshmërisht maksimumi.

## 4. Kalkuloni landscape

Këtu me landscape përshkruajmë hapësirën e orareve kandidate. Nuk përdorim kërkim lokal ose funksion heuristik.

Nëse grupet konsiderohen të etiketuara, numri i ndarjeve për një javë është:

$$\binom{n}{p}\binom{n-p}{p}\cdots\binom{p}{p}=\frac{n!}{(p!)^g}.$$

Në këtë problem renditja e grupeve nuk ndryshon orarin. Për të shmangur numërimin e të njëjtës ndarje `g!` herë, marrim:

$$L=\frac{n!}{(p!)^g g!}.$$

Për 32 lojtarë:

$$L=\frac{32!}{(4!)^8 8!}=59\,287\,247\,761\,257\,140\,625.$$

Për `w` javë të renditura, hapësira bruto është:

$$L^w.$$

Për shembull, për 7 javë është:

$$\left(59\,287\,247\,761\,257\,140\,625\right)^7.$$

Kjo llogaritje ende përfshin orare me çifte të përsëritura ndërmjet javëve. DFS refuzon grupet e pavlefshme dhe shmang renditjet ekuivalente të grupeve. Prandaj numri real i nyjeve të vizituara ndryshon nga madhësia bruto e hapësirës. Funksioni `landscape()` llogarit `L` dhe `L^w`.

## 5. Implemento Depth First Search (DFS) me Backtracking

Implementimi ndodhet në [social_golfers.py](social_golfers.py), te funksioni `dfs_schedule()`.

1. Fikson javën e parë në grupe radhazi. Kjo është e lejueshme sepse lojtarët mund të riemërtohen në çdo zgjidhje që java e parë të marrë këtë formë.
2. Zgjedh lojtarin më të vogël të pacaktuar në javën aktuale dhe provon grupet që e përmbajnë, në rend numerik fiks. Kjo shmang provimin e të njëjtës ndarje me renditje të ndryshme grupesh.
3. Kontrollon që çiftet në grup të mos jenë përdorur. `extend_group()` ndërton kombinimet duke refuzuar çiftet e pavlefshme gjatë ndërtimit.
4. Shton grupin, regjistron çiftet dhe zbret në degën pasuese të pemës së kërkimit.
5. Kur java plotësohet, e ruan dhe vazhdon në javën tjetër.
6. Kur një degë dështon, heq grupin dhe çiftet e tij dhe provon zgjedhjen tjetër. Kthimi prapa mund të ndryshojë edhe javët e mëparshme.
7. Përfundon kur arrin javët e kërkuara, shteron kërkimin ose arrin kufirin e kohës/nyjeve.

Nuk përdoren MRV, forward checking, renditje heuristike, përzierje e rastësishme, konstruktime algjebrike ose orare të gatshme. Kontrollet e çifteve verifikojnë vlefshmërinë e grupit që po ndërtohet.

Ky implementim nuk paraqet një algoritëm të veçantë Depth Limited Search. `--timeout` kufizon sekondat dhe `--max-nodes` numrin e nyjeve; këto nuk janë kufij të thellësisë.

### Ekzekutimi

Komandat ekzekutohen nga dosja `social_golfers`:

```powershell
# Synon kufirin teorik, me kufijtë standardë të kërkimit
python .\social_golfers.py

# Kërkon dy javë
python .\social_golfers.py --weeks 2

# Kërkon shtatë javë, deri në 5 minuta ose 10 milionë nyje
python .\social_golfers.py --weeks 7 --timeout 300 --max-nodes 10000000

```

Kufijtë standardë janë 30 sekonda dhe 1 milion nyje. Rritja e tyre nuk garanton gjetjen e numrit të kërkuar të javëve.

### Verifikimi dhe rezultatet

Funksioni `validate()` kontrollon madhësitë e grupeve, pjesëmarrjen e çdo lojtari saktësisht një herë në javë dhe mungesën e çifteve të përsëritura.

Versioni aktual pa heuristika u testua për dy javë dhe dha `Valid: True`, me 9 nyje të vizituara. Një version i mëparshëm gjeti 7 javë duke përdorur MRV dhe renditje të rastësishme; ai rezultat nuk i atribuohet versionit aktual. Nuk pretendohet rezultat prej 7 javësh në 7 sekonda pa një matje të verifikueshme për këtë kod.

### Kompleksiteti

Kërkimi ka rritje kombinatorike dhe, në rastin më të keq, kohë eksponenciale në thellësinë e pemës. Me `r` lojtarë të pacaktuar, një grup që përmban lojtarin fiks ka deri në `C(r−1,p−1)` zgjedhje. Ruajtja e historikut të çifteve kërkon `O(n²)` bitë; orari ruan `O(w n)` identifikues lojtarësh. Stack-u rekursiv dhe listat e përkohshme kërkojnë gjithashtu memorie, por DFS nuk ruan gjithë pemën e kërkimit.

## Shpjegimi i termave

| Termi | Kuptimi i thjeshtë |
| --- | --- |
| Variabël | Një pjesë e zgjidhjes së cilës duhet t’i caktojmë vlerë |
| Domain | Bashkësia e vlerave që një variabël mund të marrë |
| Kufizim | Një rregull që zgjidhja duhet ta respektojë |
| Gjendje | Zgjidhja e pjesshme ose e plotë në një moment të kërkimit |
| Veprim | Një hap që plotëson një pjesë të zgjidhjes |
| Nyje | Një gjendje e vizituar gjatë kërkimit |
| Degë | Një varg zgjedhjesh që algoritmi po provon |
| Thellësi | Numri i hapave nga gjendja fillestare |
| Faktori i degëzimit | Numri i zgjedhjeve pasuese nga një gjendje |
| Kufiri i sipërm | Një numër që rezultati nuk mund ta tejkalojë; mund të jetë më i vogël |
| Landscape | Hapësira e mundësive që mund të shqyrtojë kërkimi |
| Objective function | Funksioni që shpreh qëllimin ose mat nëse zgjidhja është plotësuar saktë |
| Backtracking | Kthimi prapa për ta zhbërë një zgjedhje dhe për të provuar tjetrën |
| Heuristikë | Një rregull vlerësimi që i jep përparësi një zgjedhjeje si më premtuese; këtu nuk përdoret |

