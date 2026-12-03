# Kërkesa
## Constraint Programming Problem
Të zgjidhet problemi Killer Sudoku (https://sudoku.com/killer) duke aplikuar Constraint Programming (CSP).

# Killer Sudoku Solver

## Përshkrimi i Projektit
Killer Sudoku është një variant i Sudoku-t ku tabela fillon **bosh** (pa shifra të dhëna). Në vend të shifrave, tabela është e ndarë në **kafaze**: grupe qelizash ngjitur, secili me një shumë të caktuar. Kafazet mbulojnë të gjitha 81 qelizat dhe nuk mbivendosen.

Rregullat:
1. Çdo rresht, kolonë dhe kuti 3x3 përmban shifrat 1–9 pikërisht një herë.
2. Shifrat brenda një kafazi nuk përsëriten.
3. Shuma e shifrave në një kafaz është e barabartë me shumën e kafazit.

Ky projekt e modelon problemin si **CSP (Constraint Satisfaction Problem)** dhe e zgjidh me backtracking, propagim kufizimesh dhe heuristika. Si krahasim, përfshihet edhe një version me solverin **Google OR-Tools CP-SAT**.

## Struktura e Projektit

| Skedari | Përmbajtja |
|---|---|
| `killer_sudoku_csp.py` | Zgjidhësi CSP i shkruar nga zero (pjesa kryesore e detyrës) |
| `killer_sudoku_cpsat.py` | I njëjti model me OR-Tools CP-SAT (opsional, për krahasim) |
| `test_killer_sudoku.py` | Teste automatike |
| `puzzle.json` | Shembulli i enigmës në format JSON |

## Modeli CSP

| Elementi | Në këtë problem |
|---|---|
| **Variablat** | 81 qelizat `(rresht, kolonë)`, me indekse 0–8 |
| **Domainet** | `{1, …, 9}` për çdo qelizë, të ngushtuara që në fillim nga kafazet |
| **Kufizimet** | `AllDifferent` për çdo rresht, kolonë, kuti 3x3 dhe kafaz; `Σ kafaz = shuma` |

## Teknikat e Përdorura

1. **Backtracking**: kërkim në thellësi. Nëse një vlerë çon në kontradiktë, provohet vlera tjetër.

2. **Forward checking**: kur një qelize i caktohet vlera `v`, `v` hiqet nga domainet e të gjithë "fqinjëve" (i njëjti rresht, kolonë, kuti ose kafaz). Nëse një domain mbetet bosh, dega ndërpritet menjëherë.

3. **Propagimi i kafazeve**: për çdo kafaz llogariten të gjitha kombinimet e shifrave të ndryshme që japin shumën e kërkuar. Një vlerë mbetet në domainin e një qelize vetëm nëse ndodhet në një kombinim valid që mund t'u caktohet qelizave të mbetura.
   *Shembull:* kafaz me 2 qeliza dhe shumë 17 → domaini i të dyja qelizave bëhet `{8, 9}`.

4. **Rregulli i 45-ës (innies)**: shuma e çdo rreshti, kolone ose kutie është 45. Kafazet që ndodhen krejt brenda një njësie e kanë shumën të njohur, prandaj qelizat e tjera të njësisë duhet të japin `45 − (shuma e atyre kafazeve)`. Këto qeliza trajtohen si një "kafaz virtual" me të njëjtin propagim. Në shembullin e dhënë kjo teknikë e zvogëlon kërkimin rreth 37 herë (nga 2 627 në 71 nyje).

5. **Naked singles**: qeliza me një vlerë të vetme në domain trajtohet si e caktuar dhe propagohet menjëherë.

6. **Heuristika MRV (Minimum Remaining Values)**: zgjidhet qeliza me më pak vlera të mbetura. Në rast barazimi përdoret **degree heuristic** (qeliza me më shumë fqinjë të pacaktuar).

7. **LCV (Least Constraining Value)**: vlerat provohen sipas radhës ku e para është ajo që heq më pak opsione nga fqinjët.

8. **Kontrolli i unicitetit**: `count_solutions(limit=2)` vazhdon kërkimin pas zgjidhjes së parë për të vërtetuar që enigma ka vetëm një zgjidhje.

## Instalimi dhe Përdorimi

Kërkohet Python 3.10+. Zgjidhësi CSP nuk ka varësi të jashtme.

```bash
# Zgjidh shembullin e integruar
python killer_sudoku_csp.py

# Zgjidh një enigmë nga JSON
python killer_sudoku_csp.py puzzle.json

# Versioni me OR-Tools (opsional)
pip install ortools
python killer_sudoku_cpsat.py

# Testet
python test_killer_sudoku.py      # ose: python -m pytest -q
```

### Formati JSON i enigmës
```json
{
  "cages": [
    {"sum": 10, "cells": [[0, 0], [0, 1]]},
    {"sum": 18, "cells": [[0, 2], [0, 3], [1, 2]]}
  ],
  "grid": null
}
```
`cells` janë `[rresht, kolonë]` me indekse 0–8. Fusha `grid` është opsionale (për shifra të dhëna; në Killer Sudoku klasik nuk ka).

Para zgjidhjes, të dhënat kontrollohen:
- kafazet duhet të mbulojnë të gjitha 81 qelizat dhe të mos mbivendosen;
- shuma e çdo kafazi duhet të jetë e arritshme me shifra të ndryshme;
- shuma totale e kafazeve duhet të jetë 405 (= 9 × 45).

## Shembull i Ekzekutimit

Enigma përbëhet nga 27 kafaze (çdo shkronjë është një kafaz):

```
A A B | B C C | D E F
G G B | H C D | D E F
I I I | H J D | K E L
------+-------+------
M M N | J J O | K E L
P P N | Q O O | K K L
P R N | Q S T | T U L
------+-------+------
V R N | Q S S | S U W
V R X | X X Y | Y W W
V X X | Z Z Y | a a a

Shumat: A=10, B=18, C=15, D=17, E=14, F=12, G=14, H=9, I=11, J=22, K=21, L=17, M=11,
        N=24, O=16, P=12, Q=19, R=16, S=20, T=9, U=13, V=18, W=12, X=19, Y=14, Z=6, a=16
```

Zgjidhja:

```
9 1 3 | 8 6 5 | 4 2 7
6 8 7 | 2 4 3 | 9 1 5
2 5 4 | 7 9 1 | 6 8 3
------+-------+------
4 7 9 | 5 8 6 | 1 3 2
1 6 2 | 4 3 7 | 5 9 8
5 3 8 | 9 1 2 | 7 6 4
------+-------+------
3 4 5 | 6 2 9 | 8 7 1
8 9 1 | 3 7 4 | 2 5 6
7 2 6 | 1 5 8 | 3 4 9

Koha: ~300 ms | nyje: 71 | backtrack: 189
E verifikuar: PO
Zgjidhje unike: PO
```

Versioni CP-SAT jep të njëjtën zgjidhje dhe konfirmon unicitetin.

## Kufizime dhe Përmirësime të Mundshme
- Rregulli i 45-ës zbatohet vetëm për njësi të vetme. Mund të zgjerohet në kombinime njësish (p.sh. dy rreshta bashkë) dhe në **outies** (qelizat e një kafazi që dalin jashtë njësisë).
- Propagimi i kafazeve numëron kombinimet në çdo hap. Për kafaze shumë të mëdha (7–9 qeliza) kjo mund të ngadalësohet; mund të përdoret ruajtja (caching) e rezultateve.
- Mund të shtohen teknika si *hidden singles* ose AC-3 i plotë për kufizimet binare.

## Përfundim
Projekti e modelon Killer Sudoku-n si CSP me variabla, domaine dhe kufizime (`AllDifferent` dhe shumë). E zgjidh me backtracking, forward checking, propagim të kafazeve, rregullin e 45-ës dhe heuristikat MRV/LCV. Zgjidhja verifikohet në mënyrë të pavarur, uniciteti vërtetohet, dhe rezultati përputhet me solverin profesional OR-Tools CP-SAT.
