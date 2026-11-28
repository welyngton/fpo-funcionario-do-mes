import itertools
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from funcionario_do_mes import DEP, DEPARTAMENTOS, FUNCIONARIOS, VAGAS, resolver, verificar  # noqa: E402


def produtividade(alocacao):
    f = {fu.nome: fu for fu in FUNCIONARIOS}
    return sum(f[n].produtividade[DEP[d]] for d, ns in alocacao.items() for n in ns)


def test_otimo_e_factivel():
    total, alocacao = resolver()
    assert total == 101
    assert produtividade(alocacao) == total
    assert verificar(alocacao) == []


def test_forca_bruta_confirma_otimo():
    """Enumera todas as alocações factíveis (pequeno o bastante para força bruta)."""
    nomes = [f.nome for f in FUNCIONARIOS]
    melhor = None
    for I in itertools.combinations(nomes, VAGAS["I"]):
        resto1 = [n for n in nomes if n not in I]
        for II in itertools.combinations(resto1, VAGAS["II"]):
            resto2 = [n for n in resto1 if n not in II]
            for III in itertools.combinations(resto2, VAGAS["III"]):
                resto3 = [n for n in resto2 if n not in III]
                for IV in itertools.combinations(resto3, VAGAS["IV"]):
                    aloc = dict(zip(DEPARTAMENTOS, (list(I), list(II), list(III), list(IV))))
                    if verificar(aloc):
                        continue
                    z = produtividade(aloc)
                    melhor = z if melhor is None else max(melhor, z)
    assert melhor == 101
