# Kalimba Composer 5.0 · Calibração das três kalimbas

## O que ouvir

Comece pelo Quênia, com fones e a sustentação em **Natural**. Repare no ruído curto da pinçada, na pequena oscilação da altura e em como o volume cai enquanto a lâmina continua vibrando. A posição Natural corresponde a 100%. O controle de 60% a 150% muda o tempo depois dos 75 ms iniciais do perfil. Repetir a mesma lâmina amortece o som anterior.

Os exemplos da entrega são inteiramente sintetizados. As comparações usam a versão 4.0 nos primeiros oito segundos e a 5.0 nos oito seguintes. O volume integrado foi equilibrado entre as versões.

- **Quenia-frase.wav** repete uma frase de 16 toques de *Pingos no quintal*, sem reverberação, em estéreo de 24 bits.
- **Comparacao-Quenia.mp3**, **Comparacao-Tanzania.mp3** e **Comparacao-Acustica.mp3** tocam Dó4, Sol4, Dó5 e Mi5 a cada dois segundos. O arquivo **Antes-e-depois.mp3** reúne os três pares nessa ordem.
- **Tres-kalimbas.mp3** toca a mesma frase com a versão nova, passando por Quênia, Tanzânia e Acústica a cada oito segundos.

## Duas passagens

O ajuste geral ampliou a síntese de até 14 para até 19 ressonâncias e de seis para 14 faixas de ruído. Cada perfil ganhou curvas para a variação da altura, o contato com a lâmina e a abertura estéreo. A síntese combina o som central com uma vibração lateral calculada a partir da própria nota. A correlação dos canais é aproximada e limitada para evitar uma imagem estéreo exagerada. A referência da Acústica é mono.

O ajuste fino corrigiu a energia de cada ressonância e faixa de ruído, o brilho dos primeiros 9 ms e o volume em intervalos de 2, 5 e 50 ms. O fim da vibração foi ajustado em função da queda do nível. Na Acústica, o ajuste do brilho é menor quando há muita variação entre as pinçadas. A correção de volume também diminui progressivamente na cauda.

## Medições da versão 4.0 → ajuste geral → versão 5.0

Os números são erros absolutos médios. Quanto menores, mais próxima a medida da referência. As diferenças em dB comparam curvas de nível relativas ao pico de cada nota. Elas não representam porcentagem de realismo.

| Perfil e tomadas | Volume (dB) | Ataque (dB) | Espectro (dB) | Altura (cents) |
|---|---:|---:|---:|---:|
| Quênia · 14 | 0,125 → 0,126 → 0,069 | 1,43 → 1,31 → 0,62 | 3,10 → 2,68 → 2,57 | 8,20 → 4,10 → 3,09 |
| Tanzânia · 23 | 0,199 → 0,195 → 0,100 | 1,53 → 1,35 → 0,65 | 3,67 → 3,22 → 3,00 | 6,53 → 4,10 → 4,28 |
| Acústica · 37 | 1,117 → 1,119 → 1,149 | 1,45 → 1,36 → 1,23 | 3,40 → 3,29 → 3,00 | 3,76 → 2,16 → 2,30 |
| Acústica · 8 de avaliação | 2,433 → 2,452 → 2,398 | 2,11 → 2,14 → 2,02 | 3,93 → 3,84 → 3,63 | 3,54 → 2,76 → 2,91 |

No Quênia, a evolução do volume e o ataque melhoraram nas 14 lâminas. A distribuição espectral melhorou em 12. Na Tanzânia, as três medidas melhoraram nas 23 lâminas. Há apenas uma tomada por lâmina nesses dois conjuntos. Os resultados medem o ajuste às referências conhecidas e não demonstram fidelidade idêntica em outras execuções.

Na Acústica, o ataque e o espectro melhoraram na média. O erro da curva de volume aumentou ligeiramente nas 37 tomadas de ajuste e diminuiu nas oito de avaliação. A duração real ainda varia muito. Na região de 310 Hz, por exemplo, as quatro tomadas de ajuste caem 30 dB entre 1,22 s e 1,52 s. A de avaliação chega a essa queda em 1,87 s.

## Erro no tempo de decaimento em ms, versão 4.0 → 5.0

| Perfil e tomadas | Até −10 dB | Até −20 dB | Até −30 dB | Até −40 dB |
|---|---:|---:|---:|---:|
| Quênia · 14 | 1,0 → 1,0 | 2,9 → 2,1 | 6,9 → 3,1 | 4,3 → 3,1 |
| Tanzânia · 23 | 1,4 → 0,9 | 4,5 → 2,5 | 16,4 → 4,8 | 11,4 → 5,7 |
| Acústica · 37 | 31,4 → 31,2 | 61,8 → 62,3 | 76,4 → 76,5 | 98,4 → 97,4 |
| Acústica · 8 de avaliação | 77,1 → 77,9 | 157,5 → 157,1 | 188,8 → 190,0 | 206,2 → 205,0 |

As oito tomadas da Acústica ficaram fora da extração das curvas. Já eram conhecidas e foram usadas para comparar alternativas. A diferença no tempo até −30 dB é pequena e varia de sinal entre repetições. O resultado é uma aproximação do conjunto.

## Como foi feita a conferência

O teste principal compara notas isoladas de 48 kHz, sem reverberação, toque aberto, força 0,75 e sustentação natural. A síntese usou três variações por altura nas duas versões. As medidas são do sinal central antes da distribuição estéreo. A soma dos canais de cada nota isolada preserva a forma desse sinal, com uma diferença de ganho constante.

- **Volume** usa blocos de 50 ms durante 1,5 s, normalizados pelo bloco de maior energia e limitados a −50 dB.
- **Ataque** considera 15 blocos de 5 ms nos primeiros 75 ms.
- **Espectro** compara as energias relativas em 53 faixas, com limites entre 62 Hz e 17,8 kHz e duas faixas externas. Usa oito janelas sobrepostas até 540 ms e piso de −55 dB.
- **Altura** compara o pico próximo da fundamental em janelas onde ela tem energia suficiente, entre 15 e 540 ms. Um cent equivale a um centésimo de semitom.
- **Decaimento** mede a última janela de 10 ms acima de cada limiar relativo ao pico, ao longo de três segundos. A potência é suavizada com uma gaussiana de desvio padrão de 16,5 ms. Os decimais vêm das médias entre notas e variações.

### Repetição com outras cinco variações por altura, versão 4.0 → 5.0

| Perfil e tomadas | Volume (dB) | Ataque (dB) | Até −30 dB (ms) | Espectro (dB) |
|---|---:|---:|---:|---:|
| Quênia · 14 | 0,124 → 0,068 | 1,41 → 0,57 | 5,6 → 3,6 | 3,09 → 2,54 |
| Tanzânia · 23 | 0,192 → 0,098 | 1,57 → 0,66 | 15,7 → 4,9 | 3,69 → 3,02 |
| Acústica · 37 | 1,115 → 1,136 | 1,49 → 1,19 | 75,5 → 76,1 | 3,32 → 2,98 |
| Acústica · 8 de avaliação | 2,485 → 2,417 | 2,12 → 1,94 | 195,2 → 191,5 | 3,90 → 3,65 |

### Painel offline

A medição do navegador usou a média dos dois canais de três pinçadas por altura. O erro de volume passou de 0,116 para 0,064 dB no Quênia, de 0,200 para 0,104 dB na Tanzânia e de 2,478 para 2,420 dB nas oito tomadas de avaliação da Acústica. O erro até −30 dB passou de 6,4 para 3,8 ms, de 15,4 para 8,0 ms e de 189,2 para 191,3 ms, respectivamente. Os geradores de ruído do navegador e do script produzem variações diferentes.

## Referências e limites

As notas isoladas são de coleções publicadas sob CC0. Foram medidas 45 tomadas do [FreePats](https://freepats.zenvoid.org/Ethnic/kalimba.html) e 37 da [Versilian Community Sample Library](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409/Idiophones/Plucked%20Idiophones). Cinco tomadas de altura ambígua permaneceram fora da seleção. As gravações foram analisadas em memória e descartadas. A síntese usa parâmetros numéricos, osciladores e ruído filtrado. O painel e o pacote funcionam sem qualquer áudio de referência.

As alturas medidas vão de 245 a 861 Hz no Quênia, 158 a 2.260 Hz na Tanzânia e 172 a 560 Hz na Acústica. Nos registros intermediários, a síntese usa o timbre da lâmina mais próxima e interpola o volume entre lâminas. Fora desses intervalos, o resultado é extrapolado. Os outros oito timbres são variações das três bases. Os 57 mapas definem a disposição das lâminas e as afinações.

Use o WAV para ouvir o timbre sintetizado. O MIDI depende do sintetizador do aparelho de reprodução.
