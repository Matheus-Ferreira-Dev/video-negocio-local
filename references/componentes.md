> **Tudo aqui é trocável.** Cada cena aceita qualquer componente que faça sentido; o padrão do motor é só o ponto de partida. Desligar o cronômetro do gancho: `"cronometro": false`; mover: `"cronometro": {"cx","cy","raio"}`. `checklist`, `notificacoes` e `anotacoes` funcionam no gancho e na urgência (podem aparecer mais de uma vez no vídeo).

# Biblioteca de componentes de motion

Tudo aqui já existe em `scripts/motor.py` (função) + `scripts/base/estilo.css` (classe) e liga pelo `roteiro.json`.
**Regra:** todo componente novo criado para um vídeo entra aqui (nome, função, campo do roteiro, quando usar, cuidado) e nos scripts da skill, no mesmo dia.

Critério de um bom componente: é **interativo** (simula toque, mensagem, escolha, zoom), **aponta para o produto real** e não precisa inventar dado. Clip-art solto (bola, estrela, selo, confete) não entra.

## Gancho (0–3 s): nunca vazio
| componente | função | roteiro (cena `gancho`) | quando usar | cuidado |
|---|---|---|---|---|
| Cronômetro | `cronometro()` | `"cronometro": true` (padrão) | gancho de prazo/urgência ("última hora", "antes que acabe") | desligue (`false`) se o gancho não fala de tempo |
| Selo com ponto pulsando | `selo_topo()` | `"selo": "Natal 2026"` | tema/data do vídeo | só fato (data, tema), nunca "vagas abertas" ou promoção |
| Montagem de produtos | `c_gancho` | `"midia": [3 itens]` | sempre | frase legível desde o 1º quadro |

## Produto (3–15 s)
| componente | função | roteiro (cena `produto`) | quando usar | cuidado |
|---|---|---|---|---|
| Layouts em rodízio | `c_produto` | `"layout": "cheio" \| "cartoes" \| "dividido"` | sempre (padrão alterna) | dividido pede 2 mídias contrastantes |
| Anotação (ponto + linha + etiqueta) | `anotacao()` | `"anotacoes": [{x,y,texto,lado,de,dur,sobe}]` | detalhe visível (recheio, acabamento, corte, tecido) | etiqueta escura com borda vermelha: legível em fundo claro. Só o que se vê |
| Lupa | `lupa()` | `"lupa": {x,y,raio,zoom,de,dur,midia}` | textura/detalhe (recheio, unha, tosa, costura) | mídia tem que ser **foto** (usa o quadro nítido); combine com anotação no mesmo ponto |
| Toque duplo com coração | `curtida()` | `"curtida": {x,y,de}` | produto "instagramável" | um por vídeo |
| Enquete de story | `enquete()` | `"enquete": {pergunta, opcoes:[a,b], escolha, de, dur}` | 2 produtos na tela (tela dividida) | sem porcentagem (seria dado inventado) |

## Urgência (15–25 s)
| componente | função | roteiro (cena `urgencia`) | quando usar | cuidado |
|---|---|---|---|---|
| Palavras gigantes batendo | `slam()` | `texto1` | 1ª batida | sem tremor de imagem |
| Notificações do WhatsApp em pilha | `notificacoes()` | `"notificacoes": [3 frases]` | mostrar demanda | perguntas genéricas de cliente, sem número/preço/prazo; avisar a pessoa que é encenação |
| Calendário em card + anel até a data | `calendario()` | automático (data de hoje) | datas comemorativas | data real |
| "faltam N dias" rolando | `contador()` | automático | quando faltam 2–23 dias | número calculado, nunca inventado |
| Card com mãos no produto | `c_urgencia` | `midia3` (+ `recorte`) | 3ª batida | recortar para mãos + produto; **nunca deixar só card + texto ("seco")** |
| Anotação no card | `anotacao()` | `"anotacoes3": [...]` | 3ª batida | rótulo curto (cabe até x 1000) |
| Vitrine de resultados | `"layout": "vitrine"` em `c_produto` | `midia` com 2–4 fotos, cada uma com `"rotulo"` | mostrar variedade de serviço/produto (salão, moda, pizzaria: sabores) | pilha de cards passando como story com barra de progresso; rótulo só do que se vê ("Mechas", "Liso") |
| Caixa de pergunta (story) | `pergunta()` | gancho: `"pergunta": {texto, resposta, de, y}` | abrir com a dúvida do cliente; resposta digitada letra a letra | resposta curta (≤ 26 caracteres), sem promessa |
| Roleta de serviços | `roleta()` | urgência: `"roleta": {prefixo, itens:[3–5], midia}` | meio da urgência em vídeo **normal** (sem Natal) ou quando o calendário não faz sentido | só serviços que o perfil diz ter (bio); `midia` = foto nítida atrás |
| Checklist "Lista da festa" | `checklist()` | `"checklist": {titulo, itens:[≤5], de, x, y}` | 3ª batida da urgência (loja, mercado, festa) | só itens que aparecem nas fotos; marca um por um |
| Etiqueta de pedido + carimbo | `ticket()` | `"ticket": {titulo, linhas:[2], carimbo, de, x, y}` | 3ª batida, mostrar "pedido garantido" | sem preço, prazo ou número; carimbo genérico ("CONFIRMADO") |

## CTA (25–30 s)
| componente | função | roteiro (cena `cta`) | quando usar | cuidado |
|---|---|---|---|---|
| Conversa do WhatsApp | `conversa()` | `"conversa": "Oi! Quero encomendar pra ceia"` | padrão | foto do perfil de `ig/perfil.jpg` (ou `"perfil"` na raiz) |
| Fotos em leque | `c_cta` | `"fotos": [3]` sem `conversa` | alternativa à conversa | — |
| Botão + número GRANDES | `c_cta` | `botao`, `whatsapp` | sempre | botão 920×150, número em 112 px: nunca diminuir |

## Acabamento global
Gradação quente (`GRADE`/`gradua`), vinheta, grão animado, transições em rodízio (luz, painel, clarão, íris), zoom no ritmo da música, assinatura cursiva no topo, marca d'água discreta.

## KIT DE MOTION APROVADO (18/12) — padrão de todo vídeo daqui pra frente
Implementação de referência: os templates em `assets/templates/`. Copie os blocos, não o roteiro.
- **Legenda cinética `kin(sel, t0, t1, {passo, giro, deriva, sai})`** — OBRIGATÓRIA em toda legenda: cada palavra é máscara, letras sobem de dentro com desfoque e giro leve, o bloco deriva devagar enquanto está na tela, o destaque (`.ch.d`) ganha brilho correndo e sai subindo letra a letra. Marcação: `<div class="... kin"><span class="ch">Palavra</span> <span class="ch d">destaque</span></div>`.
- **Palavra-máscara + atravessar a letra** (abertura): palavra gigante com a foto dentro (`background-clip:text`), revelada por clip-path; depois escala ~14× com `expo.in` e a câmera "entra" na foto. A pessoa gostou muito.
- **Fundo de colunas rolando** (`.coluna.col1/.col2`): duas colunas de fotos do produto subindo/descendo em sentidos opostos, atrás do texto, com véu escuro. Usar no CTA (aprovado: "ficou incrível") e também como fundo de cenas que ficariam vazias (`.borrada` = desfocado). Nunca deixar o meio do quadro vazio.
- **Abertura com de onde é:** nome da loja + local no 1º quadro; depois assinatura em chip escuro no topo.
- **Vitrine suspensa** (`.pend`): produtos pendurados por fio balançando (amortecido) enquanto o trilho viaja de lado.
- **Íris** sobre vídeo, **frase dividida** entrando de lados opostos, **persiana** (6 tiras) entre cenas, **anel que se desenha** (SVG stroke-dashoffset), **faixas** com informações reais da bio cruzando a tela inclinadas, **CTA subindo** com chat + botão/número grandes.
- Fonte única Inter 700/800; texto sobre foto sempre com véu/chip escuro; apoio ≥ 30 px.

## Novos do lote 18/12 (cenas e campos)

- **`"tipo": "batida"`**: cena curta de 1 frase sobre 1–2 mídias. `"efeito": "slam"` = palavras gigantes batendo (frase curta, ≤ 2 palavras por linha, senão vaza a tela). Aceita os componentes: `lente`, `notificacoes`, `roleta` (`prefixo`, `itens`, `de`), `checklist` (`titulo`, `itens`, `de`, `y`; só itens tirados da bio/post), `ticket`, `lupa`, `curtida` (`x`,`y`,`de`), `anotacoes`. Use para quebrar o ritmo entre cenas de produto.
- **`"tipo": "antesdepois"`**: `midia: [antes, depois]`, divisória que anda (0 → 55% → 85% → 50%), chips ANTES/DEPOIS. Usar foto parada (clipe que anda vira "depois" sozinho). Para foto quadrada, montar uma vertical com fundo desfocado antes.
- **`"layout": "sabores"`** em `produto`: cortes rápidos com rótulo grande numerado (`rotulo` em cada mídia). Cardápio, modelos de calçado, sabores.
- **`lente`** (eye-chart): card branco com letras nítidas dentro de um círculo que anda sobre letras borradas. Ótica.
- **`lupa`** (`x`,`y` em coordenadas da tela 1080×1920 depois do cover, `raio`, `zoom`, `de`, `dur`): conferir a posição no snapshot; errar por 200 px é comum.
- **`"transicoes"`** no roteiro: lista que define o rodízio (`leak`, `painel`, `fusao`, `iris`).
- **Música (`"musica"`)**: `lofi` (doce/estética), `urbano` (barbearia/moda), `elegante` (ótica/joia), `pop` (presentes/flores), `jingle` (Natal). Não repetir a do vídeo anterior do lote.
- **Estilos**: `barbearia` (Anton, frio), `luxo` (Playfair, ótica/joia/perfume), além de doce, beleza, festa, pet, moda, comida.

## Ideias ainda não implementadas (implementar quando o nicho pedir e registrar aqui)
- Antes/depois com divisória arrastando (salão, estética, pet tosa, reforma).
- Rastreador de entrega com barra "saiu para entrega", moto andando no mapa estilizado (pizzaria, delivery).
- Checklist da lista de compras se marcando (artigos de festa, mercado).
- Sacola/embrulho fechando com laço sobre a peça (loja de roupa, presentes).
- Agenda com horários sendo ocupados um a um (salão, clínica, pet banho).
- Seletor de tamanho/cor estilo e-commerce tocando nas opções (moda, calçados).


## Kit do template cmf: funções em assets/templates/comeco-meio-fim.html
- `pop(sel,t,gap)`: frase entra palavra por palavra (escala 1,9→1, blur, back.out). Toda frase de apoio usa.
- `slam(sel,t,fim)`: palavra forte bate de 2,5× com blur, respira até `fim`, e o brilho dourado corre (classe `.ouro`).
- `cam(sel,t,d,s0,s1,r0,r1)`: câmera sempre viva, com soco de entrada e push/rotação contínuos. Nunca deixar quadro parado.
- `chicote(fora,dentro,t,eixo,sinal)`: whip pan com desfoque 24px (eixo x ou y).
- `corteFlash(fora,t)`: 1 quadro estourado e sem cor antes do corte seco.
- Mergulho: a câmera escala 3,6× para dentro do cartão e a cena seguinte chega grande e assenta.
- Íris do ponto: `clipPath circle` nasce na última letra da palavra (`PX`) e engole a tela.
- `luzes(id,n,t,d)`: bolinhas de luz subindo e piscando (pseudo-aleatório fixo).
- `pendulo(sel,t,d)`: faixa larga balançando atrás (ref. Pinterest).
- `sublinha(sel,t)`: traço à mão desenhado embaixo da palavra (`pathLength=1`).
- `vazamento(t,d,pico)`: luz quente atravessando a tela (adaptado do bloco organic-light-leak-overlay).
- Lente 3D (three.js `MeshPhysicalMaterial` transmission): fundo em canvas trocado na batida; a lente amplia o que está atrás.
- Celular 3D: `models/iphone.glb` + tela em canvas redesenhada por tempo (balão com pop 0,75→1, ✓✓ cinza→azul, "digitando...", três pontos).
- Catálogo HyperFrames testado e descartado: transições shader (light-leak, whip-pan, flash-through-white) só capturam cenas paradas; canopy (folhas verdes) e glass-shard (roxo, 12 s) não encaixaram.

## Kit do template vitrine: assets/templates/vitrine.html
- **Palavra-máscara**: foto como `background` da palavra (background-clip text) com brilho correndo; a palavra escala 14× e a câmera atravessa a letra até a foto cheia.
- **Vitrine suspensa**: `.pend` com fio + gancho + foto + rótulo; pêndulo amortecido (rotação ±14° → 0) e trilho viajando de lado.
- **`kin(sel,t0,t1,o)`**: legenda letra a letra saindo de máscara com desfoque e giro, deriva lenta e saída subindo; `.ch.d` ganha o brilho dourado.
- **Cortes no ritmo sobre mídia**: pulo de enquadramento (escala/x/y) com 1 quadro estourado e sem cor, mais um "pulso" na frase.
- **Lupa 3D no detalhe** (genérica): a foto vira um plano 3D e uma lente `MeshPhysicalMaterial` com transmissão + aro metálico passa de `alvo[0]` até `alvo[1]` e respira. Serve para pedra, recheio, tecido, costura, lente…
- **Objeto 3D com tipo**: `aliancas` (2 toros de metal entram de lados opostos e se encaixam), `gema` (octaedro lapidado com dispersão), `caixa` (presente com tampa, fitas e laço; cor = `objeto_cor`, fita = `objeto_laco`) ou `nenhum`. Luz pontual girando dá o brilho.
- **Sublinhado automático**: o `<svg class="sub">` fica dentro da frase kin; `sublinha(sel,t)` mede o último `.ch.d` (offsetLeft/Top/Width, sem transform) no momento do tween e desenha o traço por baixo. Funciona com qualquer texto e fonte.
- **Celular 3D com WhatsApp mais tempo na tela**: ~3,7 s de close (mensagens em .55/1.05, ✓✓ azul 1.5, digitando 1.75–2.45, respostas 2.45/2.85, recua 3.75–4.3) e depois fica pequeno no topo durante o CTA.
- **Vazamento de luz** em toda troca de cena (`vazamento(t,d,pico)`).

## Kit do template colagem: assets/templates/colagem/
- **Mundo 2.5D em canvas**: projeção própria, tudo função do tempo, quantizado a 12 q/s; shader de retícula, papel e vinheta por cima.
- **Kit ilustrado** (`kit/`): 11 pessoas de costas, 2 segurando cartaz, moto com baú vazio, árvore, folhas e tomate desfocados. O vermelho gira para a cor da marca.
- `placa()` cartaz de papel · `hero()` produto em camadas que abre e fecha · `etiqueta()` rótulo com linha · `aviao()` faixa ondulada · `desfile()` painéis de cor · `BAU()` caixa com logo que vira ponte de zoom entre cenas · `combo()` peças saindo da caixa.
- **Pegadinha**: o HyperFrames só serve imagem citada no HTML, por isso os `<img data-kit>` escondidos.

## Template cartaz (canvas, `assets/templates/cartaz/motor.js`)
Parede de texto, produto em camadas com etiquetas, fila, órbita, selo giratório, tarja que digita, placa pendurada, chão de molho e celular 3D. Campos e cuidados na seção "Template cartaz" do SKILL.md. O selo aqui é parte da linguagem aprovada por referência; nos outros templates continua valendo a regra contra clip-art.
