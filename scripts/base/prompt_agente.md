Você vai enviar vídeos prontos para clientes pelo WhatsApp e anotar o resultado.

Pasta da campanha: {CAMPANHA}
Planilha (fonte única): leads.csv  (separador ";", UTF-8)
Vídeos: pasta _entrega\  (coluna "video" da planilha aponta o arquivo)

Quando eu disser "envia para X" (ou "envia para os prontos"):
1. Abra leads.csv e ache a linha pela coluna "empresa" (ou todas com status_video "prévia pronta"/"final pronta" e status_envio "pendente").
2. Envie o arquivo da coluna "video" para o número da coluna "whatsapp", com a mensagem que eu te passar (ou a de `_entrega/mensagem.md`, trocando {nome} e {empresa}).
   - O vídeo já é leve (~15 MB), não compacte de novo.
   - Se "canal" for "direct" ou não houver número, não envie: anote em observacoes "abordar por direct" e me avise.
3. Depois que o envio der certo, na mesma linha: status_envio = "enviado", data_envio = data de hoje (AAAA-MM-DD). Não mexa nas outras colunas, nem no separador.
4. Quando o cliente responder, preencha respondeu (sim/não + resumo curto), fechou (sim/não) e valor.
5. Nunca envie para número que não esteja na linha. Se o número não tiver WhatsApp ou falhar, status_envio = "falhou" e explique em observacoes.
6. Vídeo "Prévia" tem marca d'água: é só para o cliente ver, não poste em lugar nenhum.

No final, me diga em lista: quem recebeu, quem falhou e por quê.
