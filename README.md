# Garra Robótica Seletora de Cores para Robótica Educacional (PENSARINHO) em MicroPython

Projeto feito em equipe pela IEEE RAS UFC, fui responsável pela lógica computacional. É uma garra robótica educacional capaz de realizar uma varredura do ambiente, detectar objetos por distância, coletá-los e separá-los por cor. O sistema foi desenvolvido em **MicroPython** e utiliza servomotores, sensor ultrassônico e sensor de cor TCS230/TCS3200.

## Funcionamento

O programa realiza uma varredura com a base entre 30° e 150°, em passos de 5°. Em cada posição, o sensor ultrassônico mede a distância até o objeto.

Quando um objeto é detectado entre 5 cm e 40 cm, o algoritmo:

1. calcula os ângulos aproximados do ombro, cotovelo e punho;
2. movimenta os servos suavemente até o objeto;
3. fecha a garra;
4. realiza a leitura da cor usando o sensor TCS230;
5. leva o objeto para a posição correspondente à sua cor;
6. abre a garra para colocá-lo na lixeira/seção de destino;
7. retorna à posição inicial e continua a varredura.

As cores são separadas em três posições da base:

- vermelho: 0°;
- verde: 90°;
- azul: 180°.

A capacidade máxima configurada para a lixeira é de cinco objetos.

## Hardware e pinagem

O código foi preparado para uma placa compatível com MicroPython que utilize a numeração de GPIO indicada, como uma placa ESP32.

| Componente | GPIO |
|---|---:|
| TCS230 S0 | 14 |
| TCS230 S1 | 15 |
| TCS230 S2 | 16 |
| TCS230 S3 | 17 |
| TCS230 OUT | 18 |
| LED vermelho | 13 |
| LED verde | 10 |
| LED azul | 11 |
| Sensor ultrassônico TRIG | 32 |
| Sensor ultrassônico ECHO | 33 |
| Servo da base | 25 |
| Servo do ombro | 26 |
| Servo do cotovelo | 27 |
| Servo do punho | 9 |
| Servo da garra | 12 |

O sensor ultrassônico deve ser ligado respeitando os níveis de tensão da placa. Em placas ESP32, o pino `ECHO` de sensores que trabalham em 5 V deve utilizar divisor de tensão ou conversor de nível lógico.

## Arquivos de código

- `equipe.py`: programa principal da garra, incluindo varredura, cinemática aproximada, coleta e separação dos objetos;
- `tcs230.py`: módulo MicroPython para leitura das frequências do sensor TCS230/TCS3200 e normalização dos valores RGB.

O módulo `tcs230.py` foi organizado para que todos os métodos pertençam à classe `TCS230` e para que a configuração inicial do escalonamento de frequência seja chamada corretamente.

## Como executar

1. Instale o firmware MicroPython na placa compatível.
2. Instale uma ferramenta como Thonny ou use `mpremote`.
3. Conecte a placa ao computador.
4. Monte o circuito conforme a tabela de GPIOs.
5. Envie `equipe.py` e `tcs230.py` para a placa.
6. Execute `equipe.py` como o programa principal.

Com `mpremote`, uma sequência possível é:

```bash
mpremote connect auto fs cp tcs230.py :tcs230.py
mpremote connect auto fs cp equipe.py :main.py
```

Ao iniciar `main.py`, a garra entra em um laço contínuo de varredura.

## Modelagem

A pasta `modelagem/` contém os arquivos STL das peças do braço e os arquivos G-code associados à fabricação. O relatório visual em PDF está em `docs/pensarinho-cad.pdf`.

O arquivo `documento-heitor-marques.stl` foi renomeado porque o item original do Drive estava identificado como PDF, mas seu conteúdo baixado corresponde a um arquivo STL e é duplicado de uma das peças de modelagem.

## Observações de calibração

- Os valores de duty dos servos (`40` a `115`) dependem do modelo do servo e devem ser calibrados.
- As posições de entrega por cor precisam ser ajustadas à geometria real da lixeira.
- O sensor TCS230 é sensível à iluminação e à distância do objeto; recomenda-se testar com iluminação constante.
- O cálculo dos ângulos é uma aproximação para o braço com `tamanho = 20`.
- O programa encerra a varredura quando `capacidade_max` é atingida e solicita o esvaziamento da lixeira.

## Estrutura do projeto

```text
.
├── equipe.py
├── tcs230.py
├── README.md
├── .gitignore
├── docs/
│   └── pensarinho-cad.pdf
└── modelagem/
    ├── arquivos STL das peças do braço
    └── arquivos G-code de fabricação
```

## Licença

Este projeto é disponibilizado para fins acadêmicos e educacionais.
