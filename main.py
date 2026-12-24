"""AutoGitkeep: cria e remove arquivos .gitkeep automaticamente."""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime

GITKEEP = ".gitkeep"
PASTA_LOG = "logs"
ARQUIVO_LOG = "log.json"

# Pastas que nunca são percorridas
PASTAS_IGNORADAS = {".git", "node_modules", "venv", ".venv", "__pycache__"}


def usa_git(pasta):
    """Informa se a pasta está dentro de um repositório Git utilizável."""
    try:
        resultado = subprocess.run(
            ["git", "-C", pasta, "rev-parse", "--is-inside-work-tree"],
            capture_output=True,
        )
    except FileNotFoundError:
        return False
    return resultado.stdout.strip() == b"true"


def ignorados_pelo_git(pasta, nomes):
    """Retorna quais dos nomes, dentro da pasta, o .gitignore ignora."""
    entrada = b"".join(os.fsencode("./" + nome) + b"\0" for nome in nomes)
    resultado = subprocess.run(
        ["git", "-C", pasta, "check-ignore", "-z", "--stdin"],
        input=entrada,
        capture_output=True,
    )

    # 0: há itens ignorados; 1: nenhum item ignorado; outros valores: erro
    if resultado.returncode not in (0, 1):
        raise RuntimeError(os.fsdecode(resultado.stderr).strip())

    return {
        os.fsdecode(item)[2:]
        for item in resultado.stdout.split(b"\0")
        if item
    }


def processar(base, simular=False, registrar_log=True, ignorar=()):
    """Percorre a pasta base e ajusta os arquivos .gitkeep."""
    pastas_ignoradas = PASTAS_IGNORADAS | set(ignorar)
    respeitar_gitignore = usa_git(base)
    criados, removidos, avisos = [], [], []

    if not respeitar_gitignore:
        avisos.append(
            "Git indisponível nesta pasta: o .gitignore não será considerado."
        )

    for raiz, diretorios, arquivos in os.walk(base):
        na_raiz = raiz == base

        ignorados = set()
        if respeitar_gitignore:
            nomes = set(diretorios) | set(arquivos) | {GITKEEP}
            ignorados = ignorados_pelo_git(raiz, sorted(nomes))

        # Só conta como conteúdo aquilo que o Git consegue versionar
        tem_conteudo = any(
            nome != GITKEEP and nome not in ignorados for nome in arquivos
        ) or any(
            nome not in pastas_ignoradas and nome not in ignorados
            for nome in diretorios
        )

        # Define quais subpastas ainda serão percorridas
        diretorios[:] = sorted(
            nome
            for nome in diretorios
            if nome not in pastas_ignoradas
            and nome not in ignorados
            # Outros repositórios Git dentro deste não são alterados
            and not os.path.exists(os.path.join(raiz, nome, ".git"))
            # A pasta de histórico da raiz é reservada para o programa
            and not (registrar_log and na_raiz and nome == PASTA_LOG)
        )

        gitkeep = os.path.join(raiz, GITKEEP)
        existe = os.path.exists(gitkeep)
        relativo = os.path.relpath(gitkeep, base).replace(os.sep, "/")

        if tem_conteudo and existe:
            # Um .gitkeep com texto pode ter sido escrito de propósito
            if os.path.getsize(gitkeep) > 0:
                avisos.append(f"{relativo} não está vazio e foi mantido.")
                continue
            if not simular:
                os.remove(gitkeep)
            removidos.append(relativo)

        elif not tem_conteudo and not existe and not na_raiz:
            if GITKEEP in ignorados:
                avisos.append(f"{relativo} é ignorado pelo .gitignore.")
                continue
            if not simular:
                open(gitkeep, "x").close()
            criados.append(relativo)

    return criados, removidos, avisos


def salvar_log(base, criados, removidos):
    """Acrescenta um registro ao histórico em logs/log.json."""
    pasta = os.path.join(base, PASTA_LOG)
    arquivo = os.path.join(pasta, ARQUIVO_LOG)
    os.makedirs(pasta, exist_ok=True)

    historico = []
    if os.path.exists(arquivo):
        with open(arquivo, encoding="utf-8") as f:
            historico = json.load(f)
        if not isinstance(historico, list):
            raise ValueError("o conteúdo do arquivo não é uma lista")

    historico.append(
        {
            "data_hora": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "gitkeep_criados": criados,
            "gitkeep_removidos": removidos,
        }
    )

    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump(historico, f, indent=4, ensure_ascii=False)


def mostrar(titulo, itens):
    if itens:
        print(f"\n{titulo} ({len(itens)}):")
        for item in itens:
            print(f"  {item}")


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Cria .gitkeep em pastas vazias e remove .gitkeep "
            "de pastas que já têm conteúdo."
        )
    )
    parser.add_argument(
        "caminho",
        nargs="?",
        default=".",
        help="pasta do projeto (padrão: pasta atual)",
    )
    parser.add_argument(
        "--simular",
        action="store_true",
        help="mostra o que seria feito sem alterar nada",
    )
    parser.add_argument(
        "--sem-log",
        action="store_true",
        help="não grava o histórico em logs/log.json",
    )
    parser.add_argument(
        "--ignorar",
        action="append",
        default=[],
        metavar="NOME",
        help="nome de pasta a não percorrer (pode ser repetido)",
    )
    args = parser.parse_args()

    if not os.path.isdir(args.caminho):
        parser.error(f"pasta não encontrada: {args.caminho}")

    base = os.path.abspath(args.caminho)

    try:
        criados, removidos, avisos = processar(
            base,
            simular=args.simular,
            registrar_log=not args.sem_log,
            ignorar=args.ignorar,
        )
    except (OSError, RuntimeError) as erro:
        sys.exit(f"Erro: {erro}")

    if args.simular:
        print("Simulação: nenhum arquivo foi alterado.")
        mostrar("Seriam criados", criados)
        mostrar("Seriam removidos", removidos)
    else:
        mostrar("Criados", criados)
        mostrar("Removidos", removidos)

    mostrar("Avisos", avisos)

    if not criados and not removidos:
        print("\nNenhuma alteração necessária.")
    elif not args.simular and not args.sem_log:
        try:
            salvar_log(base, criados, removidos)
        except (OSError, ValueError) as erro:
            sys.exit(f"Erro ao gravar o histórico: {erro}")


if __name__ == "__main__":
    main()
