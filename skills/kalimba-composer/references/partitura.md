# Partitura JSON

```json
{
  "model":"c21", "bpm":90, "voice":"placa", "a4":440,
  "root":"C", "scale":"maior", "strict":true,
  "events":[
    [0,"G3",0.55,"soft"],
    [0.5,"Dó4"],
    [1,["@A10","E4"],0.64,"nail"],
    [2,{"chord":"Am7/C"},0.72,"open",null,0.15]
  ]
}
```

Use [tempo, nota, força, toque, duração, intervalo]. O tempo é contado em semínimas desde zero. A pausa resulta da distância entre os ataques. O andamento global vai de 20 a 360 BPM. A nota aceita C4, Db5, Fá♯4, MIDI inteiro de 0 a 127, endereço @A1, lista ou objeto de acorde. Números MIDI são alturas absolutas. Na tablatura popular de Dó maior, 1 a 7 correspondem a C4 a B4 e cada ponto superior eleva uma oitava. A coluna Grau é relativa à escala maior da tônica indicada, com base na oitava 4. Cada vírgula desce uma oitava e cada apóstrofo sobe uma oitava. ♯ eleva o grau em um semitom. Converta números em alturas antes de renderizar e confirme a convenção da fonte.

Força de 0.01 a 1, padrão 0.76. Use open para som livre, soft para polpa, nail para unha, mute para abafamento, wah para modulação e buzz para ruído metálico. Duração em tempos limita o som, null deixa decair. Intervalo em tempos separa ataques de uma lista ou cifra. Para glissando escreva uma lista de endereços adjacentes em ordem de varredura. Para tremolo repita a lâmina. Uma nova pinçada na mesma lâmina amortece a anterior.

## Sustentação e abafamento

Use `"sustain":1` para a duração natural. O intervalo 0.6 a 1.5 encurta ou prolonga o decaimento após os primeiros 75 ms do perfil. É possível variar por pista. A opção `--sustain` do script substitui a escolha em todas as pistas e também vale para bancos gerados. O painel salva esse parâmetro no projeto. A duração do evento em tempos continua limitando a nota e um novo toque na mesma lâmina amortece o anterior. O efeito atua no áudio e preserva as alturas e os instantes de ataque no MIDI.

## Afinação e variações

- Use `"rows":[["E4","D4","C4","G4"],["C#4","F#4"]]` para substituir o mapa. Liste as fileiras de baixo para cima e as lâminas da esquerda para a direita. Até 26 fileiras. Use `"transpose":-2` para baixar o instrumento dois semitons. As notas dos eventos são sempre as finais. Endereços acompanham a transposição.
- Use `"a4":432` globalmente (390 a 490 Hz) e `"cents":{"A1":-12,"B2":8}` para ajustar cada lâmina em até 100 cents. O áudio aplica ambos. Cifras e escalas comparam as notas nominais antes do ajuste em cents. Escolha endereços para duplicatas. O programa usa a primeira ocorrência de uma altura sem endereço.
- A tônica root aceita C, Bb, Dó etc. scale aceita um nome ou vetor de semitons incluindo zero. strict limita as notas à escala, por padrão é falso. O filtro não reafina o instrumento. A opção --all-scales lista as 2.048 combinações de intervalos com a tônica fixa no sistema de 12 semitons. Inclui o conjunto de uma nota e a cromática. São 24.576 escolhas de tônica e intervalos, com repetições harmônicas. Consulte [o catálogo](../assets/catalog.json) para a lista de nomes, fórmulas e sufixos de acordes. Para modos de outras tradições as versões temperadas são aproximações.
- Para mais de uma kalimba, use `"tracks":[{"model":"c17","pan":-0.3,"events":[[0,"C4"]]},{"model":"hb9","gain":0.7,"events":[[1,"A3"]]}]`. As pistas herdam parâmetros globais. Use pan entre -1 e 1, gain entre 0 e 4, room global entre 0 e 1 e seed inteiro não negativo para o ruído de ataque.

## Arquivos

O áudio estéreo usa 44,1 kHz e o WAV tem 24 bits. A soma das pistas stems usa o mesmo ganho da mixagem. O limite por renderização é de 30 minutos incluindo a cauda. A tablatura CSV usa ponto e vírgula e informa instante, pista, lâmina, altura, frequência e gesto. O MIDI usa Kalimba GM 109, com pitch bend de ±2 semitons e até 15 canais melódicos. Evite notas MIDI idênticas no mesmo canal no mesmo instante. Timbre, reverberação e gestos dependem do sintetizador de destino. Para som fiel à prévia do script, use o WAV.

O painel tem uma grade de colcheias por pista e suporta solo, dupla ou trio. Veja [duplas e trios](duets.md). Os projetos salvos incluem as grades e os eventos de cada parte preenchida. Para reabrir no navegador, use o JSON salvo pelo painel. A prévia do navegador usa os mesmos parâmetros acústicos do script, com áudio estéreo e variação entre pinçadas. No Quênia e na Tanzânia, cada canal recebe uma combinação diferente das vibrações sintetizadas. Na Acústica, o som vem do centro. O WAV exportado pelo navegador tem 44,1 kHz e 16 bits. Ele usa uma variação determinística por nota e instante. Use o script para tempos livres, articulações avançadas, parcerias com outras bibliotecas e bancos de sons sintéticos.
