# Boletim AM · Síntese das Newsletters

Arquivos públicos da **Síntese das Newsletters** e do **Boletim AM**, da [Análise Macro](https://analisemacro.com.br/?utm_source=github&utm_medium=boletim-am-assets&utm_campaign=sintese),
servidos pelo GitHub Pages em **https://vitorwilher.github.io/boletim-am-assets/**.

- **Síntese e podcast de segunda a sexta:** o PDF e o áudio do dia entram aqui e no site.
- **E-mail aos sábados:** quem se cadastra recebe o consolidado da semana.
- **Estudos Especiais:** pesquisa própria da casa, com dado brasileiro.

Receber por e-mail: [Síntese das Newsletters](https://analisemacro.com.br/conteudo/sintese-das-newsletters/?utm_source=github&utm_medium=boletim-am-assets&utm_campaign=sintese) ·
[Boletim AM](https://analisemacro.com.br/boletim-am/?utm_source=github&utm_medium=boletim-am-assets&utm_campaign=sintese) ·
[Estudos Especiais](https://analisemacro.com.br/conteudo/estudos-especiais/?utm_source=github&utm_medium=boletim-am-assets&utm_campaign=sintese)

## Últimas edições

<!-- ultimas-edicoes:inicio -->

| Data | Síntese (PDF) | Podcast | Aprofundamento |
|---|---|---|---|
| 05/12/2026 | [PDF](https://vitorwilher.github.io/boletim-am-assets/digests/resumo-2026-12-05.pdf) | [áudio](https://vitorwilher.github.io/boletim-am-assets/podcasts/podcast-2026-12-05.mp3) | — |
| 28/11/2026 | [PDF](https://vitorwilher.github.io/boletim-am-assets/digests/resumo-2026-11-28.pdf) | [áudio](https://vitorwilher.github.io/boletim-am-assets/podcasts/podcast-2026-11-28.mp3) | — |
| 21/11/2026 | [PDF](https://vitorwilher.github.io/boletim-am-assets/digests/resumo-2026-11-21.pdf) | [áudio](https://vitorwilher.github.io/boletim-am-assets/podcasts/podcast-2026-11-21.mp3) | — |
| 14/11/2026 | [PDF](https://vitorwilher.github.io/boletim-am-assets/digests/resumo-2026-11-14.pdf) | [áudio](https://vitorwilher.github.io/boletim-am-assets/podcasts/podcast-2026-11-14.mp3) | [Modelos de fundação para dados tabulares](https://vitorwilher.github.io/boletim-am-assets/digests/aprofundamento-2026-11-15-modelos-de-fundao-para-dados-tabulares.pdf) |
| 07/11/2026 | [PDF](https://vitorwilher.github.io/boletim-am-assets/digests/resumo-2026-11-07.pdf) | [áudio](https://vitorwilher.github.io/boletim-am-assets/podcasts/podcast-2026-11-07.mp3) | — |
| 01/11/2026 | — | [áudio](https://vitorwilher.github.io/boletim-am-assets/podcasts/podcast-2026-11-01.mp3) | — |
| 31/10/2026 | [PDF](https://vitorwilher.github.io/boletim-am-assets/digests/resumo-2026-10-31.pdf) | [áudio](https://vitorwilher.github.io/boletim-am-assets/podcasts/podcast-2026-10-31.mp3) | — |
| 25/10/2026 | [PDF](https://vitorwilher.github.io/boletim-am-assets/digests/resumo-2026-10-25.pdf) | [áudio](https://vitorwilher.github.io/boletim-am-assets/podcasts/podcast-2026-10-25.mp3) | — |
| 18/10/2026 | [PDF](https://vitorwilher.github.io/boletim-am-assets/digests/resumo-2026-10-18.pdf) | [áudio](https://vitorwilher.github.io/boletim-am-assets/podcasts/podcast-2026-10-18.mp3) | — |
| 11/10/2026 | — | [áudio](https://vitorwilher.github.io/boletim-am-assets/podcasts/podcast-2026-10-11.mp3) | — |

Acervo completo: https://vitorwilher.github.io/boletim-am-assets/

<!-- ultimas-edicoes:fim -->

## Estrutura

```
digests/          PDFs: resumo-AAAA-MM-DD.pdf (a síntese) e aprofundamento-AAAA-MM-DD-<slug>.pdf
podcasts/         áudio do dia: podcast-AAAA-MM-DD.mp3 (os antigos boletim-<N>.mp3 seguem publicados)
sintese/          ultima.json: data, links e temas da edição mais recente
graficos/, social/, landing/   peças do Boletim AM e das redes (links externos apontam para elas)
scripts/          gera_indice.py (gera index.html e o bloco acima) e estudos.json (Estudos Especiais)
index.html        página pública, GERADA: não editar à mão
```

**Não apagar nem renomear arquivo publicado:** e-mails, posts e o site apontam para eles.

## Como publicar uma edição

1. Copiar o PDF do dia para `digests/resumo-AAAA-MM-DD.pdf` e o áudio para `podcasts/podcast-AAAA-MM-DD.mp3`
   (e atualizar `sintese/ultima.json`, como já faz a rotina da Síntese).
2. Rodar `python3 scripts/gera_indice.py` (só biblioteca padrão; `--checa` confere sem gravar e sai com erro se
   algum link apontar para arquivo inexistente).
3. `git add . && git commit && git push`: o GitHub Pages atualiza em cerca de 1 minuto.

Estudo Especial novo: acrescentar uma linha em `scripts/estudos.json` e rodar o passo 2.
