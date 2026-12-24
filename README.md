# AutoGitkeep

Ferramenta de linha de comando em Python que mantém os arquivos `.gitkeep` de um projeto organizados.

O Git não versiona pastas vazias. Para que uma pasta vazia apareça no repositório, é comum colocar dentro dela um arquivo chamado `.gitkeep`. Fazer isso à mão é repetitivo, e o arquivo costuma ser esquecido lá depois que a pasta recebe conteúdo. O AutoGitkeep resolve os dois casos com um único comando.

## O que ele faz

1. Cria `.gitkeep` nas pastas sem nenhum conteúdo que o Git possa versionar.
2. Remove `.gitkeep` das pastas que já têm arquivos ou subpastas.
3. Respeita o `.gitignore`: uma pasta que só contém arquivos ignorados é tratada como vazia.
4. Permite simular a execução antes de alterar qualquer arquivo.
5. Registra as alterações, com data e hora, em `logs/log.json`.

## Requisitos

Python 3.8 ou superior. Não há dependências externas.

O Git é necessário para que o `.gitignore` seja considerado. Sem ele, o programa continua funcionando, exibe um aviso e trata todos os arquivos como conteúdo.

## Instalação

```bash
git clone https://github.com/gmottagit/autogitkeep.git
cd autogitkeep
```

## Como usar

Informe a pasta do projeto que deseja organizar:

```bash
python main.py /caminho/do/projeto
```

Se nenhum caminho for informado, a pasta atual é utilizada. Em alguns sistemas o comando do Python é `python3`.

Na primeira vez, vale a pena simular para conferir o resultado:

```bash
python main.py /caminho/do/projeto --simular
```

Depois de executar, revise as mudanças com `git status` e faça o commit normalmente.

## Opções

Mostrar o que seria criado e removido, sem alterar nada:

```bash
python main.py /caminho/do/projeto --simular
```

Executar sem gravar o histórico:

```bash
python main.py /caminho/do/projeto --sem-log
```

Não percorrer determinadas pastas (a opção pode ser repetida):

```bash
python main.py /caminho/do/projeto --ignorar dist --ignorar build
```

Exibir a ajuda:

```bash
python main.py --help
```

## Exemplo

Estrutura antes da execução:

```text
projeto/
    docs/
    src/
        .gitkeep
        app.py
```

Saída do programa:

```text
Criados (1):
  docs/.gitkeep

Removidos (1):
  src/.gitkeep
```

Estrutura depois da execução:

```text
projeto/
    docs/
        .gitkeep
    logs/
        log.json
    src/
        app.py
```

## Histórico de alterações

O arquivo `logs/log.json` fica na raiz do projeto analisado e só recebe um novo registro quando algo muda:

```json
[
    {
        "data_hora": "23/12/2026 21:30:00",
        "gitkeep_criados": ["docs/.gitkeep"],
        "gitkeep_removidos": ["src/.gitkeep"]
    }
]
```

Se não quiser versionar o histórico, adicione `logs/` ao `.gitignore` do seu projeto.

## Regras de segurança

1. As pastas `.git`, `node_modules`, `venv`, `.venv` e `__pycache__` nunca são percorridas.
2. Pastas ignoradas pelo `.gitignore` e outros repositórios Git dentro do projeto não são alterados.
3. Um `.gitkeep` que contenha texto não é apagado. O programa apenas avisa.
4. Nenhum `.gitkeep` é criado na raiz do projeto.
5. Enquanto o histórico estiver ativo, a pasta `logs` da raiz é reservada para o programa. Se o seu projeto já usa uma pasta com esse nome, execute com `--sem-log`.

## Licença

Distribuído sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE).
