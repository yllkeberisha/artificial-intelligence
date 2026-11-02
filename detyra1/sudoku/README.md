# Zgjidhja e Sudokut

Sudoku është një tabelë 9×9 e ndarë në nëntë blloqe 3×3. Qelizat bosh
plotësohen me shifrat 1–9, duke ruajtur numrat e dhënë në fillim.

- Çdo rresht duhet të përmbajë shifrat 1–9 pa përsëritje.
- Çdo kolonë duhet të përmbajë shifrat 1–9 pa përsëritje.
- Çdo bllok 3×3 duhet të përmbajë shifrat 1–9 pa përsëritje.

Programi përmban tri tabela të paracaktuara: **Easy**, **Medium** dhe
**Hard**. Këto etiketa identifikojnë shembujt; programi nuk e klasifikon
automatikisht vështirësinë. Ndërfaqja lejon edhe futjen e një tabele personale.

## Formulimi dhe reprezentimi i problemit

Sudoku modelohet si problem i përmbushjes së kufizimeve
(*Constraint Satisfaction Problem — CSP*).

| Elementi | Përshkrimi |
| --- | --- |
| Variablat | 81 variabla `X[r, c]`, një për çdo qelizë |
| Domainet | `{1, 2, ..., 9}` për qelizat bosh; vetëm vlera e dhënë për qelizat fikse |
| Kufizimet | Vlera të ndryshme brenda çdo rreshti, kolone dhe blloku 3×3 |
| Gjendja fillestare | Tabela me numrat e dhënë dhe qelizat bosh |
| Reprezentimi në kod | Një `tuple` i pandryshueshëm me 81 numra; `0` shënon qelizën bosh |
| Veprimi | Vendosja e një numri të lejuar në qelizën e parë bosh |
| Gjendja përfundimtare | Tabelë e plotë, pa konflikte dhe me numrat fillestarë të ruajtur |

Kandidatët për një qelizë gjenden duke hequr nga domain-i numrat që
shfaqen në rreshtin, kolonën dhe bllokun e saj. Qelizat shqyrtohen sipas
rendit të rreshtave, ndërsa kandidatët provohen në rend rritës.

## Funksioni objektiv

```text
f(S) = numri i qelizave bosh + numri i konflikteve
```

Një konflikt është një çift qelizash me vlera të barabarta, të ndryshme
nga zero, brenda të njëjtit rresht, kolonë ose bllok. Një çift mund të
numërohet në dy njësi, për shembull  në rresht dhe në bllok.

Për gjendjet që ruajnë numrat fillestarë, **f(S) = 0** tregon një zgjidhje
të vlefshme. Funksioni raportohet për vlerësimin e rezultatit; nuk përdoret
si heuristikë për renditjen e gjendjeve. Gjendjet e krijuara nga algoritmi
respektojnë kufizimet, prandaj gjatë kërkimit mbeten vetëm qelizat bosh
si kontribut në këtë funksion.

## Hapësira e kërkimit — landscape

Gjendjet fqinje në pemën e kërkimit ndryshojnë nga një caktim i lejuar në
një qelizë bosh. Nëse tabela fillestare ka `k` qeliza bosh:

- Thellësia e zgjidhjes është `k`, sepse çdo hap plotëson një qelizë.
- Faktori maksimal i degëzimit është `9`.
- Numri i kombinimeve të plota pa kufizime është `9**k`.
- Kufiri i sipërm për numrin e nyjeve të pemës është
  `1 + 9 + 9**2 + ... + 9**k = (9**(k + 1) - 1) // 8`.
- Produkti i madhësive të domain-eve fillestare jep një kufi më të ngushtë
  për numrin e plotësimeve të mundshme.

Për shembull, për `k = 40`, kemi `9**40 ≈ 1.48 × 10**38` kombinime pa
kufizime. Këto llogaritje nuk japin numrin e zgjidhjeve të vlefshme:
kufizimet eliminojnë shumë kombinime. Programi shfaq kufijtë e hapësirës
së kërkimit dhe numrin real të gjendjeve të vizituara.

## Zgjidhjet e implementuara

1. **Breadth-First Search (BFS)** — metoda e parazgjedhur.
2. **Backtracking** — kërkim rekursiv në thellësi.

Kërkesa e detyrës përdor formulimin “BFS me Backtracking”. Në këtë
implementim metodat ofrohen veçmas: BFS eksploron sipas niveleve, ndërsa
backtracking klasik eksploron në thellësi. Refuzimi i kandidatëve që
shkelin kufizimet është prerje e degëve (*pruning*). Nuk është implementuar
qasje hibride. Të dyja metodat përdorin rend fiks, pa heuristika.

## Përshkrimi i zgjidhjes

### Breadth-First Search (BFS)

1. Vendos tabelën fillestare në një radhë FIFO (`deque`).
2. Merr gjendjen më të vjetër nga radha.
3. Nëse tabela është plotësuar, kthen zgjidhjen.
4. Gjen qelizën e parë bosh dhe kandidatët e lejuar.
5. Krijon një gjendje të re për çdo kandidat dhe e shton në fund të radhës.
6. Vazhdon derisa të gjendet zgjidhja, të zbrazet radha ose të arrihet kufiri.

Çdo nivel i pemës ka një qelizë më shumë të plotësuar se niveli paraprak.
Gjendjet e veçanta ruhen pa ndryshuar tabelën e prindit.

### Backtracking

1. Gjen qelizën e parë bosh.
2. Provon kandidatët e lejuar një nga një.
3. Për çdo kandidat krijon një gjendje të re dhe vazhdon rekursivisht.
4. Nëse dega dështon, kthehet te gjendja prind dhe provon kandidatin tjetër.
5. Përfundon kur tabela plotësohet ose shterohen të gjitha alternativat.

Në këtë kod gjendjet janë të pandryshueshme: kthimi prapa braktis gjendjen
fëmijë, pa pasur nevojë të fshijë vlera nga tabela e prindit.

## Karakteristikat dhe kompleksiteti

Le të jetë `b ≤ 9` faktori maksimal i degëzimit dhe `k` numri i qelizave bosh.
Për tabelën fikse 9×9, kopjimi dhe kontrollimi i një gjendjeje kanë madhësi
konstante. Pema ka deri në `sum(b**d for d in range(k + 1))` nyje.

| Veti | BFS | Backtracking |
| --- | --- | --- |
| Rendi i kërkimit | Nivel pas niveli | Në thellësi, me kthim prapa |
| Struktura kryesore | Radhë FIFO | Stack-u i thirrjeve rekursive |
| Koha në rastin më të keq, për `b > 1` | `O(b**k)` | `O(b**k)` |
| Memoria ndihmëse | `O(b**k)` | `O(k)` gjendje përgjatë degës aktive |
| Plotësia | Po, në këtë hapësirë të fundme, pa ndërprerje nga kufiri | Po, në këtë hapësirë të fundme, pa ndërprerje nga kufiri |

BFS gjen zgjidhjen me më pak hapa kur çdo hap ka të njëjtën kosto. Në këtë
model të Sudokut, çdo zgjidhje kërkon saktësisht `k` caktime, kështu që të
gjitha zgjidhjet kanë të njëjtën thellësi. Sfida kryesore e BFS është
memoria që nevojitet për gjendjet në radhë.

Nëse arrihet kufiri i nyjeve, rezultati është **i panjohur**. Kjo nuk është
provë se Sudoku nuk ka zgjidhje. Përfundimi “nuk ka zgjidhje” jepet vetëm
kur kërkimi shteron të gjitha alternativat.

## Ekzekutimi

Nevojitet Python 3.10 ose më i ri. Ndërfaqja grafike përdor Tkinter,
i cili përfshihet në instalimet standarde të Python në Windows.
Nuk nevojiten paketa të jashtme ose Docker.

Komandat ekzekutohen nga dosja kryesore e projektit.

### Ndërfaqja grafike

```powershell
python detyra1/sudoku/main.py
```

Zgjidhni **Easy**, **Medium** ose **Hard**, metodën **BFS** ose
**Backtracking**, pastaj shtypni **Solve**. Butoni **Clear** zbraz tabelën
për futjen e një problemi personal. Numrat hyrës shfaqen me ngjyrë të errët,
ndërsa numrat e gjetur nga zgjidhësi me ngjyrë blu.

Kërkimi kryhet në një thread të veçantë që ndërfaqja të mbetet aktive.
Kufiri në ndërfaqen grafike është 100 000 gjendje të vizituara.

### Ndërfaqja në terminal

```powershell
python detyra1/sudoku/sudoku_solver.py --level hard
python detyra1/sudoku/sudoku_solver.py --level easy --method bfs
python detyra1/sudoku/sudoku_solver.py --level medium --method backtracking
python detyra1/sudoku/sudoku_solver.py --level hard --max-nodes 1000000
```

Kufiri i parazgjedhur në terminal është 1 000 000 gjendje të vizituara.
Programi shfaq tabelën fillestare, landscape, rezultatin, tabelën e zgjidhur
dhe statistikat: gjendjet e vizituara, gjendjet e krijuara, degët pa vazhdim,
kohën, si dhe madhësinë maksimale të radhës ose numrin e kthimeve prapa.

## Struktura e skedarëve

| Skedari | Përgjegjësia |
| --- | --- |
| `main.py` | Nis aplikacionin grafik |
| `sudoku_board.py` | Modeli i tabelës dhe validimi i hyrjes |
| `sudoku_solver.py` | BFS, backtracking, funksioni objektiv dhe landscape |
| `sudoku_controller.py` | Ngarkimi i tabelave dhe koordinimi i kërkimit |
| `sudoku_ui.py` | Ndërfaqja Tkinter, qelizat dhe kontrollet |
