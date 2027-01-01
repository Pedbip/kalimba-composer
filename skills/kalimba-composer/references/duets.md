# Duplas e trios

Use [as combinações e os comandos](ensemble.md) e [a sintaxe da partitura](partitura.md). No painel escolha a primeira kalimba e toque **Exemplo** ou grave sua sequência. Clique em **+ Kalimba**, ajuste modelo e timbre e escreva a segunda parte. Repita para a terceira. Use os botões numerados para voltar a cada pista. O volume e a sustentação pertencem à pista selecionada. O andamento e o Lá4 valem para todas. **Tocar** reúne as pistas desde o início até o fim da sequência mais longa.

Para um duo, dê o canto ao Quênia e uma base em notas mais espaçadas à Tanzânia. Para um trio, deixe a Acústica responder em outra oitava. Todos os timbres e modelos podem trocar de papel. Uma mesma combinação pode ser repetida por vários músicos. O programa mantém endereços e abafamentos separados.

```sh
python scripts/kalimba.py --duo c17:quenia c21:tanzania --stems -o saida/dupla
python scripts/kalimba.py --trio c17:quenia c21:tanzania x37:acustica --stems -o saida/trio
python scripts/kalimba.py --companions
```

Os dois primeiros comandos geram exemplos editáveis. Para uma música nova, escreva eventos próprios para cada músico. Ao convidar outros instrumentos, use as skills Composer instaladas, consulte a partitura nativa de cada uma e siga [o guia de integração](ensemble.md).
