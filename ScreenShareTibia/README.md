# ScreenShareTibia

Ferramenta para ajustar a transparencia da janela do Tibia no Windows.

## O que este produto faz

- Lista as janelas abertas com titulo visivel.
- Permite escolher a janela do Tibia por titulo completo ou parcial.
- Aplica opacidade configuravel (0 a 255).
- Mantem modo interativo com atalhos globais para alternar transparencia.
- Restaura a opacidade original ao encerrar.

## Como funciona

1. O arquivo `rodar_tibia_transparente.bat` executa o script Python.
2. O script lista as janelas abertas.
3. Voce informa parte do titulo da janela do Tibia.
4. Voce informa a opacidade desejada (ou usa o padrao).
5. O modo de atalho fica ativo ate o encerramento.

## Requisitos

- Windows
- Python 3 instalado e disponivel no PATH

## Como executar

1. Abra a pasta `ScreenShareTibia`.
2. Execute `rodar_tibia_transparente.bat`.
3. Informe o titulo da janela e a opacidade quando solicitado.

## Atalhos (enquanto o script estiver rodando)

- `Ctrl+Shift+T`: alterna entre opaco e semi-transparente.
- `Ctrl+Shift+Q`: restaura opacidade e encerra.

## Parametros aceitos pelo script Python

Arquivo: `TelaTransparenteTibia.py`

- `--listar` ou `-l`: lista as janelas abertas.
- `--alternar` ou `--toggle` ou `-t`: inicia modo com atalhos.
- Titulo da janela: texto para localizar a janela alvo.
- Opacidade: numero inteiro de 0 a 255.

Exemplos:

```bat
python TelaTransparenteTibia.py --listar
python TelaTransparenteTibia.py --alternar "Tibia" 210
```

## Solucao de problemas

### Script nao encontrado no .bat

- Garanta que `rodar_tibia_transparente.bat` e `TelaTransparenteTibia.py` estao na mesma pasta.

### Python nao reconhecido

- Reinstale o Python marcando a opcao "Add Python to PATH".
- Feche e abra o terminal novamente.

### Janela nao aparece na lista

- Abra o cliente do Tibia antes de rodar o .bat.
- Execute Tibia e .bat com o mesmo nivel de permissao (ambos normal ou ambos administrador).
- Tente buscar por parte menor do titulo (exemplo: `Tibia`).

## Observacoes

- Opacidade `255` = totalmente opaco.
- Opacidade `0` = totalmente transparente.
- O valor padrao do projeto e `210`.
