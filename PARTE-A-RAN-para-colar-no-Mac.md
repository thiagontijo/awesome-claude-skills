Faça também a parte do RAN Invoice, que ficou de fora. Confirme comigo aqui antes de executar.

Parte A — RAN Invoice "não funciona" (eu disse isso em 2026-12-20):
- RAN Invoice: meu app de estimates e invoices (repositório thiagontijo/ran-invoice, Node 24, sem dependências, `node server.js`, porta 4318). Dados reais em `data/meu/db.json`, fora do git. O clone deve estar no HD externo "Fotos Iphone". Leia o CLAUDE.md do repositório antes de mexer: ele tem as regras e os passos da migração do Invoice2go (`tools/importar-invoice2go.js`, cópias em `data/meu/arquivos/invoice2go/`).
1. Ache o clone do RAN no HD "Fotos Iphone". Veja se o servidor está rodando (`lsof -i :4318`) e tente abrir http://localhost:4318. Se não abrir, rode `node server.js` no diretório do RAN com Node 24 e leia o erro. Na nuvem, o commit atual (`ddeec7f`) sobe, responde 200 e os testes do catálogo passam: o defeito é local (Node ausente ou versão errada, HD desmontado, porta ocupada, db.json corrompido). Corrija e me mostre a causa em uma linha.
2. Se o RAN sobe como app ou serviço de login automático, confira que ele volta sozinho depois de reiniciar o Mac.

Passos do RAN na Parte B (ainda não feitos):
3. Salve a cópia enxuta dos documentos lidos do Invoice2go (estimates aprovados e invoices não void/não draft de 2026-11-01 em diante ou com saldo em aberto: número, cliente, endereço, telefone, e-mail, data, vencimento, itens, total, pago) em `data/meu/arquivos/invoice2go/invoice2go-<data>.json`, no formato que `tools/invoice2go-backup.js` produz.
4. Antes de escrever no db.json, copie-o para `data/meu/db.antes-<data>.json`. Rode `tools/importar-invoice2go.js` com esse arquivo (mantém o número do Invoice2go e grava `i2gId`, não duplica). Mostre o que entrou e o que ficou de fora (total que não bate centavo a centavo etc.).

Regras: Invoice2go só leitura; nunca pedir, digitar ou salvar senha; tudo salvo só no HD "Fotos Iphone"; dados reais do RAN nunca vão para o git; backup do db.json no HD antes de qualquer escrita. Ao terminar, inclua o RAN na tabela final e na tarefa agendada das 7h40/15h40 (passos 3 e 4 junto com a atualização do Cost Me).
