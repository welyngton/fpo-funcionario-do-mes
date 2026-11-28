# Funcionário do mês — FPO 2026/2 (Questão 39)

Resolução computacional da **Questão 39** da lista de exercícios de *Fundamentos em Pesquisa Operacional* (PPCA/UnB, 2026/2, Prof. Peng Yaohao): escolher quais funcionários promover a diretor, e em qual departamento, para **maximizar a produtividade total**, respeitando as ressalvas do enunciado.

O problema é modelado como **programação linear inteira binária** e resolvido com `scipy.optimize.milp` (solver HiGHS).

## Dados

| Funcionário | Formação | Tempo na empresa | I | II | III | IV |
|---|---|---|---:|---:|---:|---:|
| Wahid | Administração | 16 meses | 25 | 13 | 4 | 5 |
| Shnayim | Economia | 18 meses | 11 | 5 | −8 | 13 |
| Mbohapy | Administração | 6 meses | 15 | 8 | 9 | −6 |
| Ceithir | Contabilidade | 4 meses | 6 | 6 | 14 | 1 |
| Ammst | Economia | 10 meses | 3 | −2 | 3 | 8 |
| Gjashtë | Estatística | 12 meses | 2 | −10 | 5 | 9 |
| Dolughan | Contabilidade | 14 meses | 9 | 7 | 7 | 3 |
| Isishiyagalombili | Relações Internacionais | 8 meses | 4 | −5 | −9 | 12 |
| Bederatzi | Administração | 7 meses | 8 | 17 | 13 | 5 |
| Kymmenen | Estatística | 6 meses | 5 | 3 | 4 | 7 |

Vagas: **I** (estratégia etc.) = 3; **II** (ergonomia, liderança e motivação) = 1; **III** (integr(ação) social) = 2; **IV** (finanças e orçamento) = 2.

## Modelo

**Variáveis:** $x_{ij} \in \{0,1\}$, igual a 1 se o funcionário $i$ for promovido a diretor do departamento $j \in \{\mathrm{I},\mathrm{II},\mathrm{III},\mathrm{IV}\}$.

**Conjuntos:** $\mathcal{A}$ administradores, $\mathcal{C}$ contadores, $\mathcal{E}$ economistas, $\mathcal{S}$ estatísticos, $\mathcal{R}$ relações internacionais, $\mathcal{T}$ funcionários com 12 meses ou mais.

$$
\begin{aligned}
\text{Maximizar: } & Z = \sum_{i}\sum_{j} p_{ij}\,x_{ij} \\
\text{Sujeito a: } & \textstyle\sum_{j} x_{ij} \le 1 \quad \forall i && \text{(um cargo por pessoa)} \\
& \textstyle\sum_{i} x_{ij} = v_j \quad \forall j && \text{(vagas preenchidas)} \\
& x_{i,\mathrm{II}} = 0 \quad \forall i \notin \mathcal{A} && \text{(II só aceita administradores)} \\
& \textstyle\sum_{i \in \mathcal{C}} x_{i,\mathrm{I}} \le 1 && \text{(I: no máximo um contador)} \\
& x_{i,\mathrm{I}} = 0 \quad \forall i \notin \mathcal{T} && \text{(I: pelo menos 12 meses)} \\
& x_{\text{Wahid},j} + x_{\text{Shnayim},j} \le 1 \quad \forall j && \text{(desafetos separados)} \\
& \textstyle\sum_{i \in \mathcal{E}} x_{i,\mathrm{IV}} \ge 1 && \text{(IV: pelo menos um economista)} \\
& x_{r,\mathrm{III}} \le \textstyle\sum_{e \in \mathcal{S}} x_{e,\mathrm{III}} \quad \forall r \in \mathcal{R} && \text{(RI em III} \Rightarrow \text{estatístico em III)} \\
\text{Tal que: } & x_{ij} \in \{0,1\}
\end{aligned}
$$

A regra "se A então B" entre variáveis binárias vira $x_A \le x_B$. As proibições ("só aceita administradores", "12 meses") são impostas zerando o limite superior das variáveis correspondentes.

## Solução ótima

| Departamento | Diretores (produtividade) |
|---|---|
| I | Wahid (25), Dolughan (9), Gjashtë (2) |
| II | Bederatzi (17) |
| III | Ceithir (14), Mbohapy (9) |
| IV | Shnayim (13), Isishiyagalombili (12) |

**Produtividade total máxima: 101.** Ammst e Kymmenen não são promovidos.

Todas as ressalvas são atendidas. O Departamento II ficou com um administrador (Bederatzi). O Departamento I tem um único contador (Dolughan) e só diretores com 12 meses ou mais (16, 14 e 12). Wahid e Shnayim ficaram em departamentos diferentes. O Departamento IV tem um economista (Shnayim). O funcionário de RI foi para o IV, então a regra do estatístico no III não é acionada.

## Como executar

```bash
pip install -r requirements.txt
python funcionario_do_mes.py
```

Saída esperada:

```
Alocação ótima (produtividade de cada diretor):
  Departamento   I: Wahid (25), Gjashtë (2), Dolughan (9)
  Departamento  II: Bederatzi (17)
  Departamento III: Mbohapy (9), Ceithir (14)
  Departamento  IV: Shnayim (13), Isishiyagalombili (12)
  Não promovidos: Ammst, Kymmenen
Produtividade total máxima: 101
Ressalvas do enunciado: todas atendidas
```

## Testes

```bash
pip install pytest
python -m pytest -q
```

Os testes conferem a solução do solver e enumeram, por força bruta, todas as alocações factíveis, confirmando que 101 é de fato o máximo.
