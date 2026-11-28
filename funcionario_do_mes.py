"""FPO 2026/2 (PPCA/UnB) - Questão 39: "Funcionário do mês".

Alocação de funcionários a vagas de diretor que maximiza a produtividade total,
formulada como programação linear inteira binária e resolvida com scipy.optimize.milp.

Uso:
    python funcionario_do_mes.py
"""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

DEPARTAMENTOS = ["I", "II", "III", "IV"]
VAGAS = {"I": 3, "II": 1, "III": 2, "IV": 2}


@dataclass(frozen=True)
class Funcionario:
    nome: str
    formacao: str
    meses: int
    produtividade: tuple  # (I, II, III, IV)


FUNCIONARIOS = [
    Funcionario("Wahid", "Administração", 16, (25, 13, 4, 5)),
    Funcionario("Shnayim", "Economia", 18, (11, 5, -8, 13)),
    Funcionario("Mbohapy", "Administração", 6, (15, 8, 9, -6)),
    Funcionario("Ceithir", "Contabilidade", 4, (6, 6, 14, 1)),
    Funcionario("Ammst", "Economia", 10, (3, -2, 3, 8)),
    Funcionario("Gjashtë", "Estatística", 12, (2, -10, 5, 9)),
    Funcionario("Dolughan", "Contabilidade", 14, (9, 7, 7, 3)),
    Funcionario("Isishiyagalombili", "Relações Internacionais", 8, (4, -5, -9, 12)),
    Funcionario("Bederatzi", "Administração", 7, (8, 17, 13, 5)),
    Funcionario("Kymmenen", "Estatística", 6, (5, 3, 4, 7)),
]

N, D = len(FUNCIONARIOS), len(DEPARTAMENTOS)
IDX = {f.nome: i for i, f in enumerate(FUNCIONARIOS)}
DEP = {d: j for j, d in enumerate(DEPARTAMENTOS)}


def var(i: int, j: int) -> int:
    """Índice da variável binária x[i, j] no vetor de decisão."""
    return D * i + j


def montar_modelo():
    """Retorna (c, restrições, limites) no formato do scipy.optimize.milp."""
    P = np.array([f.produtividade for f in FUNCIONARIOS], dtype=float)
    c = -P.flatten()  # milp minimiza: maximizar sum(p_ij x_ij) == minimizar -sum(p_ij x_ij)

    linhas, lb, ub = [], [], []

    def restricao(coefs: dict, minimo: float, maximo: float):
        linha = np.zeros(N * D)
        for (i, j), a in coefs.items():
            linha[var(i, j)] = a
        linhas.append(linha)
        lb.append(minimo)
        ub.append(maximo)

    # (1) cada funcionário assume no máximo um cargo
    for i in range(N):
        restricao({(i, j): 1 for j in range(D)}, 0, 1)

    # (2) todas as vagas de cada departamento são preenchidas
    for d, j in DEP.items():
        restricao({(i, j): 1 for i in range(N)}, VAGAS[d], VAGAS[d])

    # (3) Departamento I recebe no máximo um contador
    contadores = [i for i, f in enumerate(FUNCIONARIOS) if f.formacao == "Contabilidade"]
    restricao({(i, DEP["I"]): 1 for i in contadores}, 0, 1)

    # (4) Wahid e Shnayim não podem ficar no mesmo departamento
    for j in range(D):
        restricao({(IDX["Wahid"], j): 1, (IDX["Shnayim"], j): 1}, 0, 1)

    # (5) Departamento IV exige pelo menos um economista
    economistas = [i for i, f in enumerate(FUNCIONARIOS) if f.formacao == "Economia"]
    restricao({(i, DEP["IV"]): 1 for i in economistas}, 1, np.inf)

    # (6) RI no Departamento III => pelo menos um estatístico no Departamento III
    #     x[RI, III] <= sum_{e estatístico} x[e, III]
    ri = [i for i, f in enumerate(FUNCIONARIOS) if f.formacao == "Relações Internacionais"]
    estatisticos = [i for i, f in enumerate(FUNCIONARIOS) if f.formacao == "Estatística"]
    for r in ri:
        coefs = {(r, DEP["III"]): 1}
        coefs.update({(e, DEP["III"]): -1 for e in estatisticos})
        restricao(coefs, -np.inf, 0)

    # (7) e (8) proibições fixadas nos limites das variáveis
    superior = np.ones(N * D)
    for i, f in enumerate(FUNCIONARIOS):
        if f.formacao != "Administração":  # Departamento II só aceita administradores
            superior[var(i, DEP["II"])] = 0
        if f.meses < 12:                    # Departamento I exige 12+ meses de empresa
            superior[var(i, DEP["I"])] = 0

    restricoes = LinearConstraint(np.array(linhas), lb, ub)
    limites = Bounds(np.zeros(N * D), superior)
    return c, restricoes, limites


def resolver():
    """Resolve o modelo e devolve (produtividade_total, alocação {departamento: [nomes]})."""
    c, restricoes, limites = montar_modelo()
    res = milp(c, constraints=restricoes, integrality=np.ones(N * D), bounds=limites)
    if not res.success:
        raise RuntimeError(f"Sem solução ótima: {res.message}")
    x = np.round(res.x).astype(int).reshape(N, D)
    alocacao = {d: [FUNCIONARIOS[i].nome for i in range(N) if x[i, DEP[d]]] for d in DEPARTAMENTOS}
    return int(round(-res.fun)), alocacao


def verificar(alocacao: dict) -> list:
    """Confere as ressalvas do enunciado; devolve a lista de violações (vazia se tudo certo)."""
    f = {fu.nome: fu for fu in FUNCIONARIOS}
    erros = []
    nomes = [n for ns in alocacao.values() for n in ns]
    if len(nomes) != len(set(nomes)):
        erros.append("alguém recebeu dois cargos")
    for d, vagas in VAGAS.items():
        if len(alocacao[d]) != vagas:
            erros.append(f"departamento {d} com {len(alocacao[d])} de {vagas} vagas")
    if any(f[n].formacao != "Administração" for n in alocacao["II"]):
        erros.append("departamento II com não administrador")
    if sum(f[n].formacao == "Contabilidade" for n in alocacao["I"]) > 1:
        erros.append("departamento I com mais de um contador")
    if any(f[n].meses < 12 for n in alocacao["I"]):
        erros.append("departamento I com diretor de menos de 12 meses")
    if any({"Wahid", "Shnayim"} <= set(ns) for ns in alocacao.values()):
        erros.append("Wahid e Shnayim no mesmo departamento")
    if not any(f[n].formacao == "Economia" for n in alocacao["IV"]):
        erros.append("departamento IV sem economista")
    tem_ri = any(f[n].formacao == "Relações Internacionais" for n in alocacao["III"])
    tem_est = any(f[n].formacao == "Estatística" for n in alocacao["III"])
    if tem_ri and not tem_est:
        erros.append("RI no departamento III sem estatístico")
    return erros


def main():
    total, alocacao = resolver()
    f = {fu.nome: fu for fu in FUNCIONARIOS}
    print("Alocação ótima (produtividade de cada diretor):")
    for d in DEPARTAMENTOS:
        itens = ", ".join(f"{n} ({f[n].produtividade[DEP[d]]})" for n in alocacao[d])
        print(f"  Departamento {d:>3}: {itens}")
    promovidos = {n for ns in alocacao.values() for n in ns}
    print("  Não promovidos:", ", ".join(fu.nome for fu in FUNCIONARIOS if fu.nome not in promovidos))
    print(f"Produtividade total máxima: {total}")
    erros = verificar(alocacao)
    print("Ressalvas do enunciado:", "todas atendidas" if not erros else "; ".join(erros))


if __name__ == "__main__":
    main()
