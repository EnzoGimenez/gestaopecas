import sys
from typing import List, Tuple


class Peca:
    def __init__(self, id_peca: str, peso: float, cor: str, comprimento: float):
        self.id = str(id_peca)
        self.peso = float(peso)
        self.cor = str(cor).strip().lower()
        self.comprimento = float(comprimento)
        self.aprovada, self.motivo = self.avaliar()

    def avaliar(self) -> Tuple[bool, str]:
        if not (95 <= self.peso <= 105):
            return False, "Peso fora do padrão"
        if self.cor not in ["azul", "verde"]:
            return False, "Cor inválida"
        if not (10 <= self.comprimento <= 20):
            return False, "Comprimento fora do padrão"
        return True, "Aprovada"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "peso": self.peso,
            "cor": self.cor,
            "comprimento": self.comprimento,
            "aprovada": self.aprovada,
            "motivo": self.motivo,
        }

    def __repr__(self):
        status = "Aprovada" if self.aprovada else f"Reprovada ({self.motivo})"
        return f"Peca(id={self.id!r}, peso={self.peso}, cor={self.cor!r}, comp={self.comprimento}, {status})"


class Sistema:
    CAIXA_CAPACIDADE = 10

    def __init__(self):
        self.pecas: List[Peca] = []
        self.caixas: List[List[Peca]] = []
        self.caixa_atual: List[Peca] = []

    # operações que aceitam parâmetros (não usam input())
    def cadastrar_peca_obj(self, peca: Peca) -> None:
        """Cadastra uma peça já instanciada (útil para testes e modo batch)."""
        self.pecas.append(peca)
        if peca.aprovada:
            self._adicionar_a_caixa(peca)

    def cadastrar_peca(self, id_peca: str, peso: float, cor: str, comprimento: float) -> Peca:
        """Cria e cadastra uma peça a partir de valores primitivos."""
        p = Peca(id_peca, peso, cor, comprimento)
        self.cadastrar_peca_obj(p)
        return p

    def _adicionar_a_caixa(self, peca: Peca) -> None:
        self.caixa_atual.append(peca)
        if len(self.caixa_atual) >= self.CAIXA_CAPACIDADE:
            # fechar caixa
            self.caixas.append(self.caixa_atual)
            self.caixa_atual = []

    def listar_pecas(self) -> List[dict]:
        """Retorna lista de peças cadastradas como dicionários."""
        return [p.to_dict() for p in self.pecas]

    def remover_peca_por_id(self, id_peca: str) -> bool:
        """Remove a peça com o id informado. Retorna True se removida, False caso contrário."""
        for p in list(self.pecas):
            if p.id == str(id_peca):
                self.pecas.remove(p)
                # também remover da caixa atual ou caixas fechadas, se existir
                for caixa in list(self.caixas):
                    if p in caixa:
                        caixa.remove(p)
                if p in self.caixa_atual:
                    self.caixa_atual.remove(p)
                return True
        return False

    def listar_caixas_fechadas(self) -> List[Tuple[int, List[dict]]]:
        """Retorna lista com (índice, lista de peças) para caixas já fechadas."""
        resultado = []
        for i, caixa in enumerate(self.caixas, start=1):
            resultado.append((i, [p.to_dict() for p in caixa]))
        return resultado

    def gerar_relatorio(self) -> dict:
        aprovadas = [p for p in self.pecas if p.aprovada]
        reprovadas = [p for p in self.pecas if not p.aprovada]
        rel = {
            "total_aprovadas": len(aprovadas),
            "total_reprovadas": len(reprovadas),
            "motivos_reprovacao": [{"id": p.id, "motivo": p.motivo} for p in reprovadas],
            "caixas_utilizadas": len(self.caixas) + (1 if self.caixa_atual else 0),
            "pecas_por_caixa": [len(c) for c in self.caixas] + ([len(self.caixa_atual)] if self.caixa_atual else []),
        }
        return rel


# Interface interactiva (usada somente quando stdin for TTY)
def run_interactive():
    sistema = Sistema()
    while True:
        print("=== MENU ===")
        print("1. Cadastrar nova peça")
        print("2. Listar peças aprovadas/reprovadas")
        print("3. Remover peça cadastrada")
        print("4. Listar caixas fechadas")
        print("5. Gerar relatório final")
        print("0. Sair")
        try:
            opcao = input("Selecione: ")
        except (EOFError, OSError):
            print('\nEntrada não disponível. Saindo do modo interativo.')
            return

        if opcao == "1":
            try:
                id_peca = input("ID da peça: ")
                peso = float(input("Peso (g): "))
                cor = input("Cor: ")
                comprimento = float(input("Comprimento (cm): "))
            except Exception as e:
                print(f"Erro na leitura dos dados: {e}\n")
                continue
            p = sistema.cadastrar_peca(id_peca, peso, cor, comprimento)
            print(f"Peça cadastrada: {p}\n")
        elif opcao == "2":
            for d in sistema.listar_pecas():
                status = "Aprovada" if d["aprovada"] else f"Reprovada ({d['motivo']})"
                print(f"ID: {d['id']} | Peso: {d['peso']}g | Cor: {d['cor']} | Comp: {d['comprimento']}cm | {status}")
            print()
        elif opcao == "3":
            id_remove = input("ID da peça para remover: ")
            ok = sistema.remover_peca_por_id(id_remove)
            print("Peça removida!\n" if ok else "Peça não encontrada.\n")
        elif opcao == "4":
            caixas = sistema.listar_caixas_fechadas()
            if not caixas:
                print("Nenhuma caixa fechada ainda.\n")
            for idx, lista in caixas:
                print(f"Caixa {idx}: {len(lista)} peças")
            print()
        elif opcao == "5":
            rel = sistema.gerar_relatorio()
            print("\nRELATÓRIO FINAL:")
            print(f"Total aprovadas: {rel['total_aprovadas']}")
            print(f"Total reprovadas: {rel['total_reprovadas']}")
            for m in rel['motivos_reprovacao']:
                print(f"ID {m['id']} - Motivo: {m['motivo']}")
            print(f"Caixas utilizadas: {rel['caixas_utilizadas']}")
            print()
        elif opcao == "0":
            print("Saindo...")
            return
        else:
            print("Opção inválida.\n")


# Modo não interativo: simulação e testes automáticos
def automated_demo_and_tests():
    """Executa uma simulação com peças pré-definidas e pequenos testes (asserts).

    Este modo evita chamadas a input() e é seguro para execução em sandboxes.
    """
    sistema = Sistema()

    sample_pecas = [
        # aprovadas
        ("001", 100, "azul", 15),
        ("002", 95, "verde", 10),
        ("003", 105, "azul", 20),
        # reprovadas por peso
        ("004", 90, "azul", 15),
        # reprovadas por cor
        ("005", 100, "vermelho", 15),
        # reprovadas por comprimento
        ("006", 100, "verde", 9.9),
    ]

    for args in sample_pecas:
        sistema.cadastrar_peca(*args)

    rel = sistema.gerar_relatorio()

    # asserts (testes básicos)
    assert rel['total_aprovadas'] == 3, f"Esperado 3 aprovadas, obteve {rel['total_aprovadas']}"
    assert rel['total_reprovadas'] == 3, f"Esperado 3 reprovadas, obteve {rel['total_reprovadas']}"

    # testar remoção
    removed = sistema.remover_peca_por_id("005")
    assert removed is True
    rel2 = sistema.gerar_relatorio()
    assert rel2['total_reprovadas'] == 2, "Após remover 005, deveriam restar 2 reprovadas"

    # testar empacotamento: adicionar 10 peças aprovadas para forçar fechamento de caixa
    sistema = Sistema()
    for i in range(1, 11):
        sistema.cadastrar_peca(str(100 + i), 100, "azul", 15)
    rel3 = sistema.gerar_relatorio()
    assert rel3['caixas_utilizadas'] == 1, f"Deveria ter 1 caixa fechada, obteve {rel3['caixas_utilizadas']}"

    # impressões demonstrativas (seguras em não interativo)
    print("Automated demo concluída. Relatório de exemplo:")
    print(rel)
    print("Todos os testes automáticos passaram.\n")


def main(argv=None):
    argv = argv or sys.argv[1:]

    # Se usuário solicitou modo batch via argumento --batch, ou se stdin não é TTY,
    # executamos o demo automático e saímos. Isso evita tentar ler input() em
    # ambientes sem suporte.
    if (len(argv) > 0 and argv[0] == "--batch") or not sys.stdin.isatty():
        automated_demo_and_tests()
        return

    # caso contrário, entrar em modo interativo (terminal real)
    run_interactive()


if __name__ == "__main__":
    main()
