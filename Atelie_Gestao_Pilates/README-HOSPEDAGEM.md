# Painel hospedado

Esta pasta contém somente o código do painel. Ela não inclui o banco `data/gestao.db` nem as cópias HTML exportadas com a lista de alunos.

## Serviços planejados

- Render Free: executa o painel Python; o serviço pode dormir após 15 minutos sem acessos.
- Supabase Free: PostgreSQL do projeto Ateliê Gestão Pilates, alocado pelo plano gratuito em West US (Oregon), região `us-west-2`.
- O disco local do Render é temporário. O painel exige `DATABASE_URL` e `APP_PASSWORD` no ambiente hospedado; cadastre as credenciais como secrets no painel do Render, nunca neste repositório.
- `APP_USERNAME` pode ser definido no Render; o padrão é `admin`.
- Um segundo login de administrador pode ser configurado por `SECOND_ADMIN_USERNAME`, `SECOND_ADMIN_PASSWORD` e `SECOND_ADMIN_NAME`. Os dois logins acessam os mesmos alunos, pagamentos, demandas e histórico.

## Publicação

1. Use o projeto Supabase `igixswaqqvtsfvgzjwsk` e configure a string **Session pooler** (porta 5432), com usuário `postgres.igixswaqqvtsfvgzjwsk`. Render usa IPv4 e a conexão direta do Supabase é IPv6 no plano gratuito. Mantenha a URI de conexão em segredo.
2. Publique somente o conteúdo desta pasta em um repositório privado.
3. Crie o serviço Render usando o Blueprint `render.yaml` e selecione o plano Free.
4. Cadastre `DATABASE_URL`, `APP_USERNAME` e uma senha forte `APP_PASSWORD` no ambiente do Render.
5. A aplicação cria as tabelas PostgreSQL ao iniciar. A base local não é enviada automaticamente.
6. A importação inicial exige confirmação explícita do projeto `igixswaqqvtsfvgzjwsk` e da região `us-west-2`, além de `--confirm-upload`. O importador recusa destinos diferentes e bancos que já contenham dados.

Não publique `data/gestao.db`, arquivos `.env`, senhas ou os HTMLs standalone com dados pessoais.


## Novo visual "Estúdio Areia" (01/12/2026)

Só a aparência mudou: `web/styles.css`, as fontes e a versão do CSS no `web/index.html`, as cores do `web/manifest.webmanifest` o estilo da tela de login no `app.py`, os ícones do menu (agora desenhados em SVG no `web/index.html`), o ícone da aba/app (`web/icons/`, fundo terracota) e o nome do cache no `web/sw.js` (para o celular baixar o ícone novo). Nenhuma rota, consulta ao banco, função do `app.js` ou variável de ambiente foi alterada. Publique como de costume; o Render faz o deploy normalmente.
