from machine import Pin, PWM, I2C, time_pulse_us
import time

# ================= CONFIGURAÇÕES =================
LIMITE_CM = 50      # abaixo dessa distância, a vaga está ocupada
LEITURAS = 3        # medições por vaga para tirar a média
VAGA_PCD = 2        # índice da vaga PCD na lista (0 = vaga 1, 2 = vaga 3)

# ================= SENSORES (entradas) =================
# (nome, TRIG, ECHO)
SENSORES = [
    ("Vaga 1",       Pin(2, Pin.OUT), Pin(3, Pin.IN)),
    ("Vaga 2",       Pin(6, Pin.OUT), Pin(7, Pin.IN)),
    ("Vaga 3 (PCD)", Pin(8, Pin.OUT), Pin(9, Pin.IN)),
]

# ================= SAÍDAS =================
# (LED verde, LED vermelho) de cada vaga
LEDS = [
    (Pin(10, Pin.OUT), Pin(11, Pin.OUT)),
    (Pin(12, Pin.OUT), Pin(13, Pin.OUT)),
    (Pin(14, Pin.OUT), Pin(15, Pin.OUT)),
]

servo = PWM(Pin(16))
servo.freq(50)

buzzer = PWM(Pin(17))
buzzer.duty_u16(0)

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400000)


# ================= DISPLAY LCD 16x2 I2C =================
class LCD:
    """Controla o LCD 16x2 pelo módulo I2C (PCF8574), sem biblioteca externa."""

    def __init__(self, i2c, endereco=0x27):
        self.i2c = i2c
        self.endereco = endereco
        self.luz = 0x08                      # luz de fundo ligada
        time.sleep_ms(50)
        for n in (0x03, 0x03, 0x03, 0x02):   # coloca o LCD no modo 4 bits
            self._nibble(n << 4, 0)
            time.sleep_ms(5)
        for c in (0x28, 0x0C, 0x06, 0x01):   # 2 linhas, liga a tela, cursor anda, limpa
            self._comando(c)

    def _enviar_byte(self, b):
        self.i2c.writeto(self.endereco, bytes([b | self.luz]))

    def _nibble(self, n, rs):
        self._enviar_byte(n | rs | 0x04)     # pulso no pino E
        self._enviar_byte(n | rs)

    def _enviar(self, valor, rs):
        self._nibble(valor & 0xF0, rs)
        self._nibble((valor << 4) & 0xF0, rs)

    def _comando(self, c):
        self._enviar(c, 0)
        if c in (0x01, 0x02):
            time.sleep_ms(2)

    def escrever(self, linha, texto):
        """Escreve um texto (até 16 caracteres) na linha 0 ou 1."""
        self._comando(0x80 | (0x40 if linha else 0x00))
        texto = (texto + " " * 16)[:16]
        for ch in texto:
            self._enviar(ord(ch), 1)


lcd = LCD(i2c)


# ================= FUNÇÕES DOS SENSORES =================
def medir_distancia(trig, echo):
    """Mede a distância em cm de um sensor HC-SR04."""
    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    duracao = time_pulse_us(echo, 1, 30000)
    if duracao < 0:
        return None
    return duracao * 0.0343 / 2


def vaga_ocupada(trig, echo):
    """Retorna True se a vaga está ocupada, False se está livre."""
    medidas = []
    for _ in range(LEITURAS):
        d = medir_distancia(trig, echo)
        if d is not None:
            medidas.append(d)
        time.sleep_ms(20)

    if not medidas:
        return False
    return sum(medidas) / len(medidas) < LIMITE_CM


# ================= FUNÇÕES DAS SAÍDAS =================
def atualizar_led(verde, vermelho, ocupada):
    """Vaga ocupada = vermelho aceso. Vaga livre = verde aceso."""
    if ocupada:
        verde.off()
        vermelho.on()
    else:
        verde.on()
        vermelho.off()


def mover_cancela(angulo):
    """Gira o servo: 0 graus = cancela fechada, 90 graus = aberta."""
    pulso_ms = 0.5 + (angulo / 180) * 2.0
    servo.duty_u16(int(pulso_ms / 20 * 65535))


def alerta_pcd():
    """Três bipes quando a vaga PCD é ocupada."""
    for _ in range(3):
        buzzer.freq(1000)
        buzzer.duty_u16(32768)
        time.sleep_ms(200)
        buzzer.duty_u16(0)
        time.sleep_ms(150)


def atualizar_display(livres, cancela_aberta):
    if livres == 0:
        lcd.escrever(0, "    LOTADO!")
    else:
        lcd.escrever(0, f"Vagas livres: {livres}")
    lcd.escrever(1, "Cancela: ABERTA" if cancela_aberta else "Cancela: FECHADA")


def enviar_status(estados, livres):
    """Mostra o status no Serial, simulando o envio para um app ou painel (IoT)."""
    print("===== STATUS DO ESTACIONAMENTO =====")
    for (nome, trig, echo), ocupada in zip(SENSORES, estados):
        d = medir_distancia(trig, echo)
        dist = f"{d:.0f} cm" if d is not None else "sem leitura"
        print(f"{nome}: {'OCUPADA' if ocupada else 'LIVRE'} ({dist})")
    print(f"Vagas livres: {livres} de {len(SENSORES)}")
    print("Cancela:", "ABERTA" if livres > 0 else "FECHADA (LOTADO)")


# ================= PROGRAMA PRINCIPAL =================
print("Monitor de vagas iniciado")
estados_anteriores = None
pcd_anterior = False

while True:
    # 1. Lê as entradas: True = ocupada, False = livre
    estados = [vaga_ocupada(trig, echo) for _, trig, echo in SENSORES]

    # 2. Processa: conta as vagas livres
    livres = estados.count(False)
    cancela_aberta = livres > 0

    # 3. Aciona as saídas só quando algo mudou
    if estados != estados_anteriores:
        for (verde, vermelho), ocupada in zip(LEDS, estados):
            atualizar_led(verde, vermelho, ocupada)
        mover_cancela(90 if cancela_aberta else 0)
        atualizar_display(livres, cancela_aberta)
        enviar_status(estados, livres)

        # Alerta só no momento em que a vaga PCD passa de livre para ocupada
        if estados[VAGA_PCD] and not pcd_anterior:
            print("ALERTA: vaga PCD ocupada! Verificar credencial.")
            alerta_pcd()

        estados_anteriores = estados
        pcd_anterior = estados[VAGA_PCD]

    time.sleep_ms(300)