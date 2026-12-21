"""Translate every SVG text node and accessibility label into Brazilian Portuguese."""

import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NS = {"s": "http://www.w3.org/2000/svg"}
ET.register_namespace("", NS["s"])
LANG = "{http://www.w3.org/XML/1998/namespace}lang"
SECTIONS = ["about", "opportunities", "experience", "wins", "projects",
            "building", "stack", "stats", "activity", "contact"]

TRANSLATIONS = {
    "Ryan Rafael — Full-Stack Engineer focused on software architecture": "Ryan Rafael — Engenheiro Full-Stack focado em arquitetura de software",
    "~/ryanrafaa  ·  online  ·  Brazil": "~/ryanrafaa  ·  disponível  ·  Brasil",
    "FULL-STACK ENGINEER  ·  SOFTWARE ARCHITECTURE": "ENGENHEIRO FULL-STACK  ·  ARQUITETURA DE SOFTWARE",
    "designing scalable systems with TypeScript": "projetando sistemas escaláveis com TypeScript",
    "building APIs with Node.js and NestJS": "criando APIs com Node.js e NestJS",
    "connecting products to critical services": "integrando produtos a serviços críticos",
    "shipping reliable software to production": "entregando software confiável em produção",
    "TYPESCRIPT  ·  NODE.JS  ·  REACT  ·  AWS  ·  INTEGRATIONS": "TYPESCRIPT  ·  NODE.JS  ·  REACT  ·  AWS  ·  INTEGRAÇÕES",
    "focus": "foco", '"architecture"': '"arquitetura"', "builds": "cria",
    '["web", "mobile"]': '["web", "aplicativos"]', "openTo": "busca",
    '["fullstack", "lead"]': '["fullstack", "liderança"]',
    "Full-Stack Engineer focused on Software Architecture": "Engenheiro Full-Stack focado em arquitetura de software",
    "4+ years building web, mobile and backend products across": "4+ anos criando produtos web, aplicativos e sistemas para",
    "telecommunications, payments, e-commerce and digital services.": "telecomunicações, pagamentos, comércio e serviços digitais.",
    "NOW": "AGORA", "STACK": "TECNOLOGIAS",
    "STUDIES": "FORMAÇÃO",
    "Postgraduate studies in Artificial Intelligence and Software Architecture.": "Pós-graduações em Inteligência Artificial e Arquitetura de Software.",
    "Artificial Intelligence · Software Architecture": "Inteligência Artificial · Arquitetura de Software",
    "Postgraduate studies in both fields (in progress). Building scalable Full-Stack systems.": "Pós-graduações nas duas áreas em andamento. Criando sistemas Full-Stack escaláveis.",
    "Architecture · APIs · integrations · production systems": "Arquitetura · APIs · integrações · sistemas em produção",
    "CURRENT FOCUS": "FOCO ATUAL",
    "Software Architecture · AI · Scalable Full-Stack Systems": "Arquitetura de software · IA · Sistemas Full-Stack escaláveis",
    "Improving technical depth while looking for a team where I can build, lead and deliver.": "Aprofundando conhecimentos para construir, liderar e entregar em equipe.",
    "LEARNING · BUILDING · SHIPPING": "APRENDENDO · CONSTRUINDO · ENTREGANDO",
    "IMPACT AREAS": "ÁREAS DE IMPACTO", "Payments": "Pagamentos", "Mobile": "Aplicativos",
    "Proprietary payment service integrated with Banco do Brasil.": "Serviço próprio de pagamentos integrado ao Banco do Brasil.",
    "Expo / React Native app published for Android and iOS.": "Aplicativo Expo / React Native publicado para Android e iOS.",
    "Real-time": "Tempo real",
    "Streamer platform with bots, points, shops and WebSockets.": "Plataforma para transmissões com pontos, loja e WebSockets.",
    "Architecture": "Arquitetura",
    "Reusable templates, APIs, security, testing and deployment.": "Modelos reutilizáveis, APIs, segurança, testes e publicação.",
    "Open to opportunities": "Aberto a oportunidades",
    "FULL-STACK · BACKEND · FRONTEND · ARCHITECTURE · TECH LEAD": "FULL-STACK · BACKEND · FRONTEND · ARQUITETURA · LIDERANÇA TÉCNICA",
    "Scalable systems, critical integrations, payments and cloud infrastructure.": "Sistemas escaláveis, integrações críticas, pagamentos e infraestrutura em nuvem.",
    "AVAILABLE TO TALK": "VAMOS CONVERSAR",
    "Production ownership and technical enablement": "Responsabilidade em produção e desenvolvimento da equipe",
    "Architecture, delivery and support of real products. Reusable standards, reviews, automation and team support.": "Arquitetura, entrega e suporte de produtos reais. Padrões reutilizáveis, revisões, automação e apoio à equipe.",
    "Production ownership": "Responsabilidade em produção",
    "Architecture, delivery and support": "Arquitetura, entrega e suporte",
    "of products running in production.": "de produtos em produção.",
    "Technical enablement": "Desenvolvimento da equipe",
    "Reusable standards, reviews, automation": "Padrões reutilizáveis, revisões, automação",
    "and support for the engineering team.": "e apoio à equipe de engenharia.",
    "PAYMENTS · TELECOM · MOBILE · REAL-TIME · CLOUD": "PAGAMENTOS · TELECOM · APLICATIVOS · TEMPO REAL · NUVEM",
    "Payment Platform": "Plataforma de pagamentos",
    "Proprietary payment service": "Serviço próprio de pagamentos",
    "Direct Banco do Brasil integration": "Integração direta com o Banco do Brasil",
    "Streamer Platform": "Plataforma para transmissões",
    "Real-time community engagement": "Engajamento da comunidade em tempo real",
    "Points · shop · giveaways · bot": "Pontos · loja · sorteios · robô",
    "Customer Mobile App": "Aplicativo para clientes",
    "Android and iOS product delivery": "Entrega de aplicativo Android e iOS",
    "Built, published and maintained": "Desenvolvimento, publicação e manutenção",
    "Chrome Extensions": "Extensões para Chrome",
    "Data, automation and external APIs": "Dados, automação e APIs externas",
    "Real-time browser workflows": "Processos em tempo real no navegador",
    "Primary technology stack": "Principais tecnologias", "PRIMARY STACK": "PRINCIPAIS TECNOLOGIAS",
    "architecture · product delivery": "arquitetura · entrega de produtos",
    "The stack behind my web, mobile, integration and production work.": "Tecnologias dos meus projetos web, aplicativos, integrações e sistemas em produção.",
    "Technology stack / Ryan Rafael": "Tecnologias / Ryan Rafael",
    "From interface to infrastructure.": "Da interface à infraestrutura.",
    "A stack to build, integrate and ship.": "Tecnologias para construir, integrar e entregar.",
    "LANGUAGES": "LINGUAGENS", "The foundations": "As bases",
    "FRONTEND / MOBILE": "INTERFACES / APLICATIVOS",
    "Web, mobile & desktop": "Web, aplicativos e computadores",
    "BACKEND / ARCHITECTURE": "BACKEND / ARQUITETURA",
    "APIs, integrations & systems": "APIs, integrações e sistemas",
    "DATA / CLOUD / SECURITY": "DADOS / NUVEM / SEGURANÇA",
    "Storage, infrastructure & trust": "Dados, infraestrutura e segurança",
    "TOOLS / PRACTICES": "FERRAMENTAS / PRÁTICAS",
    "Build, test & deliver": "Construir, testar e entregar",
    "Authentication": "Autenticação", "Encryption": "Criptografia",
    "REST APIs": "APIs REST",
    "GitHub statistics": "Estatísticas do GitHub",
    "CONTRIBUTIONS": "CONTRIBUIÇÕES", "last 12 months": "últimos 12 meses",
    "ACTIVE DAYS": "DIAS ATIVOS", "days with contributions": "dias com contribuições",
    "REPOSITORIES": "REPOSITÓRIOS", "public projects": "projetos públicos",
    "FOLLOWERS": "SEGUIDORES", "developer network": "rede de desenvolvedores",
    "GitHub contribution calendar": "Calendário de contribuições do GitHub",
    "3D GitHub contribution calendar": "Calendário 3D de contribuições do GitHub",
    "CONTRIBUTIONS OVER THE LAST YEAR": "CONTRIBUIÇÕES NO ÚLTIMO ANO",
    "CONTRIBUTIONS OVER THE LAST YEAR / 3D": "CONTRIBUIÇÕES NO ÚLTIMO ANO / 3D",
    "active days": "dias ativos", "longest streak": "maior sequência", "per active day": "por dia ativo",
    "Same dates and counts as the 2D calendar. Height = contributions per day.": "Mesmas datas e contagens do calendário 2D. Altura = contribuições por dia.",
    "less": "menos", "more": "mais", "Mon": "seg", "Wed": "qua", "Fri": "sex",
    "Jan": "jan", "Feb": "fev", "Mar": "mar", "Apr": "abr", "May": "mai", "Jun": "jun",
    "Jul": "jul", "Aug": "ago", "Sep": "set", "Oct": "out", "Nov": "nov", "Dec": "dez",
    "GitHub contribution streaks": "Sequências de contribuições do GitHub",
    "CONTRIBUTION STREAKS": "SEQUÊNCIAS DE CONTRIBUIÇÕES",
    "CURRENT STREAK": "SEQUÊNCIA ATUAL", "LONGEST STREAK": "MAIOR SEQUÊNCIA",
    "TOTAL CONTRIBUTIONS": "TOTAL DE CONTRIBUIÇÕES",
    "last year": "último ano", "consecutive days": "dias consecutivos",
    "whoami": "quem_sou", "ABOUT": "SOBRE",
    "open_to_work": "aberto_a_oportunidades", "OPPORTUNITIES": "OPORTUNIDADES",
    "impact --show": "impacto --mostrar", "EXPERIENCE": "EXPERIÊNCIA",
    "wins --show": "conquistas --mostrar", "MILESTONES": "CONQUISTAS",
    "projects --featured": "projetos --destaques", "SELECTED WORK": "PROJETOS EM DESTAQUE",
    "now --building": "agora --construindo",
    "stack --list": "tecnologias --listar", "TECHNOLOGIES": "TECNOLOGIAS",
    "github --stats": "github --estatísticas",
    "trophies --show": "troféus --mostrar", "TROPHIES": "TROFÉUS",
    "contact --open": "contato --abrir", "CONTACT": "CONTATO",
    "GitHub trophies": "Troféus do GitHub",
    "Earned ranks and scores from GitHub Profile Trophy, rendered in a custom blue theme.": "Níveis e pontuações conquistados no GitHub Profile Trophy, com visual azul personalizado.",
    "Multi-language": "Múltiplas linguagens", "SECRET": "ESPECIAL",
    "Rainbow Lang User": "Diversidade de linguagens",
    "Long-time user": "Usuário de longa data", "Village Elder": "Veterano da comunidade",
    "New user": "Novo usuário", "Everything started...": "Tudo começou...",
    "After 2020": "Após 2020", "Commits": "Commits",
    "Ultra Committer": "Muitas contribuições de código",
    "Followers": "Seguidores", "Dynamic User": "Usuário ativo",
    "Repositories": "Repositórios", "High Repo Creator": "Criador de repositórios",
    "Stars": "Estrelas", "Middle Star": "Estrela em ascensão",
    "GitHub Profile Trophy / earned ranks": "GitHub Profile Trophy / níveis conquistados",
    "Thanks for visiting.": "Obrigado pela visita.",
    "Let’s build something meaningful.": "Vamos construir algo que faça a diferença.",
    "DOWNLOAD RESUME": "BAIXAR CURRÍCULO",
    "Counter-Strike OBS Overlay": "Overlay de Counter-Strike",
    "HLTV match data collected with Python.": "Dados de partidas do HLTV via Python.",
    "React overlay with live socket updates.": "Overlay React com atualizações via socket.",
    "URL-based collection for OBS broadcasts.": "Coleta por URL para transmissões no OBS.",
    "REAL-TIME MATCH DATA": "DADOS DE PARTIDAS AO VIVO",
    "Counter-Strike match overlay for OBS: Python collects data from Cloudflare-protected HLTV pages, React renders the overlay, and sockets deliver live updates.": "Overlay de partidas de Counter-Strike para OBS: Python coleta dados de páginas do HLTV protegidas pelo Cloudflare, React exibe o overlay e sockets entregam atualizações em tempo real.",
    "CS Case-Opening Lab": "Laboratório de caixas de CS",
    "Casino-style case-opening simulation.": "Simulação de abertura de caixas de CS.",
    "Probability models and payout logic.": "Modelos de probabilidade e pagamentos.",
    "House edge and player-win scenarios.": "Margem da casa e cenários de ganho.",
    "PERSONAL STUDY": "ESTUDO PESSOAL",
    "Personal study project exploring Counter-Strike case openings, probability models, payout logic, house edge and player-win scenarios.": "Projeto pessoal de estudo sobre abertura de caixas de Counter-Strike, modelos de probabilidade, lógica de pagamentos, margem da casa e cenários de ganho para jogadores.",
    "Probabilities": "Probabilidades", "Payout logic": "Pagamentos",
    "House edge": "Margem da casa", "Simulation": "Simulação",
    "Raffles & E-commerce": "Rifas e comércio eletrônico",
    "Contributed to raffles and online sales.": "Colaborei em rifas e vendas pela internet.",
    "Payment gateway and randomized draws.": "Gateway de pagamento e sorteios aleatórios.",
    "Steam API with 3D item previews.": "API Steam com prévias de itens em 3D.",
    "CONTRIBUTOR": "COLABORADOR",
    "Contributed to raffles and e-commerce with NestJS, Next.js, Vue.js, plain Node.js, Elysia and Bun, including payment gateway integration, randomized draws and 3D item previews through the Steam API.": "Colaborei em rifas e comércio eletrônico com NestJS, Next.js, Vue.js, Node.js puro, Elysia e Bun, incluindo integração com gateway de pagamento, sorteios aleatórios e prévias de itens em 3D pela API Steam.",
    "MVNO Telecom Platform": "Plataforma MVNO",
    "Telecom and streaming product management.": "Gestão de produtos de telecom e streaming.",
    "Multiple SIM providers for licensees.": "Múltiplas provedoras de chips por licenciada.",
    "Provider integrations for B2B and B2C.": "Integrações com provedoras para B2B e B2C.",
    "B2B / B2C TELECOM": "TELECOM B2B / B2C",
    "MVNO platform for B2B and B2C: telecom and streaming product management, multiple SIM providers for licensees, provider integrations, NestJS, Next.js, Tailwind, Prisma and Redis-backed queues.": "Plataforma MVNO para B2B e B2C: gestão de produtos de telecom e streaming, múltiplas provedoras de chips por licenciada, integrações com provedoras, NestJS, Next.js, Tailwind, Prisma e filas com Redis.",
    "Queues": "Filas", "Steam API": "API Steam",
    "Banco do Brasil and Asaas integrations.": "Integrações com Banco do Brasil e Asaas.",
    "Extensible payment provider architecture.": "Arquitetura para integrar mais provedores.",
    "Next.js frontend and webhook processing.": "Interface Next.js e tratamento de webhooks.",
    "Redis / BullMQ for background queues.": "Filas em segundo plano com Redis / BullMQ.",
    "Idempotency and concurrency handling.": "Idempotência e controle de concorrência.",
    "Graylog logging and operational metrics.": "Registros no Graylog e métricas operacionais.",
    "PAYMENT INTEGRATIONS / RELIABILITY": "INTEGRAÇÕES / CONFIABILIDADE",
    "Payment platform integrated with Banco do Brasil and Asaas, designed for additional providers, with a Next.js frontend, webhooks, Redis and BullMQ queues, Graylog logging, metrics, idempotency and concurrency handling.": "Plataforma de pagamentos integrada ao Banco do Brasil e à Asaas, preparada para novos provedores, com interface Next.js, webhooks, filas Redis e BullMQ, registros no Graylog, métricas, idempotência e controle de concorrência.",
    "Points shop, rewards and point-based draws.": "Loja de pontos, recompensas e sorteios.",
    "Python Twitch bot for points and activity.": "Robô Python na Twitch: pontos e atividades.",
    "Admin panel for viewer and entry tracking.": "Painel para rastrear público e participações.",
    "Point economy and participation controls.": "Controle de participação e economia de pontos.",
    "3D animations and PostgreSQL storage.": "Animações 3D e armazenamento PostgreSQL.",
    "POINT ECONOMY / ADMIN PANEL": "ECONOMIA DE PONTOS / PAINEL ADMIN",
    "Streamer platform with a points shop, reward redemption and point-based draws; a Python Twitch bot calculates points and tracks activity, while an admin panel manages viewer tracking, participation and the points economy. Built with Next.js, NestJS, Tailwind, 3D animations, PostgreSQL and WebSockets.": "Plataforma para transmissões com loja de pontos, resgate de recompensas e participação em sorteios com pontos; um robô Python na Twitch calcula pontos e acompanha atividades, enquanto o painel administrativo permite rastrear espectadores, controlar participações e gerenciar a economia de pontos. Desenvolvida com Next.js, NestJS, Tailwind, animações 3D, PostgreSQL e WebSockets.",
    "Customer SIM and paid streaming services.": "Serviços do chip e de streaming por assinatura.",
    "Expo / React Native app for Android/iOS.": "Aplicativo Expo / React Native: Android e iOS.",
    "Owned builds and app store submissions.": "Responsável pelas builds e pelo envio às lojas.",
    "Prepared Apple and Google store forms.": "Preenchimento de formulários Apple e Google.",
    "Published and maintained the mobile app.": "Publicação e manutenção do aplicativo.",
    "BUILDS / STORE PUBLICATION": "BUILDS / PUBLICAÇÃO NAS LOJAS",
    "Customer app for SIM-related services and paid streaming subscriptions, built with Expo and React Native for Android and iOS. Responsible for app builds, developer-account forms, store submissions, publication and maintenance.": "Aplicativo para serviços do chip do cliente e assinaturas de streaming, desenvolvido com Expo e React Native para Android e iOS. Responsável pelas builds, pelos formulários das contas de desenvolvedor, pelo envio às lojas, pela publicação e pela manutenção.",
    "Two extensions: streamer sites and Amazon.": "Duas extensões: transmissões e Amazon.",
    "Streamer workflows and product lookups.": "Rotinas de transmissões e consulta de produtos.",
    "Real-time updates via WebSockets.": "Atualizações em tempo real por WebSockets.",
    "PostgreSQL and MongoDB data storage.": "Armazenamento em PostgreSQL e MongoDB.",
    "Owned publication of one extension.": "Responsável pela publicação de uma extensão.",
    "TWO EXTENSIONS / ONE PUBLICATION": "DUAS EXTENSÕES / UMA PUBLICAÇÃO",
    "Two Chrome extension projects: one for a streamer website and one for Amazon product lookups, built with Vite, TypeScript, WebSockets, Tailwind, Chrome API, PostgreSQL and MongoDB. Responsible for publishing one of the extensions.": "Dois projetos de extensões para Chrome: um para site de streamer e outro para consulta de produtos da Amazon, desenvolvidos com Vite, TypeScript, WebSockets, Tailwind, Chrome API, PostgreSQL e MongoDB. Responsável pela publicação de uma das extensões.",
    "Metrics": "Métricas", "Idempotency": "Idempotência", "Concurrency": "Concorrência",
    "App builds": "Builds do app", "Store submission": "Envio às lojas",
}

UNCHANGED = {
    "Ryan Rafael", "ryan@github", "ryan.ts", "const", "ryan", "= {", ":", ",", "};", "›", "~", "$",
    "TypeScript", "JavaScript", "SQL", "Python", "Java", "React", "Next.js", "Vue.js", "Angular",
    "Vite", "Tailwind", "Expo", "Electron", "Node.js", "NestJS", "Express", "Elysia",
    "OpenAPI/Swagger", "WebSockets", "BullMQ", "PostgreSQL", "MySQL", "Prisma", "Redis",
    "AWS EC2", "AWS S3", "Docker", "JWT", "Git", "GitHub Actions", "Jest", "Playwright",
    "Jira", "Figma", "Linux", "WSL", "AWS", "OpenAPI", "React Native", "Chrome API",
    "TypeScript / Node.js", "React / Next.js", "NestJS / APIs", "AWS / Docker",
    "TypeScript · Node.js · React · NestJS · AWS",
    "Americanet · Telecall · OpenAPI · Jest · AWS EC2 / S3",
    "Sockets", "HLTV", "OBS", "Cloudflare", "Bun", "3D",
    "Webhooks", "Graylog", "Android", "iOS", "MongoDB",
}


def translate(value):
    if value in TRANSLATIONS:
        return TRANSLATIONS[value]
    if value in UNCHANGED:
        return value
    if value.startswith("A stack to build, integrate and ship. "):
        return "Tecnologias para construir, integrar e entregar. " + value.split(". ", 1)[1].replace("Authentication", "Autenticação").replace("Encryption", "Criptografia").replace("REST APIs", "APIs REST")
    if re.fullmatch(r"[\d,]+ contributions", value):
        return value.replace(",", ".").replace("contributions", "contribuições")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}: \d+ contributions", value):
        return value.replace("contributions", "contribuições")
    if re.fullmatch(r"\d+ (days|years)", value):
        return value.replace("days", "dias").replace("years", "anos")
    if re.fullmatch(r"RANK [A-Z?]+", value):
        return value.replace("RANK", "NÍVEL")
    if re.fullmatch(r"[\d,]+", value):
        return value.replace(",", ".")
    if re.fullmatch(r"\d+\.\d+", value):
        return value.replace(".", ",")
    if value.startswith(tuple(str(year) for year in range(2000, 2101))):
        if " contributions. Source: " in value:
            return value.replace(" to ", " a ").replace(" contributions. Source: ", " contribuições. Fonte: ")
        if re.fullmatch(r"[\d/-]+( / [\d/-]+)?", value):
            return value
    raise ValueError(f"Missing Portuguese translation: {value!r}")


def localize(root):
    result = ET.fromstring(ET.tostring(root, encoding="unicode"))
    result.set(LANG, "pt-BR")
    for node in result.iter():
        if node.tag.rsplit("}", 1)[-1] not in {"text", "tspan", "title", "desc"}:
            continue
        if node.text and node.text.strip():
            stripped = node.text.strip()
            node.text = node.text.replace(stripped, translate(stripped))
    for node in result.iter():
        if node.get("aria-label"):
            node.set("aria-label", translate(node.get("aria-label")) if node.get("aria-label") not in TRANSLATIONS.values() else node.get("aria-label"))
    # Reposition terminal cursors after translating command lengths.
    for node in result.findall("s:text", NS):
        if node.get("x") == "58" and len(node):
            command = list(node)[-1].text
            for rect in result.findall("s:rect", NS):
                if rect.get("width") == "9" and rect.get("height") == "17":
                    rect.set("x", str(round(58 + (len("ryan@github:~$ ") + len(command)) * 9.05 + 4)))
    return result


def generate():
    for path in sorted(ROOT.glob("*.svg")):
        if path.name.endswith(".pt-BR.svg"):
            continue
        root = ET.parse(path).getroot()
        root.set(LANG, "en")
        if path.stem.startswith("title-"):
            section = path.stem.removeprefix("title-")
            root.find("s:text", NS).text = f"{SECTIONS.index(section) + 1:02}"
        # Fix the original banner title so both versions describe the same role.
        if path.name == "header.svg":
            root.find("s:title", NS).text = "Ryan Rafael — Full-Stack Engineer focused on software architecture"
        localized = localize(root)
        # Longer Portuguese lines retain their intended available width.
        if path.name == "wins-card.svg":
            for node in localized.findall(".//s:text", NS):
                if node.get("x") in ("116", "594") and node.get("font-size") == "19":
                    node.set("font-size", "17")
        if path.name == "header.svg":
            for node in localized.findall(".//s:clipPath/s:rect/s:animate", NS):
                node.set("values", ";".join("550" if float(v) > 0 else "0" for v in node.get("values").split(";")))
        target = path.with_name(path.stem + ".pt-BR.svg")
        target.write_text(ET.tostring(localized, encoding="unicode") + "\n", encoding="utf-8")
        path.write_text(ET.tostring(root, encoding="unicode") + "\n", encoding="utf-8")
        print(f"Localized {path.name}")


if __name__ == "__main__":
    generate()
