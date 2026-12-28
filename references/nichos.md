> Estilo visual por nicho (fonte, gradação, cards, destaque): ver a tabela em SKILL.md e `scripts/estilos.py`.

# Nichos: o que mostrar, ganchos e CTA

Use como ponto de partida; o briefing da pessoa sempre vence. Nada de oferta/preço/prazo sem o dono confirmar.

| nicho | 3 cenas de produto | gancho (exemplos) | prova possível | CTA |
|---|---|---|---|---|
| Confeitaria | bolo fatiado · bolo festivo · sobremesa | "Encomenda de Natal não se deixa pra última hora" | "Confeitaria artesanal" | Garanta sua encomenda |
| Salão / estética | cabelo pronto · facial · cliente arrumada (só se a foto for de divulgação) | "Dezembro é o mês de se olhar no espelho e gostar do que vê" | "+15 anos" (só se o perfil disser) | Garanta seu horário de dezembro |
| Pet shop | banho · tosa · pet com lacinho | "Seu pet também merece entrar no Natal cheiroso" | — | Agende o banho de Natal |
| Loja de roupa | look feminino · look masculino · peça sendo embalada | "Presente de Natal sem sair de <cidade>" | — | Peça pelo WhatsApp |
| Pizzaria / lanche | pizza no forno · mesa com pizza · entrega chegando | "Confraternização sem pizza não é confraternização" | — | Peça pelo WhatsApp (sem horário de 24/25 sem confirmar) |
| Artigos de festa | decoração · mesa posta · itens de confeitaria | "Sua festa de Natal começa aqui" | — | Chama no WhatsApp e monta sua lista |

## Criatividade por nicho (componentes; ver `componentes.md`)

Cada vídeo tem que ter pelo menos: 1 elemento no gancho, 1 interação por cena de produto, 1 elemento que mostre demanda na urgência e a conversa no CTA. Escolha pelo nicho:

| nicho | gancho | produto (interações) | urgência | CTA |
|---|---|---|---|---|
| Confeitaria | cronômetro "última hora" | lupa no recheio, anotação "camadas de recheio", coração no bolo decorado, enquete "Qual vai pra sua ceia?" (2 doces) | notificações "Ainda dá pra encomendar?" + calendário | conversa "Quero encomendar pra ceia" |
| Salão / estética | selo da data + espelho/antes-depois* | vitrine de resultados (feito), lupa no acabamento (unha, mecha), anotação "acabamento", coração no resultado | agenda com horários sendo ocupados* | conversa "Tem horário em dezembro?" |
| Pet shop | cronômetro "banho antes da ceia" ou selo | lupa no pelo, anotação "lacinho", coração no pet arrumado, enquete "Banho ou tosa?" | agenda de banho enchendo* + notificações | conversa "Quero agendar o banho" |
| Loja de roupa | selo "Natal 2026" | seletor de tamanho/cor*, anotação no tecido/detalhe, coração no look, enquete "Look 1 ou look 2?", sacola fechando* | notificações "Tem esse no M?" | conversa "Quero esse look" |
| Pizzaria / lanche | cronômetro (fome/tempo) | lupa no queijo, anotação "borda", enquete "Calabresa ou frango?", coração na pizza | rastreador "saiu para entrega"* + notificações | conversa "Quero pedir pra hoje" |
| Artigos de festa | selo "Natal 2026" + cronômetro | anotação nos itens, enquete "Dourado ou vermelho?", coração na mesa posta | `checklist` "Lista da festa" (feito) + calendário | conversa "Quero montar minha lista" |

`*` = ideia ainda não implementada: implemente no motor quando chegar o cliente desse nicho e registre em `componentes.md`.

## Urgência sem inventar
- Data real do calendário (Ceia 24/12, Ano-Novo 31/12, Dia das Mães, Black Friday).
- "Dezembro lota rápido", "a agenda enche", "garanta antes que feche" (genérico).
- Prazo, vagas, estoque ou desconto: só com confirmação do dono → marcar como pendente.

## Outros temas
`tema` diferente de "natal" tira neve e melodia natalina (fica a base rítmica). Para Black Friday/Dia das Mães, troque a data-alvo do calendário (`motor.calendario(..., alvo=)`) e as cores de destaque.

## Pessoas no perfil
Serviço que depende de pessoa (salão, estética, moda): use só fotos claramente de divulgação (cliente pronta, look no manequim/modelo), nunca fotos pessoais do dono ou família. Na dúvida, pergunte.

## Prompt para ChatGPT quando faltar cenário (modelo)
"Foto realista vertical 9:16 de <cenário: mesa de ceia de Natal com toalha vermelha, luzes desfocadas ao fundo>, espaço vazio no centro para inserir um produto, luz quente de fim de tarde, sem pessoas, sem texto, sem logos, estilo fotografia de produto."
