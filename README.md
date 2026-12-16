# ARA 237 · Petições & Causas

![Demo do ARA 237](assets/demo.gif)

<img src="assets/logo.svg" width="96" align="right" alt="Logo do ARA 237">

**Mobilização cidadã responsável: texto avaliado, meta acompanhada e
nenhum dado pessoal exposto — tudo na sua máquina.**

O ARA 237 ajuda a preparar uma petição antes de publicá-la: avalia o
texto item a item (pedido explícito, destinatário citado, dados
concretos, prazo, extensão, título, tom respeitoso e gritos
tipográficos), acompanha a meta de assinaturas com marcos e ritmo
diário necessário, remove assinaturas duplicadas e mascara e-mails,
telefones, CPFs e segredos que apareçam no texto. Ele **não publica
nada** e não envia nada para fora: publicar é decisão e ação sua, na
plataforma que você escolher.

> **Ressalva honesta:** confira os fatos citados na petição antes de
> divulgar, não exponha dados pessoais de terceiros e lembre que
> assinatura em petição não substitui canais oficiais (ouvidoria,
> Câmara, Ministério Público) nem tem valor de voto. A nota do texto é
> um guia de clareza, não um parecer jurídico.

## Exemplo (demo fictícia, saída real)

```console
$ ./bin/ara237 demo
Petição: Iluminação segura na praça central da Vila Esperança
Destinatário: Prefeitura de Vila Esperança
Texto: 100/100 (79 palavras)
  ✓ Pedido explícito
  ✓ Destinatário citado no texto
  ✓ Dados concretos
  ✓ Prazo ou horizonte
  ✓ Extensão legível (60–450 palavras)
  ✓ Título claro
  ✓ Tom respeitoso
  ✓ Sem gritos tipográficos
Assinaturas válidas: 648 de 1000 (64.8%) · duplicadas removidas: 2
Faltam 352 em 30 dias → ritmo de 11.7 assinaturas/dia
Cidades: Vila Esperança (324) · Jardim Aurora (162) · Alto da Serra (162)
Veredito: revisar antes de publicar
```

Repare no veredito: mesmo com nota 100, a demo é marcada para revisão
porque o texto fictício expõe e-mail e telefone da comissão — o agente
mascara na exibição e avisa antes de você compartilhar.

![Print da interface](assets/print.png)

![Gráfico de marcos da meta](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (só biblioteca padrão, zero dependências).

```console
./bin/ara237 demo                                  # petição fictícia avaliada
./bin/ara237 avaliar exemplo/peticao-exemplo.json  # sua petição em JSON
./bin/ara237 grafico assets/grafico.svg            # gráfico SVG determinístico
./bin/ara237 serve                                 # http://127.0.0.1:2370
make check                                         # testes + gráfico byte a byte
```

O JSON de entrada tem `titulo`, `destinatario`, `texto`, `meta`,
`prazo`, `hoje` e `assinaturas` (lista de `{nome, cidade, data}`) —
veja `exemplo/peticao-exemplo.json`.

## Interface

Dashboard azul escuro com branco e vermelho pontual: número gigante de
assinaturas, barra da meta com marcos (10%–100%), pílulas de ritmo e o
texto avaliado item a item ao lado. Dá para colar o JSON de outra
petição e avaliar na hora, sem sair da máquina.

## API local

| Rota | O que faz |
| --- | --- |
| `GET /api/health` | `{"ok": true, "agente": "ara237", "porta": 2370}` |
| `GET /api/demo` | avaliação completa da petição fictícia |
| `POST /api/avaliar` | avalia o JSON enviado e devolve o resultado |

## Testes

```console
python3 -m unittest discover -s tests -v
```

Cobrem avaliação do texto (inclui ofensas e gritos), duplicadas,
progresso/ritmo/marcos, mascaramento de e-mail/telefone/CPF/token,
demo e gráfico determinísticos e o servidor (health/demo/POST/página).

## Privacidade

Local e privado: servidor só em `127.0.0.1:2370`, sem rede externa,
sem CDN, sem telemetria. Nomes e dados da demo são fictícios. Segredos
e dados pessoais na entrada são mascarados na saída, nunca ecoados
por inteiro.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
