"""
Testes de aceitação com as listas de exercícios e exemplos dos slides (P108).

Cada caso compara o valor calculado com o gabarito. Onde o gabarito tem erro
ou usa outra interpretação do enunciado, o teste usa o valor correto e o
comentário registra o valor do gabarito e o motivo.
Tolerância: 1% do valor ou meia unidade da última casa do gabarito.
"""
import math
import pytest

from modelos import mm1, mms, mm1k, mmsk, mm1n, mmsn, mg1
from modelos.utils import resolve_mm1
from modelos.prioridades import (calcular_nao_preemptivo as nao_preemp,
                                 calcular_preemptivo as preemp,
                                 calcular_mg1_prioridade as mg1_prio)


# ── helpers ───────────────────────────────────────────────────────────────────
def r_mm1(lam, mu):
    return mm1.calcular(lam, mu, lam / mu)

def pW(lam, mu, t):                       # M/M/1: P(W > t)
    return math.exp(-mu * (1 - lam / mu) * t)

def pWq(lam, mu, t):                      # M/M/1: P(Wq > t)
    return lam / mu * pW(lam, mu, t)

def poisson(a, x):
    return math.exp(-a) * a ** x / math.factorial(x)

def mms_soma_Pn(lam, mu, s, ate):         # Σ Pn, n = 0..ate
    P0 = mms.calcular(lam, mu, s)["P0"]
    return sum(mms.calcular_Pn(lam, mu, s, P0, n) for n in range(ate + 1))

def mms_PWq(lam, mu, s, t):
    r = mms.calcular(lam, mu, s)
    return mms.calcular_PWqT(lam, mu, s, r["P0"], r["rho"], t)

def mms_PW(lam, mu, s, t):
    r = mms.calcular(lam, mu, s)
    return mms.calcular_PWT(lam, mu, s, r["P0"], r["rho"], t)

def resolve(**kw):
    a = dict(lam=None, mu=None, rho=None, tmc=None, tms=None,
             W_in=None, Wq_in=None, L_in=None, Lq_in=None)
    a.update(kw)
    return resolve_mm1(**a)

def bisect(f, a, b):
    for _ in range(200):
        m = (a + b) / 2
        if (f(a) > 0) == (f(m) > 0): a = m
        else: b = m
    return (a + b) / 2


# ── casos: (id, valor calculado, gabarito como texto) ─────────────────────────
CASOS = []
def caso(id_, valor, gab):
    CASOS.append(pytest.param(valor, gab, id=id_))


# ═════ Lista M/M/s (inclui M/M/1) ═════════════════════════════════════════════
r = r_mm1(12, 16)
caso("mms-1a W", r["W"], "0,25");  caso("mms-1b P0", r["P0"], "0,25")
caso("mms-1c P(n<=4)", 1 - .75 ** 5, "0,7627")
caso("mms-1d Lq", r["Lq"], "2,25"); caso("mms-1e Wq", r["Wq"], "0,1875"); caso("mms-1f L", r["L"], "3")
caso("mms-1g P(W>20d)", pW(12, 16, 20 / 30), "0,069")
caso("mms-1h P(Wq>15d)", pWq(12, 16, 15 / 30), "0,1015")

lam, mu, _ = resolve(rho=0.8, Wq_in=0.25); r = r_mm1(lam, mu)
caso("mms-2a W", r["W"], "0,3125")          # gabarito 9,375 = 0,3125 × 30 (conversão de unidade)
caso("mms-2b Lq", r["Lq"], "3,2"); caso("mms-2c L", r["L"], "4"); caso("mms-2d P0", r["P0"], "0,20")
caso("mms-2e P(W>30min)", pW(lam, mu, .5), "0,2019")
caso("mms-2f P(Wq>15min)", pWq(lam, mu, .25), "0,3595")
caso("mms-2g Poisson 10 cheg.", poisson(lam, 10), "0,0898")
caso("mms-2h Poisson 12 atend.", poisson(mu, 12), "0,066")
caso("mms-2i P10", r["P0"] * .8 ** 10, "0,0215")

lam, mu, rho = resolve(Lq_in=3.2, W_in=0.5)
caso("mms-3 P(n<6)", 1 - rho ** 6, "0,7378")

caso("mms-4 W+1,5 min", r_mm1(1, 3)["W"] + 1.5, "2")   # chega a tempo: 2 ≤ 2

r = r_mm1(3, 4)
caso("mms-5a Lq", r["Lq"], "2,25"); caso("mms-5b L", r["L"], "3")
caso("mms-5c Wq", r["Wq"], "0,75"); caso("mms-5d W", r["W"], "1")
caso("mms-5e P6", r["P0"] * .75 ** 6, "0,0445")
caso("mms-5g P(W>2)", pW(3, 4, 2), "0,1353"); caso("mms-5h P(Wq>1,5)", pWq(3, 4, 1.5), "0,1673")

lam, _, _ = resolve(mu=5, Wq_in=0.8); r = r_mm1(lam, 5)
caso("mms-6a lam", lam, "4"); caso("mms-6b Lq", r["Lq"], "3,2"); caso("mms-6c L", r["L"], "4")
caso("mms-6d W", r["W"], "1")
caso("mms-6e P(W>1)", pW(4, 5, 1), "0,3679"); caso("mms-6f P(Wq>0,8)", pWq(4, 5, .8), "0,3595")

for s, gab in [(1, ["0,6667", "2", "1,3333", "0,3333", "0,2962", "0,6667", "1", "0,404", "0,3679"]),
               (2, ["0,3333", "0,75", "0,0833", "0,5", "0,0556", "0,0417", "0,375", "0,023", "0,0655"])]:
    r = mms.calcular(2, 3, s)
    vals = [r["rho"], r["L"], r["Lq"], r["P0"], 1 - mms_soma_Pn(2, 3, s, 2), r["Wq"], r["W"],
            mms_PWq(2, 3, s, .5), mms_PW(2, 3, s, 1)]
    for item, v, g in zip("abcdefghi", vals, gab):
        caso(f"mms-7{item} s={s}", v, g)

r = mms.calcular(40, 30, 2)
caso("mms-8 Lq modelo M/M/2", r["Lq"], "1,0667")  # gabarito 0,667 usa o Wq observado (1 min), não o modelo
caso("mms-8 Lq com Wq observado", 40 * (1 / 60), "0,667")

caso("mms-9 Wq s=1 (min)", mms.calcular(5, 7, 1)["Wq"] * 60, "21,43")  # > 5 min
caso("mms-9 Wq s=2 (min)", mms.calcular(5, 7, 2)["Wq"] * 60, "1,25")   # ≤ 2 min → 2 atendentes

lam, mu, _ = resolve(rho=.75, Wq_in=2.5); r = r_mm1(lam, mu)
caso("mms-10a L", r["L"], "3"); caso("mms-10a W", r["W"], "3,333")
caso("mms-10b mu", lam + 1 / 2, "1,4")
caso("mms-10c P(n>=4) mu=1,4", (lam / 1.4) ** 4, "0,1708")   # gabarito chama de "menos de 4"; 17,08% é P(n≥4)
caso("mms-10d mu", lam / .15 ** .25, "1,4462")

caso("mms-11 P(n<=4)", 1 - .5 ** 5, "0,97")
caso("mms-12 P(n<=1)", 1 - (10 / 15) ** 2, "0,5556")  # gabarito 0,33 = P0; "ninguém esperando" = P0+P1

for item, mu_, gab in [("a", 30, ["2", "6", "4", "1,333", "0,3333", "0,2222", "0,1481", "0,2897", "0,3114"]),
                       ("c", 40, ["1", "3", "1,5", "0,5", "0,5", "0,25", "0,125", "0,0944", "0,0970"])]:
    r = r_mm1(20, mu_); p = 20 / mu_
    vals = [r["L"], r["W"] * 60, r["Wq"] * 60, r["Lq"], r["P0"], r["P0"] * p, r["P0"] * p * p,
            pWq(20, mu_, 5 / 60), pW(20, mu_, 7 / 60)]
    for nome, v, g in zip(["L", "W", "Wq", "Lq", "P0", "P1", "P2", "P(Wq>5)", "P(W>7)"], vals, gab):
        caso(f"mms-13{item} {nome}", v, g)

for id_, (l, m, s, nq, t), gab in [
        ("mms-14a", (10, 20, 1, 4, .5), ["0,5", "0,984", "0,9966"]),
        ("mms-14b", (15, 20, 1, 4, .5), ["2,25", "0,822", "0,9384"]),
        ("mms-14c", (25, 20, 2, 4, .5), ["0,8013", "0,9542", "0,9997"]),  # gabarito 0,927 somou só até n=5; nq≤4 com s=2 é n≤6
        ("mms-15a", (2, 1, 4, 5, 5), ["0,1739", "0,997", "0,9999"]),
        ("mms-15b", (3, 1, 4, 5, 5), ["1,5283", "0,909", "0,9966"])]:
    vals = [mms.calcular(l, m, s)["Lq"], mms_soma_Pn(l, m, s, s + nq), 1 - mms_PWq(l, m, s, t)]
    for nome, v, g in zip(["Lq", "P(nq<=lim)", "P(Wq<=t)"], vals, gab):
        caso(f"{id_} {nome}", v, g)
caso("mms-15c s=5 Lq<=1", mms.calcular(3, 1, 5)["Lq"], "0,3542")

# ═════ Slides M/M/1 e M/M/s ═══════════════════════════════════════════════════
r = r_mm1(3, 4)
for nome, v, g in [("P0", r["P0"], "0,25"), ("L", r["L"], "3"), ("Lq", r["Lq"], "2,25"),
                   ("W", r["W"], "1"), ("Wq min", r["Wq"] * 60, "45"), ("g lam", 4 - 1 / 1.25, "3,2")]:
    caso(f"slide-mm1-ex2 {nome}", v, g)
r = mms.calcular(.6, .5, 3)
for nome, v, g in [("rho", r["rho"], "0,4"), ("L", r["L"], "1,29"), ("Lq", r["Lq"], "0,094"),
                   ("P0", r["P0"], "0,294"), ("P(n>5)", 1 - mms_soma_Pn(.6, .5, 3, 5), "0,0091"),
                   ("Wq", r["Wq"], "0,157"), ("W", r["W"], "2,16"),
                   ("P(W>3)", mms_PW(.6, .5, 3, 3), "0,2506"), ("P(Wq>2)", mms_PWq(.6, .5, 3, 2), "0,0233")]:
    caso(f"slide-mms-ex2 {nome}", v, g)

# ═════ Lista M/M/s/K e slides ═════════════════════════════════════════════════
r = mm1k.calcular(2, 4, 5)
for nome, g in [("P0", "0,5079"), ("L", "0,9048"), ("Lq", "0,4127"), ("W", "0,4597"), ("Wq", "0,2097")]:
    caso(f"mmsk-1 {nome}", r[nome], g)
caso("mmsk-1d P4", mm1k.calcular_Pn(r["P0"], r["rho"], 4, 5), "0,03175")
r = mm1k.calcular(1, 4 / 3, 4)
caso("mmsk-2a L", r["L"], "1,4443"); caso("mmsk-2b P4", r["PK"], "0,1037"); caso("mmsk-2c Wq", r["Wq"], "0,8614")
r = mm1k.calcular(.25, 1 / 3, 4)
caso("mmsk-3a Lq", r["Lq"], "0,7721"); caso("mmsk-3b Wq", r["Wq"], "3,4457"); caso("mmsk-3c P4", r["PK"], "0,1037")
# ex. 4 e 5: o gabarito usou K = 4 (o enunciado sugere K = 5); com K = 4 bate exatamente
r = mmsk.calcular(.25, 1 / 3, 2, 4)
caso("mmsk-4d Lq K=4", r["Lq"], "0,0848"); caso("mmsk-4e Wq K=4", r["Wq"], "0,3455"); caso("mmsk-4f PK K=4", r["PK"], "0,0182")
r = mmsk.calcular(1, 4 / 3, 2, 4)
caso("mmsk-5d L K=4", r["L"], "0,8212"); caso("mmsk-5e PK K=4", r["PK"], "0,0182"); caso("mmsk-5f Wq K=4", r["Wq"], "0,0864")
r = mm1k.calcular(3, 4, 4)
caso("mmsk-6a Lq", r["Lq"], "0,7721"); caso("mmsk-6b L", r["L"], "1,4443")
caso("mmsk-6c W", r["W"], "0,5371"); caso("mmsk-6d Wq", r["Wq"], "0,2871")
caso("mmsk-6e Wq s=2 K=4", mmsk.calcular(3, 4, 2, 4)["Wq"], "0,0288")
r = mm1k.calcular(3, 4, 5)
for nome, g in [("P0", "0,3041"), ("L", "1,7009"), ("Lq", "1,005"), ("W", "0,6111"), ("Wq", "0,3611")]:
    caso(f"slide-mm1k-ex2 {nome}", r[nome], g)
caso("slide-mm1k-ex2 P4", mm1k.calcular_Pn(r["P0"], r["rho"], 4, 5), "0,09623")
r = mmsk.calcular(1, 1 / 6, 3, 7)
for nome, g in [("P0", "0,00088"), ("L", "6,0631"), ("Lq", "3,0920"), ("W", "12,2442"), ("Wq", "6,2439")]:
    caso(f"slide-mm3-7 {nome}", r[nome], g)
caso("slide-mm3-7 bloqueados/h", 60 * r["PK"], "30,29")

# ═════ Lista M/M/s/N e slides ═════════════════════════════════════════════════
r = mm1n.calcular(1 / 200, 1 / 10, 10)
for nome, g in [("P0", "0,5380"), ("Lq", "0,2972"), ("L", "0,7593"), ("Wq", "6,4330"), ("W", "16,4330")]:
    caso(f"mmsn-1 {nome}", r[nome], g)
caso("mmsn-1 CT/dia", 8 * (30 * r["L"] + 10 * (1 - r["P0"])), "219,192")
# ex. 2: gabarito tem os valores certos com as letras trocadas
r = mm1n.calcular(1 / 30, .15, 6)
caso("mmsn-2 W", r["W"], "17,2906"); caso("mmsn-2 Wq", r["Wq"], "10,6239")
caso("mmsn-2 L", r["L"], "2,1937"); caso("mmsn-2 Lq", r["Lq"], "1,3479")
caso("mmsn-2c P4", mm1n.calcular_Pn(1 / 30, .15, 6, r["P0"], 4), "0,1353")
r = mm1n.calcular(.1, .125, 2)
for nome, g in [("P0", "0,2577"), ("L", "1,072"), ("Lq", "0,330"), ("W", "11,556"), ("Wq", "3,556")]:
    caso(f"mmsn-3 {nome}", r[nome], g)
caso("mmsn-3c ocupado", 1 - r["P0"], "0,7423"); caso("mmsn-3d operando", (2 - r["L"]) / 2, "0,464")
r = mm1n.calcular(1 / 9, .5, 3)
caso("mmsn-4a L", r["L"], "0,7181"); caso("mmsn-4b W", r["W"], "2,832")
caso("mmsn-4c ocupado", 1 - r["P0"], "0,5071")   # gabarito 0,667 = Nλ/μ, não é fração de tempo ocupado
caso("mmsn-4d L s=2", mmsn.calcular(1 / 9, .5, 2, 3)["L"], "0,5528")
r = mm1n.calcular(.1, .5, 4)
caso("mmsn-5a operando", 4 - r["L"], "3,0082")
# 5b (478,672) e 5c (270,336): nenhuma fórmula de custo reproduz o gabarito — não testados
r = mmsn.calcular(.01, .1, 2, 4)
for nome, g in [("P0", "0,6820"), ("L", "0,3677"), ("Lq", "0,0045"), ("W", "10,1239"), ("Wq", "0,1239")]:
    caso(f"mmsn-6 {nome}", r[nome], g)
caso("mmsn-6c 1-P0", 1 - r["P0"], "0,3180")
# 6d (0,8184): não reproduzido; (N−L)/N = 0,908 — não testado
r = mm1n.calcular(1 / 30, 1 / 3, 5)
caso("slide-mmn-ex2 s=1 operando", 5 - r["L"], "4,360"); caso("slide-mmn-ex2 s=1 W", r["W"], "4,400")
caso("slide-mmn-ex2 s=1 ocioso", r["P0"], "0,5640")
r = mmsn.calcular(1 / 30, 1 / 3, 2, 5)
caso("slide-mmn-ex2 s=2 operando", 5 - r["L"], "4,535"); caso("slide-mmn-ex2 s=2 W", r["W"], "3,075")
caso("slide-mmn-ex2 s=2 algum livre", r["P_livre"], "0,9279")

# ═════ Lista M/G/1 e prioridades ══════════════════════════════════════════════
for sg, gab in [(4, ["3,2", "4", "16", "20"]), (3, ["2,5", "3,3", "12,5", "16,5"]),
                (2, ["2", "2,8", "10", "14"]), (1, ["1,7", "2,5", "8,5", "12,5"]), (0, ["1,6", "2,4", "8", "12"])]:
    r = mg1.calcular(.2, .25, sg ** 2)
    for nome, g in zip(["Lq", "L", "Wq", "W"], gab):
        caso(f"mg1-1a sigma={sg} {nome}", r[nome], g)
caso("mg1-1b razão", mg1.calcular(.2, .25, 0)["Lq"] / mg1.calcular(.2, .25, 16)["Lq"], "0,5")
caso("mg1-1d aumento mu", bisect(lambda m: mg1.calcular(.2, m, 16)["Lq"] - 1.6, .21, 1) - .25, "0,05")
r = mg1.calcular(3, 4, 0)
for nome, g in [("Lq", "1,125"), ("L", "1,875"), ("Wq", "0,375"), ("W", "0,625"), ("rho", "0,75")]:
    caso(f"mg1-2 {nome}", r[nome], g)
r = mg1.calcular(3, bisect(lambda m: mg1.calcular(3, m, 0)["Lq"] - 2, 3.0001, 50), 0)
caso("mg1-3a L", r["L"], "2,830"); caso("mg1-3b Wq", r["Wq"], "0,667"); caso("mg1-3c W", r["W"], "0,943")
r = nao_preemp([2, 10], 20, 1)
for i, gab in enumerate([["0,067", "0,167", "0,033", "0,083"], ["0,833", "1,333", "0,083", "0,133"]]):
    for nome, g in zip(["Lq", "L", "Wq", "W"], gab):   # gabarito classe 2 Lq "0,083" é erro de digitação
        caso(f"mg1-4b classe{i + 1} {nome}", r[i][nome], g)
caso("mg1-4c Wq1/Wq2", r[0]["Wq"] / r[1]["Wq"], "0,4")
caso("mg1-4d horas/dia", 12 * 12 / 20, "7,2")
for s, mu_, gab in [(1, 6, [["0,4167", "0,75", "0,208", "0,375"], ["3,75", "4,25", "1,25", "1,417"]]),
                    (2, 3, [["0,379", "1,045", "0,189", "0,523"], ["3,409", "4,409", "1,136", "1,47"]])]:
    r = nao_preemp([2, 3], mu_, s)
    for i in range(2):
        for nome, g in zip(["Lq", "L", "Wq", "W"], gab[i]):
            caso(f"mg1-5 s={s} classe{i + 1} {nome}", r[i][nome], g)
caso("mg1-6a FCFS W", r_mm1(8, 10)["W"], "0,5")
for i, g in enumerate(["0,2", "0,35", "1,1"]):
    caso(f"mg1-6b W{i + 1}", nao_preemp([2, 4, 2], 10, 1)[i]["W"], g)
for i, g in enumerate(["0,125", "0,3125", "1,25"]):
    caso(f"mg1-6c W{i + 1}", preemp([2, 4, 2], 10, 1)[i]["W"], g)
for nome, f, s, gab in [("com s=1", preemp, 1, ["0,011", "0,080", "0,867"]),
                        ("com s=2", preemp, 2, ["0,00009", "0,00289", "0,05493"]),
                        ("sem s=1", nao_preemp, 1, ["0,230", "0,276", "0,800"]),
                        ("sem s=2", nao_preemp, 2, ["0,028", "0,031", "0,045"])]:
    r = f([.1, .4, 1.5], 3, s)
    for i, g in enumerate(gab):
        caso(f"mg1-7 {nome} Wq{i + 1}", r[i]["Wq"], g)

# ═════ Slides M/G/1 e prioridades ═════════════════════════════════════════════
r, r0 = mg1.calcular(4, 6, 1 / 36), mg1.calcular(4, 6, 0)
caso("slide-mg1-ex1 Lq exp", r["Lq"], "1,3333"); caso("slide-mg1-ex1 Lq const", r0["Lq"], "0,6667")
caso("slide-mg1-ex1 razão", r0["Lq"] / r["Lq"], "0,5")
r, r0 = mg1.calcular(25, 40, 1 / 1600), mg1.calcular(25, 40, 0)
for nome, g in [("Lq", "1,042"), ("L", "1,667"), ("Wq", "0,042"), ("W", "0,067")]:
    caso(f"slide-mg1-ex2a {nome}", r[nome], g)
for nome, g in [("Lq", "0,521"), ("L", "1,146"), ("Wq", "0,021"), ("W", "0,046")]:
    caso(f"slide-mg1-ex2b {nome}", r0[nome], g)
caso("slide-mg1-ex2c razão", r0["Lq"] / r["Lq"], "0,5")
caso("slide-mg1-ex2d segundos",
     bisect(lambda t: mg1.calcular(25, 3600 / t, (t / 3600) ** 2)["Lq"] - r0["Lq"], 1, 140), "73")
r = mg1_prio([10, 5], [1 / 20, 1 / 15], [1 / 1800, 1 / 1800])
caso("slide-prio-ex2 Wq1", r[0]["Wq"], "0,06"); caso("slide-prio-ex2 Wq2", r[1]["Wq"], "0,33")
caso("slide-prio-ex2 W1", r[0]["W"], "0,11"); caso("slide-prio-ex2 W2", r[1]["W"], "0,40")
r = nao_preemp([10, 20], 7.5, 5)
caso("slide-prio-ex3 Wq1", r[0]["Wq"], "0,0201"); caso("slide-prio-ex3 Wq2", r[1]["Wq"], "0,1007")


# ── teste ─────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("valor, gabarito", CASOS)
def test_material(valor, gabarito):
    esperado = float(gabarito.replace(",", "."))
    casas = len(gabarito.split(",")[1]) if "," in gabarito else 0
    tol = max(0.01 * abs(esperado), 0.6 * 10 ** -casas, 1e-6)
    assert valor == pytest.approx(esperado, abs=tol)
