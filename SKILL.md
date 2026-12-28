---
name: video-negocio-local
description: Faz vídeo vertical animado (9:16, 30 s, sem narração) que ajuda negócio local a vender — confeitaria, salão, pet shop, loja de roupa, lanchonete, hamburgueria, pizzaria, festa, qualquer nicho. Abre o perfil público do Instagram, baixa fotos e vídeos, separa só o que é produto, tira as cores da marca, escreve o roteiro (gancho → 3 cenas de produto → urgência → CTA no WhatsApp), monta com base cinematográfica (gradação, grão, tipografia editorial à esquerda) e motion em card (cartões de produto, tela dividida, calendário com anel até o 24, fotos em leque no CTA, transições no ritmo), mostra o storyboard SEM renderizar e só renderiza depois da aprovação. Use quando pedirem "vídeo pra esse negócio/perfil", "vídeo de Natal/Black Friday/Dia das Mães pra cliente", mandarem @ ou link de Instagram de comércio local para virar vídeo, ou falarem em lote de vídeos para vários clientes. Tem também o template "cartaz" (produto que se monta em camadas, parede de texto, selo, placa, celular 3D), preferido para hamburgueria, pizzaria e comida em geral.
---

# Vídeo de venda para negócio local

O vídeo existe para **vender**: o produto do cliente na tela, uma frase grande por vez, um único pedido no final (chamar no WhatsApp). Sem narração: a maioria assiste stories/status sem som, e voz de IA estranha o dono e erra nome.

Tudo roda a partir de `scripts/` desta skill. Projetos ficam em `<pasta-de-trabalho>/<campanha>/<slug-do-cliente>/` (uma pasta por lote, uma subpasta por cliente).

```
scripts/receptor.py     recebe a coleta do navegador e baixa as mídias  (porta 8792)
scripts/coleta_post.js  roda em cada post aberto no navegador
scripts/folha.py        folha de contato numerada + paleta
scripts/motor.py        roteiro.json -> media/ + index.html (HyperFrames) + audio.json
scripts/trilha.py       trilha sintetizada (Jingle Bells domínio público no tema natal) + efeitos -> sons/mix.wav
scripts/render.py       render + áudio + master -14 LUFS  (padrão com marca d'água; --sem-marca = final)
scripts/storyboard.py   página de storyboard: quadros com/sem marca, exportar PNG, botões de render
scripts/marca_dagua.py  marca d'água da prévia (chave liga/desliga)
scripts/cmf.py          template "começo · meio · fim" -> index.html a partir de cmf.json
scripts/vitrine.py      template "vitrine" (qualquer nicho) -> index.html a partir de vitrine.json
scripts/continuo.py     template "contínuo" (movimento contínuo, 22,5 s, qualquer nicho) -> index.html a partir de continuo.json
scripts/colagem.py      template "colagem" (stop-motion 2.5D, 30 s em loop) -> index.html a partir de colagem.json
scripts/recorta.py      recorta os produtos do fundo a partir de recortes.json (isnet rápido; --fino para foto difícil)
scripts/folha_fotos.py  folha de contato só de fotos: python folha_fotos.py saida.jpg 6 'cliente/menu/*'
assets/templates/cartaz/ template "cartaz" (comida e produto com foto boa, ~22 s, 60 fps) -> ver seção Template cartaz
scripts/marca_segura.py marca d'água forte num MP4 pronto (difícil de apagar): python scripts/marca_segura.py entrada.mp4 saida.mp4 (sai sem som)
scripts/zap.py          versão leve p/ WhatsApp (~15 MB, 1080x1920, 2 passadas) -> <nome>-zap.mp4
scripts/entrega.py      pasta <campanha>/_entrega: vídeos com o nome do cliente + entrega.json/LEIA-ME.md p/ outro agente enviar
scripts/downloads.py    página só para baixar todos os vídeos renderizados -> <campanha>/downloads.html
scripts/base/           estilo.css, fontes (Inter + Dancing Script), gsap, masterizar.sh
```

## Regras que não se quebram

1. **Só produto/serviço na tela.** Descartar vida pessoal do dono (selfie, família, igreja, flores, viagem) e as **artes/panfletos prontos** do perfil (flyer com data, preço, texto). Rosto do dono só trabalhando e, mesmo assim, recortar para mãos + produto (`"recorte"` no roteiro).
1b. **Imagens primeiro.** O vídeo é montado principalmente com **fotos** do produto (do perfil ou mandadas pela pessoa), animadas pelos componentes. **Vídeo do perfil só entra se tiver contexto**, ou seja, se mostrar algo que foto não mostra: loja cheia, alguém montando ou usando o produto, movimento real. Reels de dancinha, trend, vlog ou vídeo genérico não entram. Foto mandada pela pessoa (zip/pasta) vem antes da coleta do Instagram.
2. **Não inventar** oferta, desconto, preço, prazo nem horário de funcionamento/entrega. Urgência é genérica ("dezembro lota rápido", "a ceia é dia 24") ou o que o dono confirmou. Deixe anotado o que precisa pedir ao dono para a versão final.
3. **Contato**: WhatsApp lido do panfleto/bio pode ir no vídeo, mas diga à pessoa de onde veio para ela confirmar.
4. **Faltou imagem** (cenário, item que o perfil não tem)? Não fingir que é produto do cliente. Escreva no chat um **prompt pronto para gerar no ChatGPT** (formato 9:16 ou 1:1, estilo foto realista, sem texto, sem logo, sem pessoas reconhecíveis) e espere a pessoa mandar o arquivo; use como fundo/cenário.
5. Logo: só se der pra isolar limpo em boa resolução. Senão, escreva o nome da marca em letra cursiva (`marca` no roteiro) nas cores dela.
6. Texto fora das zonas da interface do Reels/Stories: nada acima de y 220 nem abaixo de y 1500 (já respeitado pelo estilo).
7. **Storyboard SEMPRE antes de qualquer render.** Depois de montar: suba o servidor do storyboard, clique em "Atualizar quadros", **abra a página `http://localhost:8793/sb/<slug>` no navegador embutido** para a pessoa ver os quadros e o player "Assistir sem renderizar", e mande o link no chat. **Não renderize nada (nem a prévia) até a pessoa aprovar** com algo como "pode renderizar". Cada ajuste pedido volta para o storyboard antes do render.
8. **Primeiro envio ao cliente é sempre com marca d'água** (`-previa.mp4`). A versão sem marca só quando a pessoa pedir (cliente fechou).

## Objetivo de qualidade

O vídeo tem que ser **diferenciado e impactante**: o dono do negócio precisa olhar e pensar "isso eu não faço no Canva nem no CapCut". A régua é essa. Se algum quadro parece template, refazer.

## Padrão visual e de som (vale para TODOS os vídeos)

Histórico: a 1ª versão saiu "pobre", a 2ª (selos, estrelinhas, bolas, bokeh, pílulas) "parece Canva", a 3ª (só cinema, sem cards) "mais simples, piorou". **O aprovado é a mistura:** base cinematográfica + elementos de motion em card. O motor já faz tudo isto sozinho.

**Tema: Natal só quando combina (regra fixa)**
Antes de roteirizar, decida se o nicho combina com Natal (confeitaria, festa, salão, moda, presente: sim; pet shop, oficina, farmácia, serviço técnico: em geral não). Se **não** combinar, faça o vídeo normal: `"tema": "normal"`, `"musica": "base"`, sem selo de Natal, sem calendário até o 24 (o motor troca pela `roleta` de serviços), urgência sem "ceia" e CTA sem Natal. Em caso de dúvida, normal.

**Cada vídeo diferente do anterior (regra fixa)**
Não repita a receita do último cliente. Antes de roteirizar, releia os casos em `references/casos/` (a pasta nasce vazia e cresce com os seus clientes) e mude pelo menos: o elemento do gancho, o layout de 2 das 3 cenas de produto, o componente do meio da urgência e a interação final. Se o nicho pedir algo novo, crie (e registre em `componentes.md`).

**Cada nicho tem a sua cara (regra fixa: a skill se adapta)**
A estrutura, o motion e os componentes são os mesmos; a **identidade visual muda por nicho** e as cores vêm sempre da marca. O motor lê `scripts/estilos.py` e escolhe sozinho pelo `nicho`/nome (ou force com `"estilo"` no roteiro):

| estilo | nichos | título | marca | imagem | cards | destaque |
|---|---|---|---|---|---|---|
| `doce` | confeitaria, padaria, café | Bricolage 800 | cursiva | quente | médios | barra |
| `beleza` | salão, estética, unhas, maquiagem | Playfair 700 (serifa reta, branca) | Great Vibes | suave, pele natural | mais redondos | traço fino |
| `festa` | artigos de festa, balões, buffet | Fredoka 700 (arredondada) | cursiva | viva, saturada | bem redondos | bloco |
| `pet` | pet shop, banho e tosa, veterinária | Nunito 900 | cursiva | natural | bem redondos | barra |
| `moda` | roupa, calçados, acessórios | Bebas Neue, MAIÚSCULA | Bebas espaçada | fria, editorial | quase retos | barra |
| `comida` | pizzaria, hamburgueria, restaurante | Anton, MAIÚSCULA | cursiva | quente forte | médios | barra |

- Ajuste fino sem mudar o preset: `"estilo_extra": {"titulo_px": 90, "maiusculas": false, "destaque": "fino", "raio": 1.2}`.
- Nicho que não está na tabela: crie um preset novo em `estilos.py` (fonte do Google Fonts em `base/fonts/`, gradação, raio, destaque) e acrescente aqui. Não reaproveite o visual de outro nicho só porque "já funciona".
- Destaque de cor vem de `ac`; cor da marca (`c1`) entra em cards, checklist e transição. Não usar dourado em texto (vale para todos).

**Base (da versão cinematográfica)**
- Produto em tela cheia com a mesma gradação quente em toda mídia (`GRADE`/`gradua()`), vinheta e grão de filme animado.
- Tipografia (fonte conforme o estilo do nicho): bloco **alinhado à esquerda** (x 80), fio vermelho que se desenha em cima, linhas subindo de dentro de máscara (`revela`/`esconde`). Sem caixa ou pílula atrás; a leitura vem da sombra em degradê.
- **Destaque (`*x*`) = mesma fonte, branca, com barra vermelha (`ac`) por baixo.** A pessoa reprovou a serifa itálica dourada ("fonte ruim, cor uma bosta"). Não usar dourado em texto.
- Quebra automática sem palavra sozinha na última linha; `|` força quebra.

**Elementos de motion (da versão anterior, que a pessoa pediu de volta)**
- Produto em rodízio de 3 layouts: tela cheia com corte · **2 cartões com borda branca entrando inclinados de lados opostos** sobre fundo desfocado, flutuando · **tela dividida** com costura dourada (`"layout"` força um).
- Urgência: (1) palavras gigantes batendo uma por linha, **sem tremor**; (2) **calendário em card branco**, com os dias entrando e o anel andando de hoje até o 24, o 24 ficando vermelho e o chip "Ceia · 24/12", mais "faltam N dias" rolando até o número real (pela data, nunca inventado); (3) **card com as mãos no produto** subindo girando.
- **Título do CTA em até 2 linhas** (≤ ~20 caracteres): com 3 linhas ele encosta no botão. Fonte larga (Playfair, Fredoka) pede frase ainda mais curta.
- **WhatsApp sempre GRANDE** (regra fixa): botão verde ocupando quase a largura toda (920×150, texto 54 px) e o número logo abaixo em 112 px, o maior texto da tela do CTA. Nunca diminuir para caber outra coisa: se faltar espaço, diminua as fotos.
- CTA: foto do produto em tela cheia ao fundo, **3 fotos em leque flutuando**, nome em cursiva, título editorial, botão verde revelado da esquerda com brilho passando, 2 toques, número e @.
- Transições em rodízio, **sempre suaves** (a pessoa achou o corte seco e o clarão branco abruptos): luz quente · painel na cor da marca com fio dourado · fusão escurecendo na cor escura da marca · íris com anel dourado. Cada uma dura ~0,8–1 s com ease `sine`/`power2` (nunca `expo` seco nem flash branco), e a cena que entra chega com empurrão leve de zoom. **Corte dentro da cena vira fusão** (`XF` = 0,45 s: a mídia anterior fica por baixo e a nova aparece por cima).
- **Fade de saída obrigatório:** no último ~1,1 s a imagem escurece até o preto (`saida()`, campo `"saida"`: true · segundos · false) e a música some junto (1,6 s em `trilha.py`). Vídeo nunca termina cortado.
- Câmera no ritmo: empurrão de zoom a cada 2 batidas (mais forte no tempo 1).

**Motion graphics interativos (o que prende a pessoa; a pessoa pediu "interações", sem 3D)**
- **Anotações no produto** (`"anotacoes"` na cena de produto: `x`, `y`, `texto`, `lado`, `de`, `dur`): ponto pulsando em cima do produto, linha que se desenha e rótulo. Só rotular o que se vê na imagem ("camadas de recheio", "morangos", "calda"), nunca sabor ou ingrediente que não dá pra ver. Pegue `x`/`y` olhando um quadro do snapshot.
- **Notificações do WhatsApp chegando em pilha** (`"notificacoes"` na urgência, 3 frases curtas de cliente perguntando, sem números nem preço) sobre o "Dezembro lota rápido".
- **Conversa do WhatsApp no CTA** (`"conversa"` no CTA): barra do chat com a foto do perfil e "online", digitando…, mensagem do cliente e ✓✓ ficando azul. Depois o botão e o número grandes.
- **Gancho nunca vazio:** sempre um elemento junto com a frase (padrão: cronômetro + selo da data).
- **Componentes são um cardápio, não fixos.** Troque o elemento quando o nicho pedir ou a pessoa pedir: o cronômetro combina com encomenda/prazo (confeitaria, pizzaria), mas numa loja pode dar lugar ao checklist, às notificações ou a uma anotação. No gancho: `"cronometro": false` desliga; `"cronometro": {"cx":540,"cy":610,"raio":190}` move; `"checklist"`, `"notificacoes"` e `"anotacoes"` também funcionam no gancho. Nas cenas de produto, escolha entre lupa, coração, enquete e anotação; na urgência, entre notificações, ticket e checklist. Se nenhum servir, crie um componente novo (ver "Biblioteca criativa").
- **Produto com interação em toda cena:** lupa no detalhe, toque duplo com coração, enquete de story na tela dividida (catálogo completo em `references/componentes.md`).
- **Anotações sempre legíveis:** ponto grande com anel escuro, linha branca com contorno escuro e etiqueta escura com borda vermelha. Sem isso some em fundo claro (a pessoa reclamou).
- Sem câmera 3D nem efeitos pesados de render: a pessoa recusou.

**Lote de 18/12 (feedback dos 4 primeiros):** os vídeos ficaram parecidos entre si, a música incomodou e o texto estava genérico. Regras:
- Variar de um vídeo para o outro a estrutura (nem sempre gancho→3 produtos→urgência→CTA), o ritmo (rápido x calmo/premium), o visual do nicho e os componentes (calendário, notificações e conversa não entram em todos).
- Copy específica do negócio (o diferencial que o perfil mostra: "óculos em 30 minutos", "aliança em ouro 18k"), frases de 3–6 palavras, tom local. Proibida frase que serve para qualquer loja.
- Trilha com cara diferente por nicho.
- Em lote, a pessoa pode autorizar render direto com marca d'água; ela revisa em /videos antes do envio.

**Proibido**
- Clip-art: bolas de Natal, estrelinhas, selo giratório, confete, mãozinha. Também bokeh, neve e fundo de cor chapada.
- Tremor ("shake") na imagem.
- **Quadro congelado:** o motor recua o início do vídeo ou desacelera o clipe para nunca acabar antes da cena. Se o lint avisar `video_slot_outlasts_source`, resolva antes de mostrar.

**Som e entrega**
- Só a música, sem efeitos sonoros. Jingle Bells sintetizado é o padrão; `"musica"` troca (`"jingle"`, `"base"` ou caminho de arquivo, com corte e fade).
- Marca d'água discreta: selo com o nome da sua empresa a 24% e linhas finas "PRÉVIA · NÃO AUTORIZADO PARA POSTAGEM" a 16%. O nome vem da variável de ambiente `MARCA_DAGUA`; no template cartaz, da constante `MARCA_DAGUA` em `roteiros.js`.
- Conferir quadros no início e no meio de cada cena e em t±0,1 s das trocas.
- Se a pessoa disser "tá pobre", não empilhar clip-art: melhorar direção/motion ou pedir um vídeo de referência.

## Estrutura (30 s)

| tempo | cena | o que entra |
|---|---|---|
| 0–3 | `gancho` | frase grande já legível no 1º quadro, sobre o produto desfocado; destaque pulsa |
| 3–15 | 3× `produto` (4 s) | rodízio tela cheia / 2 cartões inclinados / tela dividida, legenda editorial à esquerda (sem caixa) |
| 15–25 | `urgencia` | 3 batidas: palavras gigantes batendo sobre produção · calendário em card com anel até o 24 + "faltam N dias" · card com mãos no produto + "garanta antes…" |
| 25–30 | `cta` | 3 fotos em leque, nome da marca, "Garanta sua …", botão do WhatsApp tocado 2×, número e @ |

Entre cenas, rodízio de transições (luz, painel, clarão, íris) com soco de zoom. Algo muda na tela a cada ≤3 s. Até 1 min: depois do CTA, felicitação + marca, sem CTA novo (acrescentar cena se pedirem).

## Passo a passo

**Onde fica cada coisa (vale em qualquer chat/pasta):** os scripts oficiais são `~/.claude/skills/video-negocio-local/scripts/` (em `scripts/...` abaixo, use esse caminho absoluto). A campanha pode ficar em qualquer lugar. Pré-requisitos: Python com Pillow, numpy, scipy e rembg; Node; ffmpeg e ffprobe no PATH.

### 1. Coleta do perfil (navegador embutido, sem login)
1. Suba o receptor: `PYTHONUTF8=1 python scripts/receptor.py <pasta_da_campanha> 8792` (em segundo plano).
2. Abra `https://www.instagram.com/<handle>/`. Leia bio, link do WhatsApp, destaques. Pegue os códigos dos posts:
   `localStorage.igdump='[]'; [...new Set([...document.querySelectorAll('a[href*="/p/"],a[href*="/reel/"]')].map(a=>a.getAttribute('href').split('/').filter(Boolean).pop()))]`
   (sem login aparecem ~12 posts.)
3. Para cada post: navegue para `https://www.instagram.com/p/<codigo>/` e rode o conteúdo de `scripts/coleta_post.js` (acumula vídeo + fotos 1080 em `localStorage.igdump`). Faça em lotes com `browser_batch`.
4. Envie para o receptor **navegando** (o Instagram bloqueia `fetch` para localhost por CSP):
   `location.href='http://localhost:8792/r/<slug>#'+encodeURIComponent(JSON.stringify({handle:'<handle>',posts:JSON.parse(localStorage.igdump)}))`
   As mídias caem em `<campanha>/<slug>/ig/`. Não use instaloader / API privada (bloqueados e desnecessários).
5. **Abra o cardápio/catálogo online da bio** (Cardápio Web, ZaperMenu, site próprio): costuma ter a foto limpa de cada produto, o nome certo e os ingredientes. Salve em `<slug>/menu/`. No Cardápio Web, tirar `thumb_` do endereço da foto dá o tamanho cheio; a lista só carrega rolando a página (com o navegador oculto, `setTimeout` trava: use a rolagem e o `wait` da ferramenta). A legenda que `coleta_post.js` devolve pode ser de outro post do perfil: não use para datar nem para atribuir oferta.
6. Se os 12 posts recentes forem quase só panfletos, colete os mais antigos e os destaques com foto de produto.

### 2. Curadoria
`python scripts/folha.py <slug>/ig 1.5` → `folha.jpg` (quadros numerados) + `folha_cores.txt`. Olhe a folha e classifique cada item: **produto** / pessoal / arte. Escolha mídias só de produto, as de maior resolução (fotos 1080 > capas 640). Cores: tire do logo/identidade do perfil (não da paleta automática das fotos); a de Natal (vermelho) entra só como destaque.

### 3. Roteiro
Crie `<slug>/roteiro.json` (modelo completo em `references/roteiro-exemplo.json`; nichos e ganchos em `references/nichos.md`). Campos: `nome, marca, marca_sub, handle, whatsapp, tema ("natal"), musica ("jingle" padrão | "base" | arquivo), fonte, cores {c1 marca, c2 escuro, c3 claro, ac destaque, ouro}, dur, cenas[]`.
- Texto com `*palavra*` = destaque branco com barra vermelha por baixo; `|` força quebra de linha. Frases curtas (≤ 7 palavras).
- Mídia: `{"src": "ig/arquivo", "ini": s (vídeo), "zoom": "in|out", "foco": "50% 40%", "recorte": [x,y,w,h]}`.
- A soma das durações das cenas tem que dar `dur`.

### 4. Montagem
```
PYTHONUTF8=1 python scripts/motor.py <slug>
PYTHONUTF8=1 python scripts/trilha.py <slug>
cd <slug> && npx hyperframes lint      # 0 erros; avisos de "nested_structure" são esperados
```

### 5. Storyboard (sem render)
Servidor da campanha: `PYTHONUTF8=1 python scripts/storyboard.py <pasta_da_campanha> 8793`. Página `http://localhost:8793/sb/<slug>`:
- **Assistir sem renderizar** (topo da página): player ao vivo da composição com a trilha — tocar/pausar (espaço), barra para arrastar, botões que pulam para cada cena; respeita a chave da marca d'água. É o que a pessoa usa para aprovar antes de qualquer render.
- **Atualizar quadros**: tira os quadros-chave de cada cena duas vezes (com e sem marca d'água) via `hyperframes snapshot`, sem renderizar.
- **Chave "Marca d'água"**: alterna os quadros entre com/sem.
- **Exportar storyboard (PNG)**: folha com os quadros na versão da chave (para mandar ao cliente).
- **Renderizar com marca d'água** → `renders/<slug>-previa.mp4` · **Renderizar sem marca d'água** → `renders/<slug>-final.mp4`. Status e player do MP4 aparecem na página.
Antes de mandar, confira você mesmo os quadros: textos cortados, palavra sozinha na linha, rosto/vida pessoal aparecendo, calendário, CTA, quadro congelado, e se algum quadro parece template de Canva.

### 6. Render
- **Prévia para o cliente** (padrão): `python scripts/render.py <slug>` → `-previa.mp4`, com marca d'água discreta: selo com o nome da empresa + linhas "PRÉVIA · NÃO AUTORIZADO PARA POSTAGEM" (selo + linhas diagonais finas, baixa opacidade): dá pra ver bem o produto, mas postar fica ruim e cortar não tira.
- **Final** (depois que o cliente fechar): `python scripts/render.py <slug> --sem-marca` → `-final.mp4`.
- A marca é uma chave no próprio `index.html` (`<html data-marca-dagua="on|off">`); a versão sem marca sai de uma cópia temporária, sem rebuild. Texto da marca no roteiro: `"marca_dagua": {"texto": "SUA MARCA", "linha": "PRÉVIA · NÃO AUTORIZADO PARA POSTAGEM"}` (padrão; só mude se a pessoa pedir).
- **Versão leve para WhatsApp é padrão (regra fixa):** o render.py sempre gera também `<nome>-zap.mp4` (~15 MB, mesmo 1080×1920) — é ESSE que vai para o cliente pelo zap; o arquivo cheio (~160 MB) fica para postar. Só `zap.py <video> <MB>` à mão para outro tamanho; `--sem-zap` desliga.
- ~3–5 min cada; rode em segundo plano. Confira com ffprobe (30 s, 1080×1920, áudio) e mande o arquivo.
- **Pasta de entrega para outro agente (regra fixa):** o render.py roda `entrega.py` sozinho e atualiza `<campanha>/_entrega/`: `<Cliente> - Prévia.mp4` / `<Cliente> - Final.mp4` (versão leve), `entrega.json` (cliente, whatsapp, arquivo, tipo, mensagem, enviado) , `LEIA-ME.md` com as instruções de envio e `PROMPT-AGENTE.md` (texto pronto para colar no agente que envia). O nome vem do campo `"cliente"` do roteiro.json: **a pessoa passa o nome do cliente junto com o pedido; grave em `cliente`** (sem isso usa `nome`). Mensagem de envio opcional em `"mensagem_envio"`. O agente que envia marca `enviado: true`; um render novo volta para `false`.
- Depois de cada render, rode `python scripts/downloads.py <pasta_da_campanha>` e abra `http://localhost:8793/videos`: página com todos os vídeos da campanha (prévia, final, leve, antigos): **Assistir** toca ali mesmo pelo servidor, sem baixar; **Baixar** salva o arquivo.

## Template "começo · meio · fim" (cmf)

Segundo formato da skill, além do motor (roteiro.json). Use quando pedirem um vídeo com **mais animação**, no ritmo das referências do Pinterest. São 30 s com uma troca a cada batida (pop de 118 bpm, cerca de 2 s por momento).

| tempo | momento | o que acontece |
|---|---|---|
| 0–2,3 | abertura (creme) | cartão com a foto da fachada entra voando, "em <cidade>", nome em 2 linhas batendo |
| 2,3–4,3 | categoria (escuro) | foto do ambiente com câmera empurrando e luzes; frase + 2 palavras |
| 4,3–8,4 | serviços 01 e 02 | chicote com desfoque; cartão + número gigante vazado correndo; o 02 termina com mergulho no cartão |
| 8,4–10,4 | serviço 03 + **lente 3D** | gota de vidro (three.js, adaptada do bloco glass-hero) passa ampliando a foto; na batida o fundo vira "frase + PALAVRA" e a lente para na palavra |
| 10,4–14,5 | diferencial (creme) | estouro de luz; objeto recortado (rembg) sobe com rastro; corte de enquadramento; etiqueta presa com alfinete cai balançando; palavra com sublinhado à mão |
| 14,5–18,6 | Natal (escuro) | ponto escuro nasce na última letra e vira a cena; "o Natal tá chegando" com luzes; câmera sobe pro calendário; anel anda de hoje até o 24; "faltam N dias" |
| 18,6–20,6 | urgência | chicote vertical; 5 pedaços de frase batendo |
| 20,6–24,7 | transformação (creme) | corte com flash; antes/depois com scanner e clarão; o cartão vira e troca de par; palavra forte |
| 24,7–26,2 | vantagens | o cartão encolhe e vira foto; etiqueta com 3 checks; 3 fotos flutuando |
| 26,2–30 | **celular 3D + CTA** | iPhone 3D (modelo do bloco vfx-iphone-device) sobe girando e chega perto; conversa de WhatsApp: 2 mensagens do cliente, ✓✓ azul, "digitando...", 2 respostas; recua; botão verde grande + número |

Por cima de tudo: vazamento de luz quente nas trocas, grão, vinheta, assinatura com nome + cidade.

**Como montar**
1. Crie `<projeto>/cmf.json` copiando `references/cmf-exemplo.json` (exemplo fictício preenchido). Todos os textos, fotos, WhatsApp, @, data de hoje e as mensagens do chat estão lá.
2. `PYTHONUTF8=1 python scripts/cmf.py <projeto>` → `index.html` (marca d'água ligada) + fontes, gsap, `models/iphone.glb` e grão.
3. **Sem música por padrão** (pedido da pessoa em 19/12). Para ligar: `"musica": "pop"` no cmf.json e depois `python scripts/trilha.py <projeto>`. As cenas continuam cortando no tempo de 118 bpm.
4. Lint → storyboard/player. Nada de render antes da aprovação.

**Cores:** `"cor"` = cor principal da marca. O script gira o vídeo inteiro para o matiz dela, mantendo a luminosidade, então o creme vira um claro da marca e o escuro vira um escuro da marca. Verde do WhatsApp, vermelho do Natal e a tela do chat não mudam. `"cores_fixas": {"#hex_do_template": "#novo"}` troca um tom exato.

**O que pedir/preparar para outro cliente**
- 1 foto de abertura (fachada/vitrine), 1 do ambiente, 3 de serviço/produto (recorte 900×410), 2 fotos extras para o final.
- Diferencial: um objeto recortado em PNG (troféu, produto-estrela, selo, embalagem) via rembg. Ajuste `dif_x/dif_y/dif_w/dif_h` ao tamanho dele e `iris_x/iris_y` para a última letra da palavra do diferencial.
- Transformação: 2 pares antes/depois. Fora de estética, use "cru → pronto", "vazio → decorado" etc. e troque `ad_rot_antes/ad_rot_depois`.
- Mensagens do chat: nunca prometa preço, prazo nem horário que o dono não confirmou.
- Palavras grandes (`nome1/2`, `lente_palavra`, `dif_palavra`, `ad_palavra`) devem ser curtas; se não couber, baixe `nome_tamanho`, `lente_tamanho`, `dif_tamanho` e `ad_tamanho`.

**Cuidados**
- A lente e o celular carregam three.js de um CDN, então o render precisa de internet.
- Todo elemento que entra animado leva estado inicial em `tl.set(..., 0)`, porque com `immediateRender:false` ele aparece antes da hora.
- Confira os quadros na troca de cada batida e no celular de perto (a conversa precisa ser legível).
- Fonte do template: `assets/templates/comeco-meio-fim.html`.

## Template "vitrine" (serve para qualquer nicho)

Terceiro formato. É mais elegante e mais "produto" que o cmf: a foto mora dentro de uma palavra, os produtos ficam pendurados numa vitrine, e há 3D leve (lupa, objeto e celular). **Não é só para joia**: a lupa amplia o detalhe de qualquer produto, o objeto 3D tem tipo, e a conversa e os textos vêm do JSON. Testado com joalheria e com confeitaria.

| tempo | momento | o que acontece |
|---|---|---|
| 0–3,4 | palavra-máscara | colunas de fotos rolando; nome + local; selo; foto do produto dentro da PALAVRA; a câmera atravessa a letra |
| 3,4–10,1 | vitrine suspensa | 4 produtos pendurados por fio balançando, câmera de lado; frase com destaque |
| 10,1–14,3 | segundo público | íris abre sobre vídeo/foto; 2 cortes de enquadramento na batida com clarão; frase dividida entrando de lados opostos |
| 14,3–17,2 | **lupa 3D** | lente de vidro com aro dourado (three.js) passa pela foto e para no detalhe (`lupa_alvo`) |
| 17,2–19,6 | **objeto 3D** | `aliancas` (2 anéis se encaixando) · `gema` · `caixa` (presente com laço) · `nenhum`; a foto atrás escurece |
| 19,6–22,6 | faixas | 3 fitas cruzando com informação **confirmada** (bio/dono) + frase com sublinhado à mão |
| 22,6–30 | **celular 3D + CTA** | iPhone sobe e fica ~3,7 s de perto: 2 mensagens do cliente, ✓✓ azul, "digitando...", 2 respostas; recua e fica na tela; frase com sublinhado, botão verde grande, número |

Por cima: vazamento de luz quente em toda troca, brilho passando, grão, assinatura no topo.

**Como montar**
1. Crie `<projeto>/vitrine.json` copiando `references/vitrine-exemplo.json` (exemplo fictício preenchido). `campos.fotos` (≥ 2, ideal 6) alimenta as colunas e é o padrão de toda foto não informada.
2. `PYTHONUTF8=1 python scripts/vitrine.py <projeto>` → `index.html` com marca d'água + fontes, gsap, `models/iphone.glb` e grão.
3. Sem música por padrão; `"musica"` no JSON liga (depois `python scripts/trilha.py <projeto>`).
4. Lint → snapshot em 15,6 s para acertar `lupa_alvo` (coordenadas na tela 1080×1920, foto em cover: ponto de partida e ponto onde a lupa para) → storyboard/player. Nada de render antes da aprovação.

**Textos:** `*palavra*` = destaque dourado (vale para `frase_abertura`, `frase_vitrine`, `frase_destaque`, `frase_info` e `frase_cta`). Em `frase_info` e `frase_cta` o sublinhado à mão se posiciona sozinho embaixo do último destaque. `mascara_palavra` em maiúsculas: até ~8 letras fica em 178 px; mais longa, o script reduz. A frase do CTA cresce para cima e cabe em 1 ou 2 linhas sem bater no botão.

**Cores:** `"cor"` gira só a família vinho/rubi para o matiz da marca, mantendo a luminosidade. O dourado só muda com `"destaque"`. Vermelho de Natal, verde do WhatsApp e tela do chat não mudam. `"cores_fixas"` troca um tom exato.

**Por nicho (exemplos)**
- Joalheria: PRESENTE · alianças · lupa na pedra.
- Confeitaria: ENCOMENDA · caixa · lupa no recheio.
- Loja de roupa: LOOK · caixa · lupa no tecido.
- Ótica: ÓCULOS · nenhum · lupa na lente.
- Pet: MIMO · caixa · lupa no petisco.

**Cuidados**
- Rótulo da vitrine só com o que se vê na foto.
- Faixas e respostas do chat nunca prometem preço, prazo, horário ou estoque que o dono não confirmou.
- three.js vem de CDN, então o render precisa de internet.
- O template fica em `assets/templates/vitrine.html`.

## Template "contínuo" (movimento contínuo, 22,5 s)

Quarto formato, para quando pedirem **movimento contínuo**, "uma cena puxando a outra" ou quando o cliente vende pela conversa (pedido, cartãozinho, entrega).

| tempo | camada | o que acontece |
|---|---|---|
| 0–2,4 | Flight | 7 fotos com margem de papel em profundidade (paralaxe), cartão com logo, local e selo; 2 fitas cruzam na frente; o cartão gira 180° e o verso é a foto do post |
| 2,3–8,9 | Social | a foto recua e vira post; coração; rolagem até o 2º post; coração; o celular aparece sobre a mesa; notificação + 2 balões (pergunta e resposta **confirmada**) |
| 8,3–11,1 | Note | cartãozinho sobe e é escrito à mão (Caveat), traço no `*trecho*`; a miniatura gira e cresce até virar o bastidor |
| 11–14 | Make | vídeo das mãos (`mk_video.src` + `ini`, recortado sozinho para 3,2 s) + frase em 3 escalas |
| 13,3–16,4 | Type | círculo na cor `acao`; pergunta em 3 blocos sobre 11 linhas repetidas |
| 15,8–19,8 | Showcase | abertura horizontal; 3 produtos passam pelo centro e se reúnem |
| 19,3–22,5 | Close | círculo revela a marca; 3 infos com check; botão do WhatsApp; cursor pressiona; número 112 px; fotos voltam; preto no fim |

**Como montar**
1. `<projeto>/continuo.json` copiando `references/continuo-exemplo.json` (exemplo fictício). `campos.fotos` precisa de ≥ 3 fotos (ideal 6–8, alimenta os cartões em profundidade e as fotos do fim).
2. `PYTHONUTF8=1 python scripts/continuo.py <projeto>` → `index.html` com marca d'água + fontes (Anton, Inter, Caveat) + gsap + grão.
3. Lint → `npx hyperframes snapshot` em 0,1 · 2,4 · 3,6 · 7,9 · 9,9 · 12,5 · 14,8 · 17 · 18,6 · 21,4 → storyboard. Nada de render antes da aprovação.

**Campos-chave:** `cores` {fundo, marca, claro, destaque, acao}; `logo` (PNG branco com alfa; vazio = nome em Anton); `foto_heroi`/`post1_foto` + `foco_heroi`/`foco_post1` (object-position; puxe o produto para o centro); `frase_post1/2` (`|` força quebra, evita palavra sozinha); `msg_cliente`/`msg_loja`; `bilhete` (`\n` quebra, `*trecho*` sublinhado); `frase_mk`, `pergunta`, `vitrine_titulo` e `cta_titulo` (`|` quebra, `*x*` destaque, pontuação gruda sozinha); `produtos` [{foto, nome, foco}] × 3; `infos` × 3; `whatsapp`, `rodape`.

**Cuidados**
- A resposta do balão, os chips e as infos só levam o que a loja confirma (bio, site, artes dela).
- Frame de vídeo do Instagram pode vir com 480×854 e com texto queimado: recorte antes (`media/`), senão aparece faixa preta ou letreiro.
- Fotos com muito fundo vazio (parede) pedem `foco_*` em "50% 85%".
- Sem logo (`logo` vazio), o nome no fechamento fica numa linha e encolhe sozinho para caber.
- Sem música por padrão. Em 30 fps; o guia usa 60 (mude `--fps` no render se a pessoa pedir mais fluidez).

## Template "colagem" (colagem 2.5D em stop-motion, 30 s em loop)

Quinto formato. Use quando pedirem "colagem", "estilo cartaz/retrô", "igual ao Birds aren't real", ou um vídeo com humor e multidão. O melhor encaixe é **comida e delivery**, com produto que abre em camadas (burger, bolo, açaí, sanduíche). Serve para outros nichos com `"veiculo": "caixa"` (sem moto) e `"frente": []` (sem folhas).

| tempo | cena | o que acontece |
|---|---|---|
| 0–1,95 | gancho | 2 cartazes se cruzam na frente do produto-monumento em tom de papel; a moto chega |
| 1,95–4,7 | recuo | câmera única recua e a multidão com cartazes sobe |
| 4,7–7 | avião + produto | faixa puxada por avião; o produto real entra na frente |
| 7–10,5 | camadas + mergulho | o produto abre, ganha etiquetas, a câmera entra nele |
| 10,5–15,6 | desfile | 3 produtos, 3 painéis de cor, "TEM" + PALAVRA |
| 15,6–21 | caixa + entrega | o 3º produto cai na caixa com a logo; a câmera recua e a caixa está na moto, na cidade |
| 21–24 | combo | a câmera entra na caixa e as peças saem dela com etiquetas |
| 24–28,9 | CTA | logo, chamada, produto remontando, WhatsApp grande e número |
| 28,9–30 | emenda | cartaz passa e revela o primeiro quadro (loop) |

**Como montar**
1. `<projeto>/colagem.json` copiando `references/colagem-exemplo.json` (exemplo fictício). Imagens em PNG recortado, ou foto com `"recortar": true` (rembg) e, se precisar, `"caixa": [x0,y0,x1,y1]`. A borda de papel entra sozinha.
2. `PYTHONUTF8=1 python scripts/colagem.py <projeto>` gera `index.html` com marca d'água, `cena.js`, kit e fontes. Sem música.
3. `npx hyperframes lint`, depois storyboard. Conferir 0,5 · 3,5 · 6 · 8,6 · 11,8 · 13,3 · 15,3 · 15,9 · 17,8 · 19,5 · 22,9 · 26,5. Nada de render antes da aprovação.

**Material mínimo:** logo em PNG, 1 produto-herói bem de frente, 3 produtos do desfile e 1 a 3 peças do combo.

**Campos-chave**
- `heroi`: `{"foto", "cortes": [.35,.65]}` fatia uma foto só em até 5 camadas (fração da altura, de cima para baixo); sem `cortes`, fica inteiro. Ou `{"camadas": [...]}` com PNGs já alinhados na mesma tela. **Produto redondo visto de cima** (pizza, torta, bolo): `"fatias": {"centro": [.5,.47], "cortes": [[fx,fy], ...]}` abre em fatias a partir do centro (3 a 9 cortes na borda, em fração da imagem, sentido horário) e remonta fatia por fatia no CTA. Exemplo: `references/colagem-pizza-exemplo.json`. `etiquetas`: `x` e `alvo[0]` em px da tela, `y` e `alvo[1]` em relação ao centro do produto.
- `cores`: `marca` recolore painéis, cartazes, moto, avião e multidão; `destaque` recolore o céu e os realces.
- `gancho` (2 cartazes de 2 linhas), `cartazes` (5), `torcida` (3), `entrega` (4 pedaços), `desfile` (3 com `palavra` e `w`), `combo` (até 3 com `x,y,w,r`), `combo_etiquetas`, `cta`, `loop`. Texto longo encolhe sozinho, mas palavra curta fica mais forte.

**Cuidados**
- `entrega`, `torcida` e `faixa_aviao` só falam em delivery se o cliente entrega mesmo.
- Etiqueta e palavra do desfile só com o que se vê na foto. Foto antiga: confirmar cardápio com o dono.
- Foto cortada na borda original tem que sangrar para fora da tela naquele lado, senão aparece um corte reto.
- O mundo anda a 12 quadros/s de propósito; `?fluido` na URL mostra liso. No navegador a cena da multidão pode engasgar; no MP4 não.
- Trocou de cliente? Mude as frases, a ordem das cores e o desfile, para não virar cópia do anterior.

## Template "cartaz": preferido para comida e para produto com foto boa

Junta uma palavra grande por vez, que forma a frase, com um cartaz animado de hamburgueria. ~22 s, 1080x1920, 60 fps, sem som, canvas puro (`draw(t)`), celular 3D de perto e WhatsApp grande no fim. Pasta: `assets/templates/cartaz/`. Exemplo fictício que já roda: `exemplo` em `roteiros.js`, com imagens em `clientes/exemplo/`.

**Como montar**
1. Copie `assets/templates/cartaz/` para `<campanha>/_cartaz/` e rode `npm install` lá dentro (instala o Playwright; usa o Chrome já instalado). PNGs recortados (`scripts/recorta.py`) e `avatar.png` (logo quadrada) vão em `clientes/<slug>/`.
2. Acrescente um bloco em `roteiros.js`: `slug`, `onde` (bairro/cidade), `cores`, `cenas`. A última cena é sempre celular + CTA.
3. `node foto.mjs <slug> folha.jpg 0.33` e olhe a folha inteira; depois instantes em tamanho maior: `node foto.mjs <slug> z.jpg 3.9,11.5`.
4. `node render.mjs <slug>` = prévia com marca d'água; com `final` no fim = sem marca. Depois `scripts/zap.py <mp4> 14`.

**Blocos de cena (combine 7 a 9, nunca na mesma ordem do cliente anterior)**

| campo | o que faz | bom para |
|---|---|---|
| `linhas` | palavra grande; entradas `blur`, `letras`, `zoom`, `bate`; `hl` marca-texto, `contorno` desenha a cápsula | gancho e frases |
| `parede` | nome do produto repetido no fundo; o produto entra girando e sai (`in:'gira'/'giraB'`, `sai`), ~0,95 s cada | 3 produtos em sequência, um fundo por cor |
| `camadas` (no objeto) | a foto cai fatiada, fica aberta com etiquetas dos ingredientes e fecha. `cortes` em fração da altura, `abre`, `fecha`, `rot:[{t,y,k,l}]` | hambúrguer, bolo, sanduíche |
| `fila` | vitrine que anda um item por vez, com nome e ingredientes | cardápio com 4 a 6 itens |
| `orb` + `estrelas` | produtos em órbita em volta do principal | marca com tema de espaço |
| `cartaz` + `selo` + `tarja` | palavra gigante, 2 produtos, selo girando e tarja que digita | auge do vídeo |
| `macro` + `chao` + `placa` | começa colado no produto e recua; o molho sobe com a chamada; a placa cai balançando | última cena antes do celular |

Transições (`tr.t`): banda, chicote, iris, diagonal, zoom, giro, vaza (luz), sobe.

**Regras aprendidas**
- Um recurso exclusivo por cliente (órbita, fila de produtos, mascote, espaço kids...). A frase nasce do jeito que a marca fala, inclusive no sotaque da cidade.
- Etiqueta de ingrediente só se estiver no cardápio **e** fizer parte da foto. Nome do produto igual ao do cardápio.
- Preço e oferta com prazo ficam fora, a não ser que sejam o assunto; produto "edição do mês" vence o vídeo.
- 1º quadro com nome e bairro, e assinatura no topo: o motor faz sozinho com `onde` + `cta.marca`.
- No cartaz, a palavra fica acima dos produtos, não atrás. Palavra com acento (AÇAÍ) precisa de `dy` e `max` menor, senão a tarja cobre o acento.
- Mascote ou cena com fundo escuro recorta mal: use a foto em cartão (`carta:1`).
- Palavra em Anton (`f:'a'`) com acento precisa de `gap` na linha de cima.
- Destaque sempre em Inter ou Anton, nunca `f:'s'` (serifa, reprovada). `contorno` em palavra larga: tamanho até ~205 px, senão encosta na borda.
- Sem WhatsApp público: `cel.app:'instagram'`, `cta.ig:1` e o @ no lugar do número.
- `scripts/entrega.py` não conhece este template: copie o `-zap.mp4` para `_entrega/` à mão e não rode o script nessa campanha (ele apaga o que não reconhece).

## Armadilhas conhecidas
- O servidor do storyboard roda fora do Git Bash: ele mesmo acha ffmpeg/ffprobe (`~/bin`) e o bash do Git (não o do WSL) e passa `HYPERFRAMES_FFMPEG_PATH`; sem isso o snapshot falha com "FFmpeg is required".
- GSAP: nunca posicionar tween em tempo negativo (empurra a timeline inteira; o motor já evita).
- `transform` no CSS de elemento que o GSAP anima = erro de lint; use opacity no CSS e x/y/scale no GSAP.
- Muitos `filter: blur` (>~30 elementos) fazem o render sair preto.
- Não animar `letterSpacing` (o lint barra): anime x/opacity.
- `tl.fromTo` com `immediateRender:false` não aplica o estado inicial antes do início: estado inicial invisível vai no CSS (`opacity:0`).
- Vídeos do Instagram sem login vêm em 720×1280 — bom para tela cheia; fotos de carrossel em 1080×1080 → Ken Burns em `cover`.
- o ffmpeg precisa ter libx264; use `PYTHONUTF8=1` no Windows.

## Biblioteca criativa (sempre consultar e sempre alimentar)

- **Antes de roteirizar:** leia `references/componentes.md` (o que já existe) e a tabela "Criatividade por nicho" em `references/nichos.md`. Escolha os componentes do nicho: pelo menos 1 no gancho, 1 interação por cena de produto, 1 de demanda na urgência e a conversa no CTA. O início nunca pode ficar vazio.
- **Durante:** se o nicho pede algo que não existe (ex.: antes/depois, rastreador de entrega), implemente no motor como função reutilizável com campo no roteiro, nunca como gambiarra só daquele vídeo.
- **Ao terminar cada vídeo (obrigatório):**
  1. Registre todo componente novo em `componentes.md` (função, campo, quando usar, cuidado) e a ideia por nicho em `nichos.md`.
  2. Se mexeu numa cópia dos scripts, copie de volta `*.py`, `*.js` e `base/` para `scripts/`. Fonte ou SVG novo reutilizável vai para `scripts/base/` ou `assets/`.
  3. Crie `references/casos/<slug>.md`: perfil, cores, componentes usados, o que foi reprovado e as mídias que funcionaram.
  4. Toda crítica da pessoa vira regra em "Padrão visual e de som".

## Ao terminar um cliente
Liste para a pessoa: arquivo final, o que veio de onde (WhatsApp lido do panfleto etc.), e o que pedir ao dono (oferta, prazo de encomenda, horários de 24/25) para a versão final.

## Correções de 18/12 (tarde): valem para todo vídeo daqui pra frente
- **Proibido imagem pulando no ritmo** (soco de zoom, pulso na batida, palavras gigantes batendo, tremor). O motor já não faz mais.
- **Vídeo parado = reprovado.** Câmera sempre viajando (pan/zoom/órbita suave), chicotada/máscara entre cenas, texto cinético, objetos com física (balanço, queda, rolagem). Nada de cena que é só foto + frase.
- **Cada cliente tem uma linguagem de motion própria** ligada ao produto (ex.: joalheria = joias penduradas balançando + palavra-máscara). Não reaproveitar a mesma sequência de cenas entre clientes: o motor por tipos de cena gera vídeos "Ctrl+C Ctrl+V".
- **Abertura mostra de onde é:** nome da loja + bairro/cidade no 1º quadro, e assinatura discreta no topo durante o vídeo.
- **Contraste e tamanho sempre conferidos:** todo texto sobre foto tem fundo escuro translúcido (chip) ou sombra forte; nada de texto claro sobre área clara. Texto de apoio nunca abaixo de ~30 px; títulos 100–130 px.
- **Fonte padrão limpa: Inter (700/800)** em títulos e legendas. Destaque = mesma fonte em cor de destaque (sem serifa, sem itálico, sem cursiva).
