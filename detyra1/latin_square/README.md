# Detyra 3 — Latin Square

Një katror latin është një matricë `n × n` me numrat nga 1 deri në `n`, ku secili numër shfaqet saktësisht një herë në çdo rresht dhe kolonë. Programi ndërton një zgjidhje me kërkim të painformuar, pa heuristika.

## 1. Modeloni problemin

**Hyrja:** numri i plotë pozitiv `n`.

**Dalja:** një matricë e vlefshme `n × n`. Nëse arrihet kufiri i nyjeve para gjetjes së saj, raportohet rezultat i panjohur.

Nuk ka kufizime për blloqe si në Sudoku. Çdo hap shton një rresht; qëllimi është të plotësohen të gjithë rreshtat pa përsëritje në kolona.

## 2. Tregoni reprezentimin e problemit (variabla, domain, etj.)

Për hyrjen `n >= 1`, kërkohet një matricë `n × n` me simbolet `1..n`.
Kemi n² variabla, nga një për çdo qelizë. Variabla `X[r,c]` paraqet vlerën në rreshtin `r` dhe kolonën `c`, me
domain `{1, ..., n}`. Domain do të thotë bashkësia e vlerave që qeliza mund të marrë. Për n=5, çdo qelizë mund të marrë një nga numrat 1,2,3,4,5, nëse nuk përsëritet në rresht ose kolonë. Kufizimet kërkojnë që çdo rresht dhe çdo kolonë
të përmbajë secilin simbol saktësisht një herë.

Në kod, një gjendje është listë rreshtash të plotë. Rreshti i parë fiksohet
në `1,2,...,n`: çdo katror latin mund të riemërtohet sipas rreshtit të parë,
prandaj kjo nuk e heq mundësinë e gjetjes së zgjidhjes. Një veprim shton
një permutacion të `1..n` si rreshtin e radhës, vetëm nëse asnjë vlerë nuk
përsëritet në kolonën përkatëse. Gjendja përfundimtare ka `n` rreshta.

## 3. Formuloni Objective function

Minimizohet `f(S) = qelizat e paplotësuara + vlerat jashtë domain-it +
çiftet e barabarta në të njëjtin rresht + çiftet e barabarta në të njëjtën
kolonë`. Vlera `f(S)=0` tregon zgjidhje të vlefshme. Funksioni kontrollon sa larg është tabela nga plotësimi i saktë dhe nuk drejton zgjedhjet e algoritmit; kërkimi i shmang konfliktet gjatë gjenerimit.

## 4. Kalkuloni landscape

Nga një tabelë e pjesshme kalojmë te tjetra duke shtuar një rresht të vlefshëm. Pas
fiksimit të rreshtit të parë, thellësia është `n-1` dhe faktori maksimal
i degëzimit është `n!`. Pa kufizimet e kolonave, numri i plotësimeve
është `(n!)^(n-1)`, ndërsa kufiri i sipërm i nyjeve të pemës është
`sum((n!)^d for d in 0..n-1)`. Këto janë kufij të hapësirës së kërkimit,
jo numri i zgjidhjeve të vlefshme. Për `n=5` dalin `120^4 = 207360000`
plotësime para kontrollit të kolonave dhe `209102521` nyje maksimumi. Programi shfaq
edhe nyjet e vizituara realisht.

## 5. Implemento Iterative Deepening Depth First Search (IDDFS) dhe Backtracking

- **Backtracking** provon rreshtat e lejueshëm në thellësi. Kur një degë
  dështon, e heq rreshtin dhe provon tjetrin.
- **IDDFS** ekzekuton DFS me kufi thellësie `0,1,...,n-1`. Në secilin
  iterim nis përsëri nga rreshti i parë. Kjo përsërit vizita, por përdor
  vetëm tabelat përgjatë rrugës që po provon. Të gjitha zgjidhjet janë në thellësi
  `n-1`; IDDFS demonstrohet si algoritëm i veçantë i kërkuar nga detyra.

Në rastin më të keq, backtracking viziton deri te kufiri i pemës më sipër;
IDDFS mund t'i rivizitojë nivelet në secilin iterim. Të dyja përdorin
`O(n²)` memorie për matricën, bashkësitë e kolonave dhe stack-un e kërkimit
(pa përfshirë numëruesit e mëdhenj të landscape). Arritja e `--max-nodes`
raportohet si rezultat **i panjohur**, jo si provë e pamundësisë.

## Ekzekutimi

Nga dosja `artificial-intelligence`:

```powershell
python detyra1/latin_square/latin_square.py 5 --method backtracking
python detyra1/latin_square/latin_square.py 5 --method iddfs
python detyra1/latin_square/latin_square.py 1
```

Rezultati për `n=5` përmban pesë rreshta; shembulli në përshkrimin e
detyrës paraqet vetëm katër. Çdo dalje e vlefshme mund të ndryshojë nga
ajo e shembullit.

## Krahasimi me referencën

Referenca përdor hapa që plotësojnë një qelizë. Kështu një tabelë bosh ka thellësi zgjidhjeje `n²`. Skedari i saj `hybrid.py` realizon IDDFS duke thirrur backtracking me kufi thellësie gjithnjë më të madh.

Në këtë implementim, një hap plotëson një rresht të tërë dhe rreshti i parë është fiks. Prandaj thellësia është `n−1`. Funksioni `solve(..., method="iddfs")` thërret `search(limit)` me kufijtë `0,1,...,n−1`; `search()` përdor backtracking për të zhbërë rreshtin dhe vlerat e regjistruara në kolona. IDDFS dhe backtracking janë kështu të kombinuara në të njëjtin kërkim. Opsioni `backtracking` e kryen kërkimin vetëm një herë, me kufirin e plotë.

Rreshtat provohen në rend fiks. Permutacion do të thotë një renditje e numrave: për shembull, për n=3 kemi 1,2,3 ose 1,3,2. Rreshti i parë vendoset 1,2,...,n sepse emrat e numrave mund të ndërrohen pa prishur rregullat. Kjo nuk vlerëson se cila zgjedhje është më premtuese.

## Rezultatet e verifikuara

Të dyja metodat u testuan për `n = 1, 2, 3, 4, 5`. Në çdo rast rezultati kaloi `validate()` dhe kishte `objective = 0`. U verifikua edhe raportimi i ndërprerjes nga kufiri i nyjeve.

Për `n=5`, IDDFS vizitoi 2 589 nyje në 5 iterime; backtracking vizitoi 5 nyje në një iterim. Numëruesit përfshijnë gjendjen fillestare me rreshtin e parë fiks. IDDFS riviziton gjendjet gjatë rritjes së kufirit, prandaj mund të kërkojë më shumë punë.

Dalja e verifikuar për `n=5`:

```text
1 2 3 4 5
2 1 4 5 3
3 4 5 1 2
4 5 2 3 1
5 3 1 2 4
```

Çdo rresht dhe kolonë përmban numrat 1–5 saktësisht një herë. Dalja nuk ka nevojë të jetë identike me shembullin e detyrës.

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

