## O problema que eu resolvi

Eu treino musculação e jogo vôlei durante a semana, mas nunca tinha uma rotina organizada. Muitas vezes eu esquecia qual era o treino do dia seguinte, e isso acabava me atrapalhando. Teve vezes que eu treinei perna e depois fui jogar vôlei, e aí o corpo não aguentava. Outras vezes eu esquecia de descansar ou simplesmente deixava de treinar porque não lembrava o que era pra fazer.Eu dependia só da minha memória, e isso não funcionava.

## Como eu resolvi

Fiz uma automação no n8n que todo dia às 21h me manda um e-mail dizendo qual é o treino do dia seguinte. Montei uma rotina da semana alternando perna, vôlei e treino de upper, sempre com um dia de descanso, e deixei isso no código. Assim eu já vou dormir sabendo o que tenho que fazer no outro dia. Funciona assim: o n8n dispara o fluxo às 21h, um código descobre qual é o dia de amanhã e escolhe o treino certo, e depois o Gmail envia o e-mail pra mim. O fluxo está publicado e roda sozinho todo dia.
