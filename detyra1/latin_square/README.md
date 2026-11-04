# Detyra 3 – Latin Square (Inteligjenca Artificiale)

Latin Square trajtohet si problem kërkimi: ndërtojmë një tabelë katrore `n × n`, ku numrat nga 1 deri në `n` paraqiten saktësisht një herë në çdo rresht dhe kolonë. Programi përdor backtracking dhe Iterative Deepening Depth First Search (IDDFS), pa heuristika.

Për shembull, për `n = 3`, një zgjidhje është:

```text
1 2 3
2 3 1
3 1 2
```

Dalja ka gjithmonë po aq rreshta sa kolona. Ndryshe nga Sudoku, Latin Square nuk ka kufizime për blloqet 3 × 3.

## 1. Modelimi i problemit (Problem Modeling)

Qëllimi është ndërtimi i tabelës duke respektuar rregullat:

1. Çdo rresht përmban numrat `1..n` pa përsëritje.
2. Çdo kolonë përmban numrat `1..n` pa përsëritje.
3. Çdo qelizë përmban një numër të plotë nga 1 deri në `n`.

**Input:** një numër i plotë pozitiv `n`, që përcakton madhësinë e tabelës.

**Output:** një tabelë e vlefshme `n × n`, ose rezultat i panjohur nëse kërkimi ndërpritet nga kufiri i nyjeve.

Gjendja fillestare përmban rreshtin `1,2,...,n` dhe zero në qelizat e tjera. Një veprim vendos një numër në qelizën e parë bosh sipas rendit të rreshtave. Gjendja përfundimtare ka të gjitha qelizat të plotësuara pa përsëritje. Pas fiksimit të rreshtit të parë nevojiten `n(n−1)` vendosje.

Për çdo `n ≥ 1` ekziston një katror latin: mund ta ndërtojmë duke zhvendosur rreshtin `1,2,...,n` me nga një pozicion në çdo rresht pasues. Programi demonstron gjetjen e zgjidhjes përmes kërkimit, prandaj arritja e kufirit të nyjeve nuk është provë e pamundësisë.

## 2. Reprezentimi i problemit (Problem Representation)

### Variablat

Çdo qelizë është një variabël:

$$X_{r,c},\qquad r,c\in\{1,\ldots,n\}.$$

Gjithsej kemi `n²` variabla. Për `n = 5`, kemi 25 qeliza.

### Domain-i

Bashkësia e vlerave për çdo qelizë është:

$$D(X_{r,c})=\{1,2,\ldots,n\}.$$

Për `n = 5`, qeliza mund të marrë një nga numrat `1,2,3,4,5`, nëse nuk krijon përsëritje në rresht ose kolonë.

### Kufizimet

- **Rreshti:** Çdo numër paraqitet saktësisht një herë.
- **Kolona:** Çdo numër paraqitet saktësisht një herë.
- **Vlerat:** Të gjithë numrat janë brenda domain-it `1..n`.

### Reprezentimi në kod

Tabela ruhet si listë listash; `0` shënon një qelizë bosh. Rreshti i parë fiksohet si `1,2,...,n`. Kjo nuk e heq mundësinë e zgjidhjes: simbolet e çdo katrori latin mund të riemërtohen që rreshti i parë të marrë këtë formë.

`row_used` dhe `column_used` ruajnë numrat tashmë të vendosur në çdo rresht dhe kolonë. Qelizat plotësohen nga e majta në të djathtë, rresht pas rreshti. Për secilën provohen numrat `1..n` në rend rritës. Numri refuzohet menjëherë nëse është përdorur në rresht ose kolonë.

Nuk përdoren MRV, renditje sipas numrit të kandidatëve ose heuristika të tjera. Kontrolli i vlefshmërisë thjesht zbaton rregullat e problemit.

## 3. Objective Function (Funksioni objektiv)

Përdorim funksionin:

$$f(S)=E(S)+V(S)+R(S)+C(S).$$

Ku:

- `E(S)` është numri i qelizave të paplotësuara;
- `V(S)` është numri i vlerave jashtë domain-it;
- `R(S)` është numri i çifteve me vlera të barabarta në të njëjtin rresht;
- `C(S)` është numri i çifteve me vlera të barabarta në të njëjtën kolonë.

Objektivi është minimizimi i funksionit deri në:

$$f(S)=0.$$

Kjo do të thotë se tabela është e plotë, të gjitha vlerat janë të lejuara dhe nuk ka përsëritje në rreshta ose kolona.

Për një tabelë `3 × 3` me vetëm rreshtin `1 2 3`, kemi 6 qeliza të paplotësuara dhe asnjë shkelje, prandaj `f(S) = 6`. Pas shtimit të rreshtit të vlefshëm `2 3 1`, vlera bëhet 3. Pas shtimit të `3 1 2`, vlera bëhet 0.

Funksioni `objective()` kontrollon rezultatin; nuk përdoret si heuristikë për renditjen e zgjedhjeve. Kërkimi gjeneron vetëm vendosje që ruajnë vlefshmërinë e tabelës. Qelizat me vlerë `0` numërohen si të paplotësuara, jo si konflikte.

## 4. Kalkulimi i landscape (Hapësira e kërkimit)

Një lidhje në pemën e kërkimit përfaqëson plotësimin e një qelize. Rreshti i parë është fiks, kështu që mbeten `k = n(n−1)` qeliza bosh.

- **Thellësia:** `k = n(n−1)` hapa.
- **Faktori maksimal i degëzimit:** `n`, sepse provohen numrat `1..n`.
- **Plotësimet bruto:** `n^k`, para kontrollit të rreshtave dhe kolonave.

$$L_{\text{plotësime}}=n^{n(n-1)}.$$

Në nivelin 0 kemi vetëm gjendjen fillestare. Në nivelin 1 kemi deri në `n` gjendje, në nivelin 2 deri në `n²`, dhe në nivelin `k` deri në `n^k`. Për të përfshirë edhe gjendjet e pjesshme:

$$L_{\text{pemë}}=\sum_{d=0}^{k}n^d.$$

Për `n = 3`, mbeten 6 qeliza: kemi deri në `3⁶ = 729` plotësime bruto dhe `1 + 3 + 9 + 27 + 81 + 243 + 729 = 1093` nyje. Këto nuk janë numra zgjidhjesh të vlefshme: kufizimet eliminojnë shumë mundësi.

`landscape()` llogarit kufijtë bruto. Statistikat raportojnë vizitat reale; IDDFS mund ta vizitojë të njëjtën gjendje në disa iterime.

## 5. Implementimi i IDDFS, Backtracking dhe Hybrid

Të gjitha metodat përdorin të njëjtin kërkim qelizë pas qelize, pa heuristika.

### Backtracking

1. Merr qelizën pasuese në rendin e rreshtave.
2. Provon numrat nga 1 deri në `n`.
3. Refuzon numrin nëse përsëritet në rresht ose kolonë.
4. Vendos numrin, e regjistron në bashkësitë përkatëse dhe vazhdon rekursivisht.
5. Kur dega dështon, rikthen qelizën në `0`, heq regjistrimet dhe provon numrin tjetër.
6. Përfundon kur plotësohet tabela ose arrihet kufiri i nyjeve.

Kontrolli kryhet pas çdo qelize, duke shmangur gjenerimin e rreshtave të plotë që do të refuzoheshin që në qelizat e para.


### IDDFS

Përsërit kërkimin me kufijtë `0,1,...,k`, ku `k = n(n−1)`. Brenda çdo iterimi përdoret backtracking. Në kufirin 0 shqyrtohet vetëm gjendja fillestare; në kufirin 1 lejohet një vendosje; në kufirin `k` mund të plotësohet tabela.

Kufijtë më të vegjël se `k` nuk mund të japin zgjidhje të plotë dhe shkaktojnë rivizitime. Kjo metodë demonstron iterative deepening, por për këtë problem thellësia e nevojshme dihet paraprakisht.

### Hybrid: kufiri automatik i thellësisë me Backtracking

Në ekzekutim jepen vetëm madhësia `n` dhe metoda. Hybrid cakton automatikisht kufirin fillestar `k = n(n−1)`, sepse rreshti i parë është fiks dhe dihet saktësisht sa qeliza mbeten.

Kështu kërkimi nis me thellësinë e plotë dhe përdor backtracking qelizë pas qelize. Nuk kryen iterime të panevojshme me kufij më të vegjël. Me këtë konfigurim, Hybrid sillet njësoj si backtracking; metoda `iddfs` ruan rritjen standarde të kufirit nga 0 deri në `k`.

Kufiri nxirret nga madhësia e tabelës; nuk përdoren heuristika për zgjedhjen e qelizave ose renditjen e numrave.

### Kompleksiteti kohor

Me `b = n` dhe `k = n(n−1)`, numri i nyjeve në rastin më të keq është `O(n^k)` për `n ≥ 2`. Çdo nyje e brendshme provon deri në `n` numra dhe kontrollet në bashkësi kanë kosto mesatare konstante. Duke numëruar të gjitha provat përgjatë pemës, kufiri kohor mbetet:

$$T=O(n^k)=O\left(n^{n(n-1)}\right).$$

IDDFS përsërit nivelet e cekëta, por shuma gjeometrike e punës ruan të njëjtin kufi asimptotik. Edhe Hybrid ka këtë kufi; koha praktike varet nga iterimet e metodës dhe nga sa shpejt gjendet zgjidhja e parë. Për `n = 1`, zgjidhja është menjëherë `[1]`.

### Kompleksiteti hapësinor

Të gjitha metodat përdorin **`O(n²)` memorie ndihmëse** për tabelën, bashkësitë e rreshtave dhe kolonave dhe deri në `n(n−1)+1` korniza rekursive. Ndryshimet bëhen në të njëjtën tabelë dhe zhbëhen gjatë kthimit prapa; nuk ruhet një kopje e plotë në çdo nivel.

Kjo analizë nuk përfshin numrat e mëdhenj të raportimit të landscape. Për madhësi shumë të mëdha, rekursioni mund të arrijë kufirin e Python-it.

### Rezultatet e verifikuara

Të tri metodat u verifikuan për `n = 1..5`, me `validate() = True` dhe `objective = 0`. U kontrolluan edhe hapat që nuk e ndajnë saktësisht thellësinë përfundimtare dhe ndërprerja nga kufiri i nyjeve.

### Ekzekutim për n = 15 me Hybrid

```powershell
python detyra1/latin_square/latin_square.py 15 --method hybrid
```

Në ekzekutimin e paraqitur më poshtë, programi gjeti një katror latin të vlefshëm `15 × 15`:

- **Status:** `solved`.
- **Objective:** `0`.
- **Valid:** `True`.
- **Nyje të vizituara:** 18 763 549.
- **Gjendje të gjeneruara:** 18 763 548.
- **Kthime prapa:** 18 763 338.
- **Iterime:** 1.
- **Koha:** 45.2912 sekonda.

Hybrid përdor një iterim sepse nis automatikisht në thellësinë e plotë prej `15 × 14 = 210` vendosjesh. Koha është matje e këtij ekzekutimi dhe ndryshon sipas kompjuterit dhe ngarkesës.

![Rezultati i Latin Square për n = 15 me Hybrid](assets/latin-square-15-hybrid.png)

## Ekzekutimi

Nga dosja `artificial-intelligence`, me Python 3.10 ose më të ri:

```powershell
# Backtracking
python detyra1/latin_square/latin_square.py 5 --method backtracking

# IDDFS standard
python detyra1/latin_square/latin_square.py 5 --method iddfs

# Hybrid: thellësia caktohet automatikisht
python detyra1/latin_square/latin_square.py 5 --method hybrid
python detyra1/latin_square/latin_square.py 10 --method hybrid
python detyra1/latin_square/latin_square.py 15 --method hybrid
```

Për përdorimin e zakonshëm mjaftojnë `n` dhe `--method`. Kufiri standard prej 10 000 000 nyjesh ndryshohet me `--max-nodes` dhe vlen për të gjitha iterimet së bashku. Arritja e tij raportohet si `limit_reached (unknown)`.

## Struktura e skedarëve

`latin_square.py` përmban backtracking, IDDFS dhe Hybrid, funksionet `objective()`, `landscape()` dhe `validate()`, si dhe ndërfaqen e terminalit.
