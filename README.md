# Land of Eem — Letras Miúdas

One-shot de Land of Eem (4 horas, nível 1, 3 a 5 jogadores) para Foundry VTT 14. Aventura não oficial, feita por fã.

**Precisa de:** sistema *Land of Eem (Unofficial)* 2.2 ou mais novo e módulo *Bestiário Vol. 1 (PT-BR)*, de onde vêm a arte e os tokens dos adversários.

## Instalar
Em *Instalar Módulo*, cole no campo URL do Manifesto:

```
https://raw.githubusercontent.com/pedronaraujo/letras-mi-das-Land-of-eem/main/module.json
```

**Só para o Mestre:** o resto desta página tem spoilers.

## Como usar
1. Ative o módulo no mundo de Land of Eem.
2. Em *Compêndios*, abra **Letras Miúdas (Aventura)** e importe.
3. Comece pelo diário **Letras Miúdas — Guia do Mestre**.

## Personagens prontos
Dez fichas de nível 1, uma por Classe (6 do Livro Básico e Witch, Wizard, Unicorn e Tycoon). O texto das Habilidades não vai neste repositório: com o módulo *eem-patreon* ativo, ele é completado na importação.

## Trilha
Dez faixas em loop. As cenas já começam com a música certa, e a página **Trilha sonora** do guia diz quando tocar cada uma.

## No mapa do Leviatã
- Os números são links para a página de cada sala. Só o Mestre vê.
- No começo, os jogadores veem o Leviatã por fora. Macro **Leviatã: revelar salas**: marque as salas que eles já podem ver, e a pele se abre só ali.
- Macro **Leviatã: Fôlego**: muda o Fôlego e mostra no chat o que o grupo percebe.

## Refazer o compêndio
`python3 tools/construir.py && node tools/empacotar.mjs`
