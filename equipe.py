from machine import Pin, PWM, time_pulse_us
import sys
import time
import math
from tcs230 import TCS230
# === CONFIGS DO SENSOR DE COR TCS230 === #
tcs = TCS230(s0_pin=14, s1_pin=15, s2_pin=16, s3_pin=17, out_pin=18)
# === CONFIGS DOS LEDs === #
led_red = Pin(13, Pin.OUT)   
led_green = Pin(10, Pin.OUT)
led_blue = Pin(11, Pin.OUT)  
# === CONFIGS DO SENSOR ULTRASSÔNICO === #
trig_pin = Pin(32, Pin.OUT)
echo_pin = Pin(33, Pin.IN)
# === SERVOS === #
base = PWM(Pin(25),freq=50)
ombro = PWM(Pin(26),freq=50)
cotovelo = PWM(Pin(27),freq=50)
punho = PWM(Pin(9),freq=50)
garra = PWM(Pin(12),freq=50)
#==dimensoes===#
tamanho = 20 #tamanho do braço
capacidade = 0 #quantidade de objetos na lixeira
capacidade_max = 5 #capacidade máxima da lixeira
dimensao_do_cubo=2 #dimensão do cubo que será pego


angulo_agora = { #dicionário para definir o ângulo atual
    "base": 52,
    "ombro": 65,
    "cotovelo": 90,
    "punho":77,
    "garra":77
}


def get_angulo_agora(servo): #retorna angulo agora de um servo
    if servo == base: return angulo_agora["base"]
    elif servo == ombro: return angulo_agora["ombro"]
    elif servo == garra:return angulo_agora["garra"]
    elif servo == punho: return angulo_agora["punho"]
    return angulo_agora["cotovelo"]


def angulo_to_duty(angulo): #converte valor do ângulo para o duty do servomotor
  angulo = int(round(angulo))
  min_duty = 40
  max_duty = 115
  duty = int(min_duty + (angulo / 180) * (max_duty - min_duty))
  return duty


def mover_servo(servo, angulo): #define movimento do servo
  if servo==base:
    angulo_agora["base"]= angulo
  elif servo==cotovelo:
    angulo_agora["cotovelo"]= angulo
  elif servo==punho:
    angulo_agora["punho"]= angulo
  elif servo==garra:
    angulo_agora["garra"]= angulo
  else:
    angulo_agora["ombro"]= angulo
  servo.duty(angulo_to_duty(angulo))


def mover_servo_suave(servo, angulo_alvo, passo=2, delay=20): #faz com que o servo se movimente devagar
    inicio = get_angulo_agora(servo)
    while abs(inicio - angulo_alvo) > passo:
        inicio += passo if angulo_alvo > inicio else -passo
        mover_servo(servo, inicio)
        time.sleep_ms(delay)


def restaurar_posicao(): #retorna os servos para a posição de varredura
    mover_servo_suave(ombro, 60)
    mover_servo_suave(cotovelo, 120)
    mover_servo_suave(punho, 90)
    abrir_garra()
    time.sleep_ms(500)


def varredura(): #faz a base realizar a varredura
    global capacidade
    restaurar_posicao()
    for angulo in range(30, 151, 5):
        if capacidade >= capacidade_max: #termina o programa caso a capacidade esteja cheia
            restaurar_posicao()
            print("Capacidade da lixeira cheia, por favor esvaziá-la")
            sys.exit(1)
        mover_servo_suave(base, angulo)
        time.sleep_ms(300)
        distancia = calcular_distancia()
        if distancia is not None and distancia < 40 and distancia > 5:  # Limite de 40cm
            angombro,angcotovelo,angpunho= calcular_angulos(distancia,tamanho)
            pegar_objeto(angombro,angcotovelo,angpunho)
    for angulo in range(150, 29, -5):
        if capacidade >= capacidade_max: #termina o programa caso a capacidade esteja cheia
            restaurar_posicao()
            print("Capacidade da lixeira cheia, por favor esvaziá-la")
            sys.exit(1)
        mover_servo_suave(base, angulo)
        time.sleep_ms(300)
        distancia = calcular_distancia()
        if distancia is not None and distancia < 40 and distancia > 5:  # Limite de 40cm
            angombro,angcotovelo,angpunho= calcular_angulos(distancia,tamanho)
            pegar_objeto(angombro,angcotovelo,angpunho)


def calcular_distancia(): #calcula a distância utilizando o tempo
    trig_pin.value(0)
    time.sleep_us(5)
    trig_pin.value(1)
    time.sleep_us(10)
    trig_pin.value(0)
    duracao = time_pulse_us(echo_pin, 1, 30000)
    if duracao < 0:
        return None  #falha na medição
    distancia = 340 * duracao/20000
    return distancia




def calcular_angulos(distancia, tamanho): #descobre os ângulos por meio de fórmulas
    if distancia is None or distancia >= 40 or distancia < 5:
        return None, None, None #caso distância não atenda os critérios
    radianos = math.acos(distancia/(2*tamanho))
    angombro = int(math.degrees(radianos))
    angcotovelo = 180 - (2*angombro)
    angpunho = 180 - angombro - angcotovelo
    print(f"Objeto encontrado! Distância: {distancia}")
    return angombro, angcotovelo, angpunho


#funções para mover a garra
def abrir_garra(): #valor do ângulo para abrir
    mover_servo_suave(garra, 90)


def fechar_garra(): #valor do ângulo para fechar
    mover_servo_suave(garra, 170)
def olhar_cor():
   #codigo da detecçao de cor 
    red, green, blue = tcs.ler_cor() #chama a função que retorna os valores de r, g e b
    print(f"R: {red}, G: {green}, B: {blue}") #mostra os valores no console
    maior = max(red,green,blue) #valor mínimo para detectar e acender uma cor
    if red>=maior:
        led_red.value(1) 
        return "red"
    if green>=maior:
        led_green.value(1)
        return "green"
    if blue>=maior:
        led_blue.value(1)
        return "blue"
def pegar_guardar(): #define a posição para soltar um objeto na lixeira
    global capacidade
    ang_guardar_base = 90
    ang_guardar_ombro = 90
    ang_guardar_cotovelo = 150
    ang_guardar_punho = 150
    ang_guardar_red = 0
    ang_guardar_green = 90
    ang_guardar_blue = 180
   
    #move o braço em direção à lixeira nas costas do mesmo
    cor = olhar_cor()
    if cor=="red":
        mover_servo_suave(base, ang_guardar_red)
        mover_servo_suave(ombro, ang_guardar_ombro)
        mover_servo_suave(cotovelo, ang_guardar_cotovelo)
        mover_servo_suave(punho, ang_guardar_punho)
        abrir_garra() #solta o objeto na lixeira
        led_red.value(0) #desliga o LED vermelho
    elif cor=="green":
        mover_servo_suave(base, ang_guardar_green)
        mover_servo_suave(ombro, ang_guardar_ombro)
        mover_servo_suave(cotovelo, ang_guardar_cotovelo)
        mover_servo_suave(punho, ang_guardar_punho)
        abrir_garra() #solta o objeto na lixeira
        led_green.value(0) #desliga o LED vermelho
    elif cor=="blue":
        mover_servo_suave(base, ang_guardar_blue)
        mover_servo_suave(ombro, ang_guardar_ombro)
        mover_servo_suave(cotovelo, ang_guardar_cotovelo)
        mover_servo_suave(punho, ang_guardar_punho)
        abrir_garra() #solta o objeto na lixeira
        led_blue.value(0)
    abrir_garra() #solta o objeto na lixeira
    led_blue.value(0) #desliga o LED azul
    led_green.value(0) #desliga o LED verde
    led_red.value(0) #desliga o LED vermelho

    print("Objeto colocado na lixeira")
    capacidade = capacidade + 1
    restaurar_posicao() #volta para a posição inicial


def pegar_objeto(angombro, angcotovelo, angpunho): # move os motores lentamente até suas posições
    mover_servo_suave(ombro, angombro, passo=2, delay=20)
    mover_servo_suave(cotovelo, angcotovelo, passo=2, delay=20)
    mover_servo_suave(punho, angpunho, passo=2, delay=20)
    fechar_garra()
    pegar_guardar()


while True: #realiza todos os procedimentos dentro de um loop
    varredura()
