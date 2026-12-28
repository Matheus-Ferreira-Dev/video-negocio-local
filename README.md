# video-negocio-local

Skill do [Claude Code](https://claude.com/claude-code) que faz vídeo vertical animado (9:16) para negócio local vender pelo WhatsApp. Funciona muito bem com **lanchonete, hamburgueria e pizzaria**, e também serve para confeitaria, salão, pet shop, loja de roupa, ótica, floricultura e outros nichos.

Você passa o @ do negócio ou as fotos, o Claude monta o vídeo e mostra os quadros **antes** de renderizar. A prévia sai com marca d'água e a versão limpa só quando você pedir.

![Quadros do vídeo de exemplo](docs/exemplo.jpg)

*Quadros do exemplo que vem no repositório. A marca e os lanches são fictícios; no seu vídeo entram as fotos reais do cliente.*

## Como funciona

1. **Coleta:** abre o Instagram público e o cardápio online do negócio e baixa fotos e vídeos. Se preferir, mande as fotos direto.
2. **Curadoria:** separa só o que é produto e tira as cores da marca.
3. **Roteiro:** gancho, produtos, urgência e chamada para o WhatsApp.
4. **Storyboard:** mostra os quadros para você aprovar.
5. **Render:** gera a prévia com marca d'água e uma versão leve para mandar no WhatsApp.

## Instalar

Você precisa de:

- Claude Code
- Python 3
- Node.js 22.19 ou mais novo
- ffmpeg e ffprobe no PATH, com libx264
- Google Chrome
- Internet durante o render, porque o three.js vem de um CDN

Clone na pasta de skills.

Mac ou Linux:

```bash
git clone https://github.com/Matheus-Ferreira-Dev/video-negocio-local.git ~/.claude/skills/video-negocio-local
```

Windows (PowerShell):

```powershell
git clone https://github.com/Matheus-Ferreira-Dev/video-negocio-local.git "$HOME\.claude\skills\video-negocio-local"
```

Depois instale as bibliotecas do Python:

```bash
pip install pillow numpy scipy "rembg[cpu]"
```

> A skill foi feita e testada no Windows. No Mac e no Linux deve funcionar, mas ainda não foi testada.

## Usar

Abra um chat novo no Claude Code e peça com as suas palavras:

```
/video-negocio-local faz um vídeo para a hamburgueria @perfil-do-cliente, template cartaz
```

Ajuda bastante já mandar: nome do negócio, bairro e cidade, WhatsApp, fotos boas dos produtos, logo e alguma oferta confirmada pelo dono. A skill não inventa preço, prazo nem promoção.

## Templates

| Template | Como é | Bom para |
|---|---|---|
| **cartaz** | lanche que abre em camadas, nome do produto no fundo, selo, placa e celular 3D | lanchonete, hamburgueria, pizzaria |
| **colagem** | recortes de papel, multidão, moto de entrega, em loop | delivery, com humor |
| **vitrine** | produtos pendurados, lupa 3D no detalhe, celular 3D | joia, moda, confeitaria, ótica |
| **cmf** (começo, meio e fim) | bastante animação, antes e depois, calendário | estética, salão, serviços |
| **contínuo** | uma cena puxa a outra, com post, conversa e bilhete | flores, presentes |
| **roteiro** (padrão) | gancho, 3 produtos, urgência e WhatsApp em 30 s | qualquer nicho |

Os modelos preenchidos, todos com dados fictícios, estão em `references/*-exemplo.json`. O do cartaz está em `assets/templates/cartaz/roteiros.js`.

## Testar o exemplo do lanche

```bash
cd ~/.claude/skills/video-negocio-local/assets/templates/cartaz
npm install
node foto.mjs exemplo quadros.jpg 0.6
node render.mjs exemplo
```

O `foto.mjs` gera uma folha com os quadros. O `render.mjs` gera `renders/exemplo-previa.mp4`. Para sair sem marca d'água: `node render.mjs exemplo final`.

## Colocar o seu nome na marca d'água

- Template cartaz: mude `MARCA_DAGUA` no começo de `assets/templates/cartaz/roteiros.js`.
- Outros templates: defina a variável de ambiente `MARCA_DAGUA` ou preencha `"marca_dagua": {"texto": "SEU NOME"}` no JSON do projeto.

## O que tem em cada pasta

- `SKILL.md`: regras e passo a passo que o Claude segue
- `scripts/`: coleta, montagem, storyboard, render e marca d'água
- `assets/templates/`: os templates
- `references/`: componentes, ideias por nicho e exemplos
- `references/casos/`: anotações dos seus clientes. Ficam só na sua máquina (o `.gitignore` já exclui)

## Cuidados

- Use fotos e marcas só com autorização do negócio.
- Confirme com o dono o WhatsApp, os preços e as ofertas antes de publicar.
- Respeite os termos de uso do Instagram. Quando der, peça as fotos direto ao cliente.

## Créditos

- [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache 2.0): render de HTML para vídeo e modelo 3D do iPhone
- [GSAP](https://gsap.com) e [three.js](https://threejs.org): animação e 3D
- Fontes do Google Fonts (SIL Open Font License)

## Licença

[MIT](LICENSE): pode usar, modificar e redistribuir, inclusive comercialmente, mantendo o aviso de copyright. Os itens de terceiros listados em Créditos (modelo do iPhone, GSAP e fontes) seguem as licenças deles.
