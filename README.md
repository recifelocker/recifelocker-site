# Site AirLocker Recife — recifelocker.com.br

Site estático da franquia AirLocker Recife (Recife Locker Ltda), hospedado no Cloudflare Pages.

## Publicação (Cloudflare Workers – static assets)
- A pasta `dist/` já vai pronta no repositório (gerada com `python build.py` antes de cada commit).
- O `wrangler.jsonc` aponta o Cloudflare para `./dist`. Deploy command: `npx wrangler deploy`.
- Sempre que mudar algo em `content/` ou `build.py`, rode `python build.py` e faça commit de `dist/` junto.

## Blog
Cada artigo é um arquivo `.md` em `content/posts/`, com cabeçalho:

```
---
title: Título do artigo
description: Resumo de até ~155 caracteres
date: 2026-12-28
slug: titulo-do-artigo
---
```

Use `draft: true` no cabeçalho para manter o artigo fora do site.
Cada push no GitHub gera uma nova versão do site automaticamente.
