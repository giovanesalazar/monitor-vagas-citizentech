# 🅿️ Monitor de Vagas Inteligente

> Estacionamento inteligente com **Raspberry Pi Pico** e **MicroPython**, simulado no **Wokwi**.
> Projeto **CitizenTech** (Global Solution 2026.2), disciplina de *Computer Organization and Architecture*.

![MicroPython](https://img.shields.io/badge/MicroPython-Raspberry%20Pi%20Pico-2b2728?logo=micropython&logoColor=white)
![Wokwi](https://img.shields.io/badge/Simulador-Wokwi-00b050)
![Status](https://img.shields.io/badge/status-conclu%C3%ADdo-success)
![FIAP](https://img.shields.io/badge/FIAP-GS%202026.2-ed145b)

| | |
|---|---|
| 🔗 **Simulação no Wokwi** | https://wokwi.com/projects/480416384607364097 |
| 🎥 **Vídeo de demonstração** | https://youtu.be/aCBdSTAOKrE |

<img width="877" height="517" alt="circuito" src="https://github.com/user-attachments/assets/7817db24-bc1a-479d-853e-feb12f8873df" />

---

## 🚗 O problema

Quem dirige na cidade conhece a cena: rodar vários minutos atrás de uma vaga. Esse tempo perdido tem custo para o motorista, para a cidade e para o meio ambiente.

| Dado | Fonte |
|---|---|
| Cada motorista nos EUA gasta em média **17 horas por ano** procurando vaga; em Nova York, **107 horas** | INRIX, 2017 |
| Em média, **30% dos carros** no trânsito congestionado estavam procurando vaga (16 estudos, 1927 a 2001) | Shoup (UCLA), 2011 |
| Em São Paulo, a CET aplicou **10.437 multas** em shoppings e supermercados entre janeiro e agosto de 2025, e a infração mais comum foi ocupar vaga de pessoas com deficiência, idosos e gestantes | CET-SP, via Garagem360, 2026 |

> Não foi encontrado um estudo brasileiro confiável sobre o tempo de busca por vaga; os dados de tempo e de trânsito são internacionais.

**Quem é afetado:** motoristas (tempo e combustível), moradores de áreas centrais (trânsito, barulho e poluição), pessoas com deficiência (vaga reservada ocupada), comércio local (clientes que desistem) e o meio ambiente (CO₂ extra).

---

## 💡 A solução

Um sistema de **monitoramento de vagas em tempo real**. Um sensor ultrassônico em cada vaga informa à Raspberry Pi Pico se ela está livre ou ocupada. A placa processa as leituras e responde com:

- **LEDs verde e vermelho** em cada vaga, para mostrar de longe onde há espaço;
- **Display LCD** na entrada, com a quantidade de vagas livres;
- **Cancela (servo motor)** que só abre quando há vaga disponível;
- **Alerta sonoro (buzzer)** quando a vaga PCD é ocupada.

A Internet das Coisas torna isso possível sem funcionário contando vagas: a informação é atualizada no instante em que um carro entra ou sai, e os dados já processados pela placa poderiam alimentar um aplicativo ou um painel da prefeitura.

---

## ✨ Funcionalidades

- [x] Detecção de ocupação em **3 vagas** (a vaga 3 é reservada a PCD)
- [x] Sinalização individual por vaga com LED verde (livre) e vermelho (ocupada)
- [x] Contagem de vagas livres exibida em display LCD 16x2 (I2C)
- [x] Cancela automática: abre somente se houver vaga livre
- [x] Alerta sonoro quando a vaga PCD é ocupada
- [x] Código em **MicroPython**, com simulação completa no **Wokwi**

---

## 🔌 Componentes

| Qtd. | Componente | Função |
|:---:|---|---|
| 1 | Raspberry Pi Pico | Microcontrolador: lê sensores, processa e aciona as saídas |
| 3 | Sensor ultrassônico HC-SR04 | Mede a distância até o carro (um por vaga) |
| 3 | LED verde | Indica vaga livre |
| 3 | LED vermelho | Indica vaga ocupada |
| 6 | Resistor 220 Ω | Limita a corrente dos LEDs |
| 1 | Display LCD 16x2 com I2C | Mostra vagas livres e estado da cancela |
| 1 | Servo motor | Cancela da entrada |
| 1 | Buzzer | Alerta da vaga PCD |

---

## 📍 Mapa de pinos

| Componente | Sinal | Pino da Pico |
|---|---|:---:|
| Sensor vaga 1 | TRIG / ECHO | GP2 / GP3 |
| Sensor vaga 2 | TRIG / ECHO | GP6 / GP7 |
| Sensor vaga 3 (PCD) | TRIG / ECHO | GP8 / GP9 |
| Display LCD (I2C) | SDA / SCL | GP4 / GP5 |
| LEDs vaga 1 | verde / vermelho | GP10 / GP11 |
| LEDs vaga 2 | verde / vermelho | GP12 / GP13 |
| LEDs vaga 3 | verde / vermelho | GP14 / GP15 |
| Servo (cancela) | PWM | GP16 |
| Buzzer | positivo | GP17 |

**Alimentação:** sensores, display e servo em **VBUS (5 V)**; todos os GND ligados aos pinos GND da Pico. Cada LED passa por um resistor de 220 Ω, com o cátodo no GND.

---

## 🧠 Como funciona a lógica

```text
repita para sempre:
    para cada vaga (1, 2, 3):
        distância = medir com o HC-SR04
        se distância < 50 cm:  vaga ocupada  → LED vermelho ligado, verde desligado
        senão:                 vaga livre    → LED verde ligado, vermelho desligado

    livres = quantidade de vagas livres
    LCD mostra "Vagas livres: <livres>" e o estado da cancela

    se livres > 0:  servo abre a cancela
    senão:          servo mantém a cancela fechada

    se a vaga 3 (PCD) estiver ocupada:  buzzer emite o alerta
```

O limite de 50 cm para considerar a vaga ocupada é o valor usado na simulação. Para testar no Wokwi, basta clicar em cada sensor HC-SR04 durante a execução e arrastar a distância: abaixo do limite o sistema entende que há um carro na vaga.

---

## ▶️ Como executar

### Pelo Wokwi (recomendado)

1. Abra o [projeto no Wokwi](https://wokwi.com/projects/SEU_ID).
2. Clique em **Start the simulation** (botão verde).
3. Clique em um sensor HC-SR04 e arraste a distância para simular um carro entrando ou saindo da vaga.
4. Observe os LEDs, o display, a cancela e o buzzer respondendo.

### Recriando o projeto do zero

1. Em [wokwi.com](https://wokwi.com), crie um projeto **Raspberry Pi Pico** com **MicroPython**.
2. Substitua o conteúdo de `diagram.json` pelo arquivo deste repositório (circuito já montado).
3. Copie o código de [`src/main.py`](src/main.py) para o `main.py` do projeto.
4. Se o código usar biblioteca de LCD I2C, inclua o arquivo correspondente (ex.: `lcd_api.py`, `i2c_lcd.py`) conforme a pasta `src/`.
5. Execute a simulação.

---

## 🗂️ Estrutura do repositório

```text
monitor-vagas-citizentech/
├── README.md              # este arquivo
├── src/
│   └── main.py            # código MicroPython
├── wokwi/
│   └── diagram.json       # circuito do Wokwi
├── docs/
│   ├── circuito.png       # imagem do circuito
│   └── problema-e-justificativa.pdf
└── LICENSE
```

---

## 🌱 Benefícios para a sociedade

| Quem | Ganho |
|---|---|
| Motoristas | Economizam tempo e combustível; sabem antes de entrar se há vaga |
| Moradores | Menos trânsito, barulho e poluição causados por carros rodando sem destino |
| Pessoas com deficiência | Vaga reservada mais respeitada, com alerta quando ocupada |
| Comércio local | Clientes que encontram onde estacionar |
| Meio ambiente | Menos quilômetros rodados à toa e menos emissões de CO₂ |

---

## 📚 Fontes

- INRIX. *Searching for Parking Costs Americans $73 Billion a Year*. Parking.net, julho de 2017. <https://www.parking.net/parking-news/inrix/searching-for-parking-US>
- Shoup, D. *Progress in immobility: How optimization of stationary traffic can improve traffic flow*. UCLA, ITS Magazine, 2011. <https://escholarship.org/content/qt6hz481dk/qt6hz481dk.pdf>
- Garagem360. *Multas em shoppings de SP: 10 mil motoristas autuados por estacionamento proibido em 2025*. Janeiro de 2026, com dados da CET-SP. <https://garagem360.com.br/multas-em-shoppings-de-sp-10-mil-motoristas-autuados-por-estacionamento-proibido-em-2025/>

---

<p align="center">Feito para a Global Solution 2026.2 · FIAP</p>
