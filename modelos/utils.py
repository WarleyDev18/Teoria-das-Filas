"""
Funções utilitárias compartilhadas entre todos os modelos.
"""
import math
import streamlit as st


# ── Chaves de campos de TEXTO (text_input) — recebem "" ao limpar ─────────────
_CHAVES_TEXTO = [
    # inputs_basicos
    "lam", "mu", "rho", "tmc", "tms",
    "W_in", "Wq_in", "L_in", "Lq_in",
    # inputs_auxiliares
    "n_val", "t_val", "x_val", "fator",
    # específicos por modelo
    "s_mms", "s_mmsk", "s_mmsn",
    "K_mm1k", "K_mmsk",
    "N_mm1n", "N_mmsn",
    # M/G/1
    "sigma2_mg1", "sigma_mg1",
    # Prioridades — campos de texto
    "prio_mu",
]

# ── Chaves de widgets NÃO-TEXTO (radio, number_input) — deletadas ao limpar ───
# st.radio e st.number_input não aceitam "" como valor; precisam ser deletados
_CHAVES_DELETAR = [
    "prio_disc", "prio_s", "prio_k",
]

_PREFIXOS_DINAMICOS = ("prio_lambda_", "prio_es_", "prio_var_")


def botao_limpar():
    """
    Renderiza um botão 🗑️ Limpar campos na sidebar.
    Ao clicar:
      - campos text_input recebem "" (volta ao placeholder)
      - campos radio/number_input são deletados do session_state (volta ao default)
    """
    if st.sidebar.button("🗑️ Limpar campos", use_container_width=True):
        # Zera campos de texto
        for chave in _CHAVES_TEXTO:
            if chave in st.session_state:
                st.session_state[chave] = ""
        # Deleta campos radio/number_input
        for chave in _CHAVES_DELETAR:
            if chave in st.session_state:
                del st.session_state[chave]
        # Zera campos dinâmicos de prioridades (text_input em loop)
        for chave in list(st.session_state.keys()):
            if any(chave.startswith(p) for p in _PREFIXOS_DINAMICOS):
                st.session_state[chave] = ""
        st.rerun()


def safe(val):
    """
    Converte string para float, aceitando vírgula decimal e frações ("1/30").
    Retorna None se vazio; avisa na tela e retorna None se inválido.
    """
    if val is None:
        return None
    texto = str(val).replace(",", ".").replace(" ", "")
    if texto == "":
        return None
    try:
        num, _, den = texto.partition("/")
        v = float(num) / float(den) if den else float(num)
        if math.isnan(v) or math.isinf(v):
            raise ValueError
        return v
    except (ValueError, ZeroDivisionError):
        st.warning(f"⚠️ \"{val}\" não é um número válido — campo ignorado. "
                   "Use números como 0,25 ou frações como 1/30.")
        return None


def fmt(x, d=4):
    """Formata número com vírgula decimal, removendo zeros à direita."""
    if x is None:
        return "—"
    return f"{x:.{d}f}".rstrip("0").rstrip(".").replace(".", ",")


def fmtp(x, d=4):
    """Formata como percentual."""
    if x is None:
        return "—"
    return f"{x * 100:.{d}f}%".replace(".", ",")


def render_parametros(lam, mu, rho):
    """Exibe bloco de parâmetros resolvidos."""
    st.markdown("### Parâmetros resolvidos")
    c1, c2, c3 = st.columns(3)
    c1.metric("λ", fmt(lam))
    c2.metric("μ", fmt(mu))
    c3.metric("ρ", fmt(rho))
    st.caption("Tempos (W, Wq) na mesma unidade de tempo de λ e μ.")


def inputs_basicos():
    """
    Renderiza os campos de entrada comuns a todos os modelos.
    Retorna dicionário com os valores inseridos.
    """
    st.markdown("### Entradas")
    st.caption("Preencha o que o exercício fornece. Deixe em branco o restante. "
               "Aceita vírgula (0,25) e frações (1/30).")
    st.info("⏱️ **Unidades:** use a mesma unidade de tempo em tudo. Se λ e μ são "
            "**por hora**, então TMC, TMS, W, Wq e t estão em **horas** — e os "
            "resultados também saem em horas.")

    col1, col2 = st.columns(2)
    with col1:
        lam   = st.text_input("λ — taxa de chegada",                       placeholder="ex: 4",     key="lam")
        mu    = st.text_input("μ — taxa de atendimento",                    placeholder="ex: 5",     key="mu")
        rho   = st.text_input("ρ — taxa de utilização",                     placeholder="ex: 0.8",   key="rho")
        tmc   = st.text_input("TMC — tempo médio entre chegadas (λ=1/TMC)", placeholder="ex: 15",    key="tmc")
        tms   = st.text_input("TMS — tempo médio de serviço (μ=1/TMS)",     placeholder="ex: 12",    key="tms")
    with col2:
        W_in  = st.text_input("W  — tempo médio no sistema",                placeholder="ex: 18.75", key="W_in")
        Wq_in = st.text_input("Wq — tempo médio na fila",                   placeholder="ex: 15",    key="Wq_in")
        L_in  = st.text_input("L  — número médio no sistema",               placeholder="ex: 4",     key="L_in")
        Lq_in = st.text_input("Lq — número médio na fila",                  placeholder="ex: 3.2",   key="Lq_in")

    return dict(lam=safe(lam), mu=safe(mu), rho=safe(rho),
                tmc=safe(tmc), tms=safe(tms),
                W_in=safe(W_in), Wq_in=safe(Wq_in),
                L_in=safe(L_in), Lq_in=safe(Lq_in))


def inputs_auxiliares(com_n=True, com_t=True, com_x=True, com_fator=True):
    """Renderiza campos auxiliares opcionais."""
    st.markdown("---")
    st.markdown("**Auxiliares opcionais**")

    cols = []
    if com_n: cols.append("n")
    if com_t: cols.append("t")
    if com_x: cols.append("x")

    result = {}
    colunas = st.columns(len(cols)) if cols else []

    for i, nome in enumerate(cols):
        with colunas[i]:
            if nome == "n":
                result["n_val"] = safe(st.text_input(
                    "n — nº clientes", placeholder="ex: 10", key="n_val",
                    help="P(N=n), P(N>n), P(N≤n)"))
            elif nome == "t":
                result["t_val"] = safe(st.text_input(
                    "t — tempo de referência", placeholder="ex: 30", key="t_val",
                    help="P(W>t) e P(Wq>t)"))
            elif nome == "x":
                result["x_val"] = safe(st.text_input(
                    "x — valor Poisson", placeholder="ex: 10", key="x_val",
                    help="P(X=x)"))

    if com_fator:
        result["fator"] = safe(st.text_input(
            "Fator de conversão para Poisson (opcional)",
            placeholder="ex: 60 — se dados em /min e quer Poisson em /hora",
            key="fator"))

    return result


def resolve_mm1(lam, mu, rho, tmc, tms, W_in, Wq_in, L_in, Lq_in):
    """
    Infere λ e μ a partir de qualquer combinação válida de entradas.
    Fórmulas exclusivamente dos slides M/M/1.
    """
    if tmc is not None and tmc > 0 and lam is None:
        lam = 1 / tmc
    if tms is not None and tms > 0 and mu is None:
        mu = 1 / tms

    changed = True
    while changed:
        changed = False

        if lam is not None and mu is not None and rho is None:
            rho = lam / mu; changed = True
        if lam is not None and rho is not None and rho > 0 and mu is None:
            mu = lam / rho; changed = True
        if mu is not None and rho is not None and mu > 0 and lam is None:
            lam = mu * rho; changed = True

        if lam is not None and mu is None and W_in is not None and W_in > 0:
            mu = 1 / W_in + lam; changed = True
        if mu is not None and lam is None and W_in is not None and W_in > 0:
            lam = mu - 1 / W_in; changed = True

        if (rho is not None and Wq_in is not None and Wq_in > 0
                and lam is None and mu is None and 0 < rho < 1):
            mu = rho / (Wq_in * (1 - rho))
            lam = mu * rho; changed = True

        if (rho is not None and W_in is not None and W_in > 0
                and lam is None and mu is None and 0 < rho < 1):
            mu = 1 / (W_in * (1 - rho))
            lam = mu * rho; changed = True

        if lam is not None and mu is None and Wq_in is not None and Wq_in > 0:
            a = Wq_in; b = -(2 * lam * Wq_in + 1); c = lam
            disc = b ** 2 - 4 * a * c
            if disc >= 0:
                r1 = (-b + math.sqrt(disc)) / (2 * a)
                r2 = (-b - math.sqrt(disc)) / (2 * a)
                cand = r1 if r1 > lam else (r2 if r2 > lam else None)
                if cand is not None:
                    mu = cand; changed = True

        # μ e Wq: Wq = λ/(μ(μ−λ))  →  λ = Wq·μ² / (1 + Wq·μ)
        if mu is not None and lam is None and Wq_in is not None and Wq_in > 0:
            lam = Wq_in * mu ** 2 / (1 + Wq_in * mu); changed = True

        # Lq e W: μ = λ + 1/W e Lq = λ²·W/μ  →  W·λ² − Lq·λ − Lq/W = 0
        if (Lq_in is not None and Lq_in > 0 and W_in is not None and W_in > 0
                and lam is None and mu is None):
            lam = (Lq_in + math.sqrt(Lq_in ** 2 + 4 * Lq_in)) / (2 * W_in)
            mu = lam + 1 / W_in; changed = True

        if L_in is not None and W_in is not None and lam is None and W_in > 0:
            lam = L_in / W_in; changed = True
        if Lq_in is not None and Wq_in is not None and lam is None and Wq_in > 0:
            lam = Lq_in / Wq_in; changed = True
        if L_in is not None and lam is not None and mu is None and lam > 0:
            Wc = L_in / lam
            if Wc > 0:
                mu = 1 / Wc + lam; changed = True

        if (rho is not None and L_in is not None
                and lam is None and mu is None and 0 < rho < 1):
            lam = L_in * (1 - rho)
            if lam > 0: mu = lam / rho; changed = True
            else: lam = None

        if (rho is not None and Lq_in is not None
                and lam is None and mu is None and 0 < rho < 1):
            L_calc = Lq_in + rho
            lam = L_calc * (1 - rho)
            if lam > 0: mu = lam / rho; changed = True
            else: lam = None

    return lam, mu, rho


def check_estabilidade(lam, mu, rho=None):
    """
    Valida estabilidade do sistema.
    Retorna (estavel: bool, rho: float|None).
    """
    if lam is None or mu is None:
        return False, None
    if rho is None:
        rho = lam / mu
    return rho < 1, rho