# Sistema de doações do hemocentro
import ast
import csv
import os

ARQUIVO_DOACOES = "doacoes.txt"
ARQUIVO_EXPORTACAO = "doacoex.txt"
GRUPOS_SANGUINEOS = ["A", "B", "AB", "O"]


def carregar_doacoes():
    """Carrega registros no formato atual do arquivo de texto."""
    if not os.path.exists(ARQUIVO_DOACOES):
        return []

    try:
        with open(ARQUIVO_DOACOES, "r", encoding="utf-8", newline="") as arquivo:
            conteudo = arquivo.read()

        if not conteudo.strip():
            return []

        if conteudo.lstrip().startswith("["):
            registros = ast.literal_eval(conteudo)
            if isinstance(registros, list):
                return [
                    {
                        "numero": str(registro["numero"]),
                        "idade": registro.get("idade", ""),
                        "grupo": registro["grupo"],
                    }
                    for registro in registros
                    if isinstance(registro, dict)
                    and registro.get("numero") is not None
                    and registro.get("grupo") in GRUPOS_SANGUINEOS
                ]
            return []

        registros = []
        leitor = csv.DictReader(conteudo.splitlines(), delimiter=";")
        for linha in leitor:
            numero = (linha.get("numero") or "").strip()
            idade = (linha.get("idade") or "").strip()
            grupo = (linha.get("grupo") or "").strip()
            if numero.isdigit() and grupo in GRUPOS_SANGUINEOS:
                registros.append({"numero": numero, "idade": idade, "grupo": grupo})
        return registros
    except (OSError, SyntaxError, ValueError, TypeError) as erro:
        print("Não foi possível carregar as doações: {}".format(erro))
        return []


def salvar_doacoes(doacoes):
    try:
        with open(ARQUIVO_DOACOES, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(["numero", "idade", "grupo"])
            for doacao in doacoes:
                escritor.writerow([
                    doacao.get("numero", ""),
                    doacao.get("idade", ""),
                    doacao.get("grupo", ""),
                ])

        with open(ARQUIVO_EXPORTACAO, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            for doacao in doacoes:
                escritor.writerow([
                    doacao.get("numero", ""),
                    doacao.get("grupo", ""),
                ])
        return True
    except (OSError, TypeError) as erro:
        print("Não foi possível salvar as doações: {}".format(erro))
        return False


def ler_opcao(mensagem):
    try:
        return input(mensagem).strip()
    except KeyboardInterrupt:
        print("\nOperação interrompida.")
        return None
    except EOFError:
        return None


def cadastrar_grupo():
    while True:
        print("\n===== ESCOLHA O GRUPO SANGUÍNEO =====")
        for indice, grupo in enumerate(GRUPOS_SANGUINEOS, 1):
            print("{} - {}".format(indice, grupo))
        print("0 - Cancelar cadastro")

        opcao = ler_opcao("Escolha uma opção: ")
        if opcao is None or opcao == "0":
            return None
        if opcao.isdigit() and 1 <= int(opcao) <= len(GRUPOS_SANGUINEOS):
            return GRUPOS_SANGUINEOS[int(opcao) - 1]
        print("Opção inválida. Escolha um número de 1 a {} ou 0 para cancelar.".format(
            len(GRUPOS_SANGUINEOS)
        ))


def cadastrar_doacao(doacoes):
    print("\n===== CADASTRO DE DOAÇÃO =====")
    while True:
        numero = ler_opcao("Número do doador: ")
        if numero is None:
            print("Cadastro cancelado.")
            return
        if not numero.isdigit():
            print("Digite um número de doador válido.")
            continue
        if any(doacao.get("numero") == numero for doacao in doacoes):
            print("Esse número de doador já está cadastrado.")
            continue
        break

    while True:
        idade = ler_opcao("Idade do doador: ")
        if idade is None:
            print("Cadastro cancelado.")
            return
        if idade.isdigit() and 16 <= int(idade) <= 69:
            break
        print("Idade inválida. O doador deve ter entre 16 e 69 anos.")

    grupo = cadastrar_grupo()
    if grupo is None:
        print("Cadastro cancelado.")
        return

    doacoes.append({"numero": numero, "idade": int(idade), "grupo": grupo})
    if salvar_doacoes(doacoes):
        print("Doação do doador {} cadastrada e salva (grupo {}).".format(numero, grupo))


def listar_doacoes(doacoes):
    print("\n===== DOAÇÕES CADASTRADAS =====")
    if not doacoes:
        print("Ainda não há doações cadastradas.")
        return

    for numero, doacao in enumerate(doacoes, 1):
        idade = doacao.get("idade")
        idade_texto = "{} anos".format(idade) if idade not in (None, "") else "Idade não informada"
        print("{}. Doador {} | Idade: {} | Grupo {}".format(
            numero,
            doacao.get("numero", "Número não informado"),
            idade_texto,
            doacao.get("grupo", "Grupo não informado"),
        ))


def consultar_estatistica(doacoes):
    print("\n===== ESTATÍSTICAS =====")
    print("Total de doações cadastradas: {}".format(len(doacoes)))
    for grupo in GRUPOS_SANGUINEOS:
        quantidade = sum(1 for doacao in doacoes if doacao.get("grupo") == grupo)
        print("{}: {} doação(ões)".format(grupo, quantidade))

    doadores_com_idade = []
    for doacao in doacoes:
        try:
            idade = int(doacao.get("idade"))
            doadores_com_idade.append((idade, doacao))
        except (TypeError, ValueError):
            continue

    if doadores_com_idade:
        mais_novo = min(doadores_com_idade, key=lambda item: item[0])
        mais_velho = max(doadores_com_idade, key=lambda item: item[0])
        print("Doador mais novo: {} anos | Número {} | Grupo {}".format(
            mais_novo[0],
            mais_novo[1].get("numero", "Número não informado"),
            mais_novo[1].get("grupo", "Grupo não informado"),
        ))
        print("Doador mais velho: {} anos | Número {} | Grupo {}".format(
            mais_velho[0],
            mais_velho[1].get("numero", "Número não informado"),
            mais_velho[1].get("grupo", "Grupo não informado"),
        ))
    else:
        print("Não há idades válidas cadastradas para identificar os doadores mais novo e mais velho.")



def sair(doacoes):
    if salvar_doacoes(doacoes):
        print("\nTodos os registros foram salvos em '{}'. Até logo!".format(ARQUIVO_DOACOES))
    else:
        print("\nNão foi possível confirmar o salvamento dos registros. Até logo!")


def menu_principal():
    doacoes = carregar_doacoes()
    opcoes = {
        "1": cadastrar_doacao,
        "2": listar_doacoes,
        "3": consultar_estatistica,
    }

    while True:
        print("\n===== SISTEMA DE DOAÇÕES DO HEMOCENTRO =====")
        print("1 - Cadastrar doação")
        print("2 - Listar doações")
        print("3 - Consultar estatísticas")
        print("4 - Sair")

        opcao = ler_opcao("Escolha uma opção: ")
        if opcao == "4" or opcao is None:
            sair(doacoes)
            break
        if opcao in opcoes:
            opcoes[opcao](doacoes)
        else:
            print("Erro: opção inválida. Digite um número de 1 a 4.")


if __name__ == "__main__":
    menu_principal()
# Sistema de doações do hemocentro
import ast
import csv
import os

ARQUIVO_DOACOES = "doacoes.txt"
ARQUIVO_EXPORTACAO = "doacoex.txt"
GRUPOS_SANGUINEOS = ["A", "B", "AB", "O"]


def carregar_doacoes():
    """Carrega registros no formato atual do arquivo de texto."""
    if not os.path.exists(ARQUIVO_DOACOES):
        return []

    try:
        with open(ARQUIVO_DOACOES, "r", encoding="utf-8", newline="") as arquivo:
            conteudo = arquivo.read()

        if not conteudo.strip():
            return []

        if conteudo.lstrip().startswith("["):
            registros = ast.literal_eval(conteudo)
            if isinstance(registros, list):
                return [
                    {
                        "numero": str(registro["numero"]),
                        "idade": registro.get("idade", ""),
                        "grupo": registro["grupo"],
                    }
                    for registro in registros
                    if isinstance(registro, dict)
                    and registro.get("numero") is not None
                    and registro.get("grupo") in GRUPOS_SANGUINEOS
                ]
            return []

        registros = []
        leitor = csv.DictReader(conteudo.splitlines(), delimiter=";")
        for linha in leitor:
            numero = (linha.get("numero") or "").strip()
            idade = (linha.get("idade") or "").strip()
            grupo = (linha.get("grupo") or "").strip()
            if numero.isdigit() and grupo in GRUPOS_SANGUINEOS:
                registros.append({"numero": numero, "idade": idade, "grupo": grupo})
        return registros
    except (OSError, SyntaxError, ValueError, TypeError) as erro:
        print("Não foi possível carregar as doações: {}".format(erro))
        return []


def salvar_doacoes(doacoes):
    try:
        with open(ARQUIVO_DOACOES, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(["numero", "idade", "grupo"])
            for doacao in doacoes:
                escritor.writerow([
                    doacao.get("numero", ""),
                    doacao.get("idade", ""),
                    doacao.get("grupo", ""),
                ])

        with open(ARQUIVO_EXPORTACAO, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            for doacao in doacoes:
                escritor.writerow([
                    doacao.get("numero", ""),
                    doacao.get("grupo", ""),
                ])
        return True
    except (OSError, TypeError) as erro:
        print("Não foi possível salvar as doações: {}".format(erro))
        return False


def ler_opcao(mensagem):
    try:
        return input(mensagem).strip()
    except KeyboardInterrupt:
        print("\nOperação interrompida.")
        return None
    except EOFError:
        return None


def cadastrar_grupo():
    while True:
        print("\n===== ESCOLHA O GRUPO SANGUÍNEO =====")
        for indice, grupo in enumerate(GRUPOS_SANGUINEOS, 1):
            print("{} - {}".format(indice, grupo))
        print("0 - Cancelar cadastro")

        opcao = ler_opcao("Escolha uma opção: ")
        if opcao is None or opcao == "0":
            return None
        if opcao.isdigit() and 1 <= int(opcao) <= len(GRUPOS_SANGUINEOS):
            return GRUPOS_SANGUINEOS[int(opcao) - 1]
        print("Opção inválida. Escolha um número de 1 a {} ou 0 para cancelar.".format(
            len(GRUPOS_SANGUINEOS)
        ))


def cadastrar_doacao(doacoes):
    print("\n===== CADASTRO DE DOAÇÃO =====")
    while True:
        numero = ler_opcao("Número do doador: ")
        if numero is None:
            print("Cadastro cancelado.")
            return
        if not numero.isdigit():
            print("Digite um número de doador válido.")
            continue
        if any(doacao.get("numero") == numero for doacao in doacoes):
            print("Esse número de doador já está cadastrado.")
            continue
        break

    while True:
        idade = ler_opcao("Idade do doador: ")
        if idade is None:
            print("Cadastro cancelado.")
            return
        if idade.isdigit() and 16 <= int(idade) <= 69:
            break
        print("Idade inválida. O doador deve ter entre 16 e 69 anos.")

    grupo = cadastrar_grupo()
    if grupo is None:
        print("Cadastro cancelado.")
        return

    doacoes.append({"numero": numero, "idade": int(idade), "grupo": grupo})
    if salvar_doacoes(doacoes):
        print("Doação do doador {} cadastrada e salva (grupo {}).".format(numero, grupo))


def listar_doacoes(doacoes):
    print("\n===== DOAÇÕES CADASTRADAS =====")
    if not doacoes:
        print("Ainda não há doações cadastradas.")
        return

    for numero, doacao in enumerate(doacoes, 1):
        idade = doacao.get("idade")
        idade_texto = "{} anos".format(idade) if idade not in (None, "") else "Idade não informada"
        print("{}. Doador {} | Idade: {} | Grupo {}".format(
            numero,
            doacao.get("numero", "Número não informado"),
            idade_texto,
            doacao.get("grupo", "Grupo não informado"),
        ))


def consultar_estatistica(doacoes):
    print("\n===== ESTATÍSTICAS =====")
    print("Total de doações cadastradas: {}".format(len(doacoes)))
    for grupo in GRUPOS_SANGUINEOS:
        quantidade = sum(1 for doacao in doacoes if doacao.get("grupo") == grupo)
        print("{}: {} doação(ões)".format(grupo, quantidade))

    doadores_com_idade = []
    for doacao in doacoes:
        try:
            idade = int(doacao.get("idade"))
            doadores_com_idade.append((idade, doacao))
        except (TypeError, ValueError):
            continue

    if doadores_com_idade:
        mais_novo = min(doadores_com_idade, key=lambda item: item[0])
        mais_velho = max(doadores_com_idade, key=lambda item: item[0])
        print("Doador mais novo: {} anos | Número {} | Grupo {}".format(
            mais_novo[0],
            mais_novo[1].get("numero", "Número não informado"),
            mais_novo[1].get("grupo", "Grupo não informado"),
        ))
        print("Doador mais velho: {} anos | Número {} | Grupo {}".format(
            mais_velho[0],
            mais_velho[1].get("numero", "Número não informado"),
            mais_velho[1].get("grupo", "Grupo não informado"),
        ))
    else:
        print("Não há idades válidas cadastradas para identificar os doadores mais novo e mais velho.")



def sair(doacoes):
    if salvar_doacoes(doacoes):
        print("\nTodos os registros foram salvos em '{}'. Até logo!".format(ARQUIVO_DOACOES))
    else:
        print("\nNão foi possível confirmar o salvamento dos registros. Até logo!")


def menu_principal():
    doacoes = carregar_doacoes()
    opcoes = {
        "1": cadastrar_doacao,
        "2": listar_doacoes,
        "3": consultar_estatistica,
    }

    while True:
        print("\n===== SISTEMA DE DOAÇÕES DO HEMOCENTRO =====")
        print("1 - Cadastrar doação")
        print("2 - Listar doações")
        print("3 - Consultar estatísticas")
        print("4 - Sair")

        opcao = ler_opcao("Escolha uma opção: ")
        if opcao == "4" or opcao is None:
            sair(doacoes)
            break
        if opcao in opcoes:
            opcoes[opcao](doacoes)
        else:
            print("Erro: opção inválida. Digite um número de 1 a 4.")


if __name__ == "__main__":
    menu_principal()
# Sistema de doações do hemocentro
import ast
import csv
import os

ARQUIVO_DOACOES = "doacoes.txt"
ARQUIVO_EXPORTACAO = "doacoex.txt"
GRUPOS_SANGUINEOS = ["A", "B", "AB", "O"]


def carregar_doacoes():
    """Carrega registros no formato atual do arquivo de texto."""
    if not os.path.exists(ARQUIVO_DOACOES):
        return []

    try:
        with open(ARQUIVO_DOACOES, "r", encoding="utf-8", newline="") as arquivo:
            conteudo = arquivo.read()

        if not conteudo.strip():
            return []

        if conteudo.lstrip().startswith("["):
            registros = ast.literal_eval(conteudo)
            if isinstance(registros, list):
                return [
                    {
                        "numero": str(registro["numero"]),
                        "idade": registro.get("idade", ""),
                        "grupo": registro["grupo"],
                    }
                    for registro in registros
                    if isinstance(registro, dict)
                    and registro.get("numero") is not None
                    and registro.get("grupo") in GRUPOS_SANGUINEOS
                ]
            return []

        registros = []
        leitor = csv.DictReader(conteudo.splitlines(), delimiter=";")
        for linha in leitor:
            numero = (linha.get("numero") or "").strip()
            idade = (linha.get("idade") or "").strip()
            grupo = (linha.get("grupo") or "").strip()
            if numero.isdigit() and grupo in GRUPOS_SANGUINEOS:
                registros.append({"numero": numero, "idade": idade, "grupo": grupo})
        return registros
    except (OSError, SyntaxError, ValueError, TypeError) as erro:
        print("Não foi possível carregar as doações: {}".format(erro))
        return []


def salvar_doacoes(doacoes):
    try:
        with open(ARQUIVO_DOACOES, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(["numero", "idade", "grupo"])
            for doacao in doacoes:
                escritor.writerow([
                    doacao.get("numero", ""),
                    doacao.get("idade", ""),
                    doacao.get("grupo", ""),
                ])

        with open(ARQUIVO_EXPORTACAO, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            for doacao in doacoes:
                escritor.writerow([
                    doacao.get("numero", ""),
                    doacao.get("grupo", ""),
                ])
        return True
    except (OSError, TypeError) as erro:
        print("Não foi possível salvar as doações: {}".format(erro))
        return False


def ler_opcao(mensagem):
    try:
        return input(mensagem).strip()
    except KeyboardInterrupt:
        print("\nOperação interrompida.")
        return None
    except EOFError:
        return None


def cadastrar_grupo():
    while True:
        print("\n===== ESCOLHA O GRUPO SANGUÍNEO =====")
        for indice, grupo in enumerate(GRUPOS_SANGUINEOS, 1):
            print("{} - {}".format(indice, grupo))
        print("0 - Cancelar cadastro")

        opcao = ler_opcao("Escolha uma opção: ")
        if opcao is None or opcao == "0":
            return None
        if opcao.isdigit() and 1 <= int(opcao) <= len(GRUPOS_SANGUINEOS):
            return GRUPOS_SANGUINEOS[int(opcao) - 1]
        print("Opção inválida. Escolha um número de 1 a {} ou 0 para cancelar.".format(
            len(GRUPOS_SANGUINEOS)
        ))


def cadastrar_doacao(doacoes):
    print("\n===== CADASTRO DE DOAÇÃO =====")
    while True:
        numero = ler_opcao("Número do doador: ")
        if numero is None:
            print("Cadastro cancelado.")
            return
        if not numero.isdigit():
            print("Digite um número de doador válido.")
            continue
        if any(doacao.get("numero") == numero for doacao in doacoes):
            print("Esse número de doador já está cadastrado.")
            continue
        break

    while True:
        idade = ler_opcao("Idade do doador: ")
        if idade is None:
            print("Cadastro cancelado.")
            return
        if idade.isdigit() and 16 <= int(idade) <= 69:
            break
        print("Idade inválida. O doador deve ter entre 16 e 69 anos.")

    grupo = cadastrar_grupo()
    if grupo is None:
        print("Cadastro cancelado.")
        return

    doacoes.append({"numero": numero, "idade": int(idade), "grupo": grupo})
    if salvar_doacoes(doacoes):
        print("Doação do doador {} cadastrada e salva (grupo {}).".format(numero, grupo))


def listar_doacoes(doacoes):
    print("\n===== DOAÇÕES CADASTRADAS =====")
    if not doacoes:
        print("Ainda não há doações cadastradas.")
        return

    for numero, doacao in enumerate(doacoes, 1):
        idade = doacao.get("idade")
        idade_texto = "{} anos".format(idade) if idade not in (None, "") else "Idade não informada"
        print("{}. Doador {} | Idade: {} | Grupo {}".format(
            numero,
            doacao.get("numero", "Número não informado"),
            idade_texto,
            doacao.get("grupo", "Grupo não informado"),
        ))


def consultar_estatistica(doacoes):
    print("\n===== ESTATÍSTICAS =====")
    print("Total de doações cadastradas: {}".format(len(doacoes)))
    for grupo in GRUPOS_SANGUINEOS:
        quantidade = sum(1 for doacao in doacoes if doacao.get("grupo") == grupo)
        print("{}: {} doação(ões)".format(grupo, quantidade))

    doadores_com_idade = []
    for doacao in doacoes:
        try:
            idade = int(doacao.get("idade"))
            doadores_com_idade.append((idade, doacao))
        except (TypeError, ValueError):
            continue

    if doadores_com_idade:
        mais_novo = min(doadores_com_idade, key=lambda item: item[0])
        mais_velho = max(doadores_com_idade, key=lambda item: item[0])
        print("Doador mais novo: {} anos | Número {} | Grupo {}".format(
            mais_novo[0],
            mais_novo[1].get("numero", "Número não informado"),
            mais_novo[1].get("grupo", "Grupo não informado"),
        ))
        print("Doador mais velho: {} anos | Número {} | Grupo {}".format(
            mais_velho[0],
            mais_velho[1].get("numero", "Número não informado"),
            mais_velho[1].get("grupo", "Grupo não informado"),
        ))
    else:
        print("Não há idades válidas cadastradas para identificar os doadores mais novo e mais velho.")



def sair(doacoes):
    if salvar_doacoes(doacoes):
        print("\nTodos os registros foram salvos em '{}'. Até logo!".format(ARQUIVO_DOACOES))
    else:
        print("\nNão foi possível confirmar o salvamento dos registros. Até logo!")


def menu_principal():
    doacoes = carregar_doacoes()
    opcoes = {
        "1": cadastrar_doacao,
        "2": listar_doacoes,
        "3": consultar_estatistica,
    }

    while True:
        print("\n===== SISTEMA DE DOAÇÕES DO HEMOCENTRO =====")
        print("1 - Cadastrar doação")
        print("2 - Listar doações")
        print("3 - Consultar estatísticas")
        print("4 - Sair")

        opcao = ler_opcao("Escolha uma opção: ")
        if opcao == "4" or opcao is None:
            sair(doacoes)
            break
        if opcao in opcoes:
            opcoes[opcao](doacoes)
        else:
            print("Erro: opção inválida. Digite um número de 1 a 4.")


if __name__ == "__main__":
    menu_principal()
