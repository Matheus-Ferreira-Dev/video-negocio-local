# Sincronia "dopaminérgica" (pesquisa de 19/12/2026)

Pedido da pessoa: "uma espécie de sincronia, algo que o cérebro humano goste". Vale para todos os vídeos novos.

## Por que funciona (fontes)
- Antecipar e receber são dois picos de dopamina (Salimpoor 2011): a preparação antes do "drop" também dá prazer.
- Acertar a previsão é recompensa, mas cansa sem surpresa (Huron, ITPRA). Surpresa só agrada sobre base previsível (Cheung 2019).
- Groove em U invertido: síncope moderada dá mais prazer (Witek 2014).
- Tempo natural do corpo ~2 Hz (0,5–0,6 s por batida).
- Corte no 1º tempo do compasso agrada mesmo sem a pessoa perceber (Lin, Yeh & Shams 2022).
- Som nunca adiantado em relação à imagem (>40 ms já incomoda); atrasado até ~100 ms passa.
- Sem som, o pulso tem que vir de movimento que "assenta" (desacelera e para), não de pisca-pisca.

## Regras
- Grade de **120 BPM**: batida 0,5 s, compasso 2 s, colcheia 0,25 s. 30 s = 15 compassos.
- Toda entrada de cena/texto sai de `at(compasso, tempo, colcheia)`; cortes no tempo 1. Nada de número solto.
- Animação começa ~2 quadros (66 ms) antes da batida para o **pouso** cair nela.
- Palavras: stagger de 0,25 s (colcheia) ou 0,5 s (batida).
- Algo novo assenta a cada compasso (2 s). Um elemento "marca o tempo" por cena, não todos.
- **Drop** no compasso 13 (24 s): celular com WhatsApp. Antes, 2 compassos (4 s) de preparação: zoom lento + leve escurecida; contra-movimento 1 batida antes do golpe.
- A cada 4 compassos, uma quebra pequena (algo entrando no contratempo).
- Drift de câmera fica fora da grade (contínuo, suave).
- Batida com escala no máx. 1,06; flash ≤ 0,25 de opacidade, só em tempos-chave (≤ 3 por segundo).
- Com música: faixa de 120 BPM com o 1º tempo forte em t=0; som de clique/whoosh com pico no quadro do impacto.

## GSAP
```js
const BPM=120,BEAT=60/BPM,BAR=BEAT*4,SUB=BEAT/2,LEAD=2/30;
const at=(bar,beat=0,sub=0)=>bar*BAR+beat*BEAT+sub*SUB;
```

> Esta grade de batida vale para os templates rápidos (cmf e vitrine).
