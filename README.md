# Site AirLocker Recife — recifelocker.com.br

Site estático da franquia AirLocker Recife (Recife Locker Ltda), hospedado no Cloudflare Pages.

## Publicação (Cloudflare Pages)
- Build command: `pip install -r requirements.txt && python build.py`
- Build output directory: `dist`
- Variável de ambiente: `PYTHON_VERSION = 3.12`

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
