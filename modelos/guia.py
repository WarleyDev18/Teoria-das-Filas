"""
Guia rápido — quando usar cada modelo e pegadinhas comuns dos exercícios.
"""
import streamlit as st


def render():
    st.header("🧭 Guia rápido")
    st.caption("Quando usar cada modelo e as pegadinhas mais comuns dos exercícios.")

    st.markdown("### Qual modelo usar?")
    st.markdown("""
| O enunciado fala de… | Modelo |
|---|---|
| 1 atendente, fila sem limite, clientes "de fora" sem limite | **M/M/1** |
| vários atendentes (s) em paralelo, fila única sem limite | **M/M/s** |
| 1 atendente e **limite de lugares** (sala, buffer, vagas) — quem chega com o sistema cheio vai embora | **M/M/1/K** |
| vários atendentes **e** limite de lugares | **M/M/s/K** |
| **população fixa** que volta a pedir atendimento (ex.: N máquinas que quebram, 1 técnico) | **M/M/1/N** |
| população fixa e vários técnicos/atendentes | **M/M/s/N** |
| 1 atendente com tempo de serviço **não exponencial** (dado média e variância/desvio, ou tempo constante) | **M/G/1** |
| clientes de **classes diferentes**, uns passando na frente dos outros | **Prioridades** |
""")

    st.markdown("### Pegadinhas de λ, μ, TMC e TMS")
    st.markdown("""
- **Taxa × tempo.** λ e μ são *taxas* (clientes por unidade de tempo). TMC e TMS são *tempos*.
  - "Chega um cliente **a cada** 15 min" → é **TMC = 15** (ou λ = 1/15 por min = 4 por hora).
  - "Chegam 4 clientes **por** hora" → é **λ = 4**.
  - "O atendimento **leva** 12 min" → é **TMS = 12** (μ = 1/12 por min = 5 por hora).
  - "Atende 5 clientes **por** hora" → é **μ = 5**.
- **μ é por servidor.** Em M/M/s, "cada caixa atende 6 por hora" → μ = 6, e **não** 6·s.
- **Mesma unidade em tudo.** Se λ está por hora e o atendimento em minutos, converta antes (TMS = 12 min → `12/60` h).
- **Não preencha W, Wq, L ou Lq se já tem λ e μ.** Esses campos só servem para *descobrir* λ ou μ quando o enunciado não dá. Com λ e μ preenchidos, eles são ignorados.
""")

    st.markdown("### Pegadinhas por modelo")
    st.markdown("""
- **ρ no M/M/s** é λ/(s·μ), não λ/μ.
- **Estabilidade:** M/M/1, M/M/s e M/G/1 exigem ρ < 1. Com limite K ou população N o sistema
  sempre se estabiliza (ρ pode passar de 1).
- **K é a capacidade do sistema inteiro** (fila + quem está sendo atendido).
  "2 atendentes e 3 cadeiras de espera" → **K = 5**, não 3.
- **Na população finita, λ é por unidade.** "10 máquinas, cada uma quebra a cada 20 h" →
  **N = 10 e λ = 1/20**, e não λ = 10/20.
- **Com K ou N, use a taxa efetiva λ̄** (já calculada pelo app). Clientes perdidos por hora
  no M/M/s/K = λ·P(K).
- **M/G/1 — variância × desvio padrão.** σ² = desvio². A unidade é tempo², então converta o desvio
  *antes* de elevar ao quadrado: desvio de 5 min em horas → σ² = (5/60)². Serviço constante → σ² = 0.
  Serviço exponencial → σ = 1/μ.
- **Prioridades:** a classe 1 é a de maior prioridade. **Preemptivo** = interrompe quem está sendo
  atendido. **Não preemptivo** = espera terminar o atendimento atual.
""")

    st.markdown("### Pegadinhas de probabilidade")
    st.markdown("""
- **"Menos de n"** = P(N ≤ n−1); **"no máximo n"** = P(N ≤ n); **"mais de n"** = P(N > n);
  **"pelo menos n"** = P(N > n−1).
- **Na fila × no sistema.** "Esperar mais de t **na fila**" → P(Wq > t). "Ficar mais de t **no sistema**"
  (fila + atendimento) → P(W > t).
- **Sistema vazio × servidor ocioso.** P0 = sistema vazio. 1 − ρ = fração do tempo em que *cada*
  servidor fica parado. No M/M/1 são iguais, no M/M/s não.
- **"Probabilidade de ter que esperar" no M/M/s** = P(N ≥ s), e não 1 − P0. No app: informe
  n = s − 1 e leia P(N > n).
- **Nº de clientes na fila × no sistema.** "n clientes **na fila**" com s servidores ocupados = n + s
  clientes **no sistema**.
""")
