# SAT Problem

Në një aheng janë ftuar 100 mysafirë. Mysafirët duhet të ulen në 10 tavolina, secila me nga 10 karriga. Mirëpo ekzistojnë disa kushte për vendosjen e mysafirëve në tavolina. Supozoni se është dhënë lista e mysafirëve të cilët nuk mund të ulen në të njëjtën tavolinë. Lista përbëhet nga çiftet e personave që nuk mund të ulen së bashku (p.sh. nëse lista përmban (M1, M5) - mysafirët, M1 dhe M5 nuk mund të ulen në të njëjtën tavolinë). Në aspektin e gjinisë së mysafirëve, dallimini nuk mund të jetë më i madh se +-3. Gjithashtu supozoni se është dhënë lista e mysafireve që gjithsesi duhet të ulen në të njëjtën tavolinë. Qëllimi është që mysafirët të vendosen në tavolina ashtu që të plotësohen kushtet e dhëna më lartë.

## Variablat
x(m,t) = e vërtetë nëse mysafiri m ulet në tavolinën t (m = 1..100, t = 1..10).

## Formula
F = K1 ∧ K2 ∧ K3 ∧ K4 ∧ K5

- **K1** (çdo mysafir në saktësisht një tavolinë), për çdo m:
  (x(m,1) ∨ ... ∨ x(m,10)) ∧ ⋀_{t<u} (¬x(m,t) ∨ ¬x(m,u))
- **K2** (saktësisht 10 në tavolinë), për çdo t: Σ_m x(m,t) = 10
- **K3** (gjinia), për çdo t: 4 ≤ Σ_{m∈Meshkuj} x(m,t) ≤ 6
- **K4** (nuk ulen bashkë), për çdo (a,b) dhe t: ¬x(a,t) ∨ ¬x(b,t)
- **K5** (ulen bashkë), për çdo (a,b) dhe t: (¬x(a,t) ∨ x(b,t)) ∧ (x(a,t) ∨ ¬x(b,t))

### Pse 4 ≤ M ≤ 6
M + F = 10 dhe |M − F| ≤ 3 japin |2M − 10| ≤ 3, pra 3.5 ≤ M ≤ 6.5.
Supozim: kufiri ±3 vlen për çdo tavolinë.

### Kardinaliteti në CNF
K2 dhe K3 kthehen në CNF me kodimin *sequential counter* (variabla ndihmëse),
që shmang numrin kombinatorik të klauzolave. K1 në kod përdor të njëjtin kodim.

### Përkthimi i plotë në CNF (sequential counter)

**AtMost(y₁..yₙ, k)**, "më së shumti k nga y₁..yₙ janë të vërteta", me 1 ≤ k < n.
Variabla ndihmëse s(i,j): ndër y₁..yᵢ ka të paktën j të vërteta (i = 1..n, j = 1..k).
Çdo përdorim i AtMost ka variablat e veta ndihmëse.

AtMost është konjuksioni i klauzolave:

1. ¬yᵢ ∨ s(i,1), për i = 1..n
2. ¬s(i−1,j) ∨ s(i,j), për i = 2..n, j = 1..k
3. ¬yᵢ ∨ ¬s(i−1,j−1) ∨ s(i,j), për i = 2..n, j = 2..k
4. ¬yᵢ ∨ ¬s(i−1,k), për i = k+1..n

**AtLeast(y₁..yₙ, k)** = AtMost(¬y₁..¬yₙ, n−k)

**Zbatimi në kushtet**, për çdo tavolinë t:

- K2: AtMost(X_t, 10) ∧ AtLeast(X_t, 10), ku X_t = {x(1,t), ..., x(100,t)}
- K3: AtMost(M_t, 6) ∧ AtLeast(M_t, 4), ku M_t = {x(m,t) : m ∈ Meshkuj}

Kodi përdor kodimin `seqcounter` të librarisë `python-sat`, i cili mund të
ndryshojë nga ky shkrim në indekse dhe në klauzola të tepërta të hequra.

## Ekzekutimi
    python -m pip install -r requirements.txt
    python guests_sat.py

Programi krijon `problem.cnf` (DIMACS), zgjidh me Glucose3 dhe e verifikon zgjidhjen.
Të dhënat (gjinia dhe çiftet) janë shembuj në fillim të `guests_sat.py`.
