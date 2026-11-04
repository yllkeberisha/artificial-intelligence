# Detyra 2 – Sudoku Solver (Inteligjenca Artificiale)

Sudoku trajtohet si problem kërkimi: nga një tabelë pjesërisht e plotësuar, kërkojmë një tabelë të plotë që respekton rregullat. Programi ofron tri tabela të paracaktuara, Easy, Medium dhe Hard, si dhe metoda të painformuara kërkimi, pa heuristika.

## 1. Modelimi i problemit (Problem Modeling)

Sudoku është një tabelë 9 × 9 e ndarë në nëntë blloqe 3 × 3. Qëllimi është plotësimi i qelizave bosh me numrat 1–9, duke respektuar rregullat:

1. Çdo rresht përmban numrat 1–9 pa përsëritje.
2. Çdo kolonë përmban numrat 1–9 pa përsëritje.
3. Çdo bllok 3 × 3 përmban numrat 1–9 pa përsëritje.
4. Numrat e dhënë në fillim mbeten të pandryshuar.

**Input:** një tabelë Sudoku me disa numra të vendosur paraprakisht.

**Output:** një tabelë e plotësuar saktë, njoftimi se nuk ekziston zgjidhje nëse kërkimi shterohet, ose rezultat i panjohur nëse arrihet kufiri i nyjeve.

Gjendja fillestare është tabela hyrëse. Një veprim vendos një numër të lejuar në qelizën e parë bosh. Gjendja përfundimtare nuk ka qeliza bosh ose konflikte dhe ruan numrat fillestarë. Çdo veprim ka kosto një; me `k` qeliza bosh, çdo zgjidhje ka saktësisht `k` hapa.

### Nivelet e përfshira

| Niveli | Numra fillestarë | Qeliza bosh |
| --- | ---: | ---: |
| Easy | 30 | 51 |
| Medium | 36 | 45 |
| Hard | 28 | 53 |

Emërtimet identifikojnë shembujt e paracaktuar; nuk janë klasifikim automatik i vështirësisë. Vështirësia varet edhe nga vendosja e numrave dhe mënyra e kërkimit. Në këta shembuj, tabela Medium ka më pak qeliza bosh dhe zgjidhet më shpejt nga programi sesa Easy. Ndërfaqja lejon edhe futjen e një tabele personale.

## 2. Reprezentimi i problemit (Problem Representation)

### Variablat

Çdo qelizë është një variabël:

$$X_{r,c},\qquad r,c\in\{1,\ldots,9\}.$$

Gjithsej janë 81 variabla.

### Domain-i

Për një qelizë bosh, bashkësia fillestare e vlerave është:

$$D(X_{r,c})=\{1,2,3,4,5,6,7,8,9\}.$$

Për një qelizë të dhënë me vlerë `v`, domain-i është `{v}`. Gjatë kërkimit provohen vetëm numrat që nuk gjenden tashmë në rreshtin, kolonën ose bllokun e qelizës.

### Kufizimet

| Kufizimi | Përshkrimi |
| --- | --- |
| Rreshti | Asnjë numër nuk përsëritet në të njëjtin rresht |
| Kolona | Asnjë numër nuk përsëritet në të njëjtën kolonë |
| Blloku 3 × 3 | Asnjë numër nuk përsëritet në të njëjtin bllok |
| Qelizat fillestare | Numrat e dhënë nuk ndryshohen |

### Reprezentimi në kod

Një gjendje ruhet si `tuple`, një varg me 81 numra që nuk ndryshohet pasi krijohet. Për çdo zgjedhje krijohet një varg i ri. Vlera `0` shënon qelizën bosh. Me indekse nga zero, qeliza `(r,c)` ruhet në pozicionin `9*r+c`.

`UNITS` përmban rreshtat, kolonat dhe blloqet. `PEERS` ruan qelizat që ndajnë një prej këtyre njësive me secilën qelizë. Funksioni `candidates()` kthen vlerat e lejuara në rend rritës. Qeliza zgjidhet gjithmonë sipas rendit të rreshtave, pa heuristika.

## 3. Objective Function (Funksioni objektiv)

Për të përputhur formulimin me implementimin, përdorim:

$$f(S)=E(S)+R(S)+C(S)+B(S).$$

Ku:

- `E(S)` është numri i qelizave bosh;
- `R(S)` është numri i konflikteve në rreshta;
- `C(S)` është numri i konflikteve në kolona;
- `B(S)` është numri i konflikteve në blloqet 3 × 3.

Një konflikt është një çift qelizash me të njëjtën vlerë jo zero brenda një njësie. Një çift mund të numërohet në dy njësi, për shembull në rresht dhe në bllok.

Objektivi është:

$$\min f(S)=0.$$

Për gjendjet që ruajnë numrat fillestarë, `f(S)=0` do të thotë se Sudoku është plotësuar saktë. Termi i qelizave bosh është i nevojshëm: një tabelë e paplotësuar mund të mos ketë konflikte, por ende nuk është zgjidhje.

Shembuj ilustrues:

| Gjendja | Qeliza bosh | Konflikte gjithsej | f(S) |
| --- | ---: | ---: | ---: |
| A | 12 | 0 | 12 |
| B | 7 | 0 | 7 |
| C | 0 | 3 | 3 |
| D | 0 | 0 | 0 |

Programi gjeneron vetëm caktime pa konflikte, prandaj gjendja C nuk gjenerohet nga kërkimi. Funksioni `objective()` përdoret për kontrollin dhe raportimin e rezultatit, jo si heuristikë për renditjen e gjendjeve.

## 4. Kalkulimi i landscape (Hapësira e kërkimit)

Landscape përshkruan gjendjet kandidate, lidhjet ndërmjet tyre dhe vlerën e funksionit objektiv. Në pemën e këtij kërkimi, një gjendje pasuese ndryshon nga prindi duke plotësuar një qelizë me një vlerë të lejuar.

Nëse tabela fillestare ka `k` qeliza bosh:

- thellësia e një zgjidhjeje është `k`;
- faktori maksimal i degëzimit është 9;
- numri bruto i caktimeve të plota është `9^k`.

$$L_{\text{plotësime}}=9^k.$$

Kufiri i sipërm i numrit të nyjeve në pemë është:

$$L_{\text{pemë}}=\sum_{d=0}^{k}9^d=\frac{9^{k+1}-1}{8}.$$

| Niveli | k | Caktime bruto 9^k |
| --- | ---: | ---: |
| Easy | 51 | Afërsisht 4.64 × 10^48 |
| Medium | 45 | Afërsisht 8.73 × 10^42 |
| Hard | 53 | Afërsisht 3.76 × 10^50 |

Një kufi më i ngushtë për caktimet e plota merret nga produkti i numrit të kandidatëve fillestarë të secilës qelizë bosh:

$$L_{\text{domain}}=\prod_{i\text{ bosh}}|D_i^{\text{lejuar}}|.$$

Ky produkt ende përfshin kombinime që mund të bien në konflikt mes tyre. Asnjë nga këto formula nuk jep numrin e saktë të zgjidhjeve të vlefshme. Funksioni `landscape()` llogarit kufijtë; statistikat e kërkimit raportojnë veçmas nyjet reale të vizituara.

## 5. Implementimi i Breadth First Search (BFS) dhe Backtracking

Kërkesa “BFS me Backtracking” realizohet nga metoda **Hybrid**. Programi ofron edhe BFS dhe backtracking veçmas për krahasim. Të tri metodat përdorin rend fiks të qelizave dhe vlerave, pa heuristika.

### Hybrid: BFS me Backtracking

1. Fillon me BFS, duke eksploruar gjendjet nivel pas niveli në një radhë FIFO.
2. Kur një gjendje arrin thellësinë `max_depth`, vazhdon prej saj me backtracking.
3. Nëse backtracking dështon, merr gjendjen tjetër nga radha dhe provon përsëri.
4. Kthen zgjidhjen e parë ose përfundon kur shterohen alternativat apo arrihet kufiri i përbashkët i nyjeve.

Thellësia standarde është 5: BFS plotëson pesë qeliza para kalimit te backtracking. Ky është prag fiks, jo heuristikë. Me thellësi 0 përdoret menjëherë backtracking; me prag më të madh se numri i qelizave bosh, kërkimi përfundon me BFS. Hybrid nuk ruan rendin global sipas niveleve pasi kalon në backtracking.

Në terminal pragu ndryshohet me `--max-depth`; ndërfaqja grafike përdor 5. Kufiri `--max-nodes` vlen për të dyja fazat së bashku. Pa ndërprerje nga kufiri, metoda eksploron të gjitha alternativat e nevojshme. Memoria përfshin radhën BFS deri te pragu dhe stack-un e backtracking; koha në rastin më të keq mbetet eksponenciale.

### Breadth First Search (BFS)

BFS është metoda e parazgjedhur dhe përdor një radhë FIFO (`deque`), ku gjendja që hyn e para përpunohet e para:

1. Vendos gjendjen fillestare në radhë.
2. Nxjerr gjendjen më të vjetër me `popleft()`.
3. Nëse tabela është e plotë, kthen zgjidhjen.
4. Gjen qelizën e parë bosh dhe vlerat e lejuara.
5. Krijon nga një gjendje të re për secilën vlerë dhe e shton në fund të radhës.
6. Vazhdon deri te zgjidhja, shterimi i radhës ose kufiri i nyjeve.

Gjendjet eksplorohen nivel pas niveli. BFS nuk përdor funksionin objektiv për të zgjedhur gjendjen pasuese.

### Hybrid: BFS deri në nivelin 5, pastaj backtracking
python detyra1/sudoku/sudoku_solver.py --level hard --method hybrid --max-depth 5

# Backtracking

Metoda rekursive ndjek një degë në thellësi:

1. Zgjedh qelizën e parë bosh.
2. Provon kandidatët në rend rritës.
3. Për çdo kandidat krijon një gjendje të re dhe vazhdon rekursivisht.
4. Nëse dega dështon, kthehet te prindi dhe provon kandidatin tjetër.
5. Përfundon kur gjendet zgjidhja ose shterohen alternativat.

Meqë gjendjet janë të pandryshueshme, kthimi prapa braktis gjendjen fëmijë; nuk nevojitet fshirja e vlerave nga prindi.

### Kompleksiteti

Për faktor degëzimi `b ≤ 9`, `k` qeliza bosh dhe `b > 1`:

| Veti | BFS | Backtracking |
| --- | --- | --- |
| Rendi | Nivel pas niveli | Në thellësi |
| Struktura | Radhë FIFO | Stack rekursiv |
| Koha në rastin më të keq | O(b^k) | O(b^k) |
| Memoria ndihmëse | O(b^k) gjendje | O(k) gjendje |

Këto madhësi trajtojnë tabelën fikse 9 × 9 si gjendje me madhësi konstante. Të dyja metodat janë të plota në këtë hapësirë të fundme nëse nuk ndërpriten nga kufijtë. Arritja e kufirit të nyjeve do të thotë rezultat i panjohur, jo mungesë zgjidhjeje.

### Rezultatet e verifikuara

Gjatë një ekzekutimi lokal, të tri tabelat u zgjidhën nga të dyja metodat, me `objective = 0` dhe numrat fillestarë të ruajtur:

| Niveli | Nyje BFS | Koha BFS | Nyje backtracking | Koha backtracking |
| --- | ---: | ---: | ---: | ---: |
| Easy | 4 632 | 0.057 s | 4 209 | 0.036 s |
| Medium | 69 | 0.002 s | 55 | 0.001 s |
| Hard | 22 919 | 0.208 s | 19 023 | 0.145 s |

Kohët janë matje të një ekzekutimi dhe ndryshojnë sipas kompjuterit dhe ngarkesës.

## Ekzekutimi

Nevojitet Python 3.10 ose më i ri. Ndërfaqja grafike përdor Tkinter. Komandat më poshtë ekzekutohen nga dosja `artificial-intelligence`.

```powershell
# Ndërfaqja grafike
python detyra1/sudoku/main.py

# BFS sipas nivelit
python detyra1/sudoku/sudoku_solver.py --level easy --method bfs
python detyra1/sudoku/sudoku_solver.py --level medium --method bfs
python detyra1/sudoku/sudoku_solver.py --level hard --method bfs

# Hybrid: BFS deri në nivelin 5, pastaj backtracking
python detyra1/sudoku/sudoku_solver.py --level hard --method hybrid --max-depth 5

# Backtracking
python detyra1/sudoku/sudoku_solver.py --level hard --method backtracking
```

Në ndërfaqe zgjidhet niveli dhe metoda, pastaj shtypet **Solve**. **Clear** mundëson futjen e një tabele personale. Kërkimi kryhet në një thread të veçantë.

Kufiri në ndërfaqe është 100 000 nyje; në terminal është 1 000 000 si parazgjedhje dhe mund të ndryshohet me `--max-nodes`.

## Struktura e skedarëve

| Skedari | Përgjegjësia |
| --- | --- |
| `main.py` | Nis ndërfaqen grafike |
| `sudoku_board.py` | Ruajtja dhe validimi i tabelës hyrëse |
| `sudoku_solver.py` | BFS, backtracking, Hybrid, objective dhe landscape |
| `sudoku_controller.py` | Koordinimi ndërmjet ndërfaqes dhe kërkimit |
| `sudoku_ui.py` | Ndërfaqja grafike Tkinter |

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

