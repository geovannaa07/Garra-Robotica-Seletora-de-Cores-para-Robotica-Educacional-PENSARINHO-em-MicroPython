from machine import Pin, time_pulse_us
import time


class TCS230:
    """Driver simples para leitura do sensor de cor TCS230/TCS3200."""

    POWER_OFF = (0, 0)
    SCALE_2PCT = (0, 1)
    SCALE_20PCT = (1, 0)
    SCALE_100PCT = (1, 1)

    FILTER_RED = (0, 0)
    FILTER_BLUE = (0, 1)
    FILTER_CLEAR = (1, 0)
    FILTER_GREEN = (1, 1)

    def __init__(self, s0_pin, s1_pin, s2_pin, s3_pin, out_pin):
        self.s0 = Pin(s0_pin, Pin.OUT)
        self.s1 = Pin(s1_pin, Pin.OUT)
        self.s2 = Pin(s2_pin, Pin.OUT)
        self.s3 = Pin(s3_pin, Pin.OUT)
        self.out = Pin(out_pin, Pin.IN)
        self.set_frequency_scaling(self.SCALE_100PCT)

    def set_frequency_scaling(self, scaling):
        self.s0.value(scaling[0])
        self.s1.value(scaling[1])

    def set_color_filter(self, filter_color):
        self.s2.value(filter_color[0])
        self.s3.value(filter_color[1])

    def ler_frequencia(self, timeout_us=1000000):
        high_time = time_pulse_us(self.out, 1, timeout_us)
        low_time = time_pulse_us(self.out, 0, timeout_us)

        if high_time < 0 or low_time < 0:
            return 0

        period_us = high_time + low_time
        if period_us == 0:
            return 0

        return 1_000_000 / period_us

    def ler_cor(self, integration_time_ms=100):
        """Retorna uma tupla normalizada (vermelho, verde, azul)."""
        del integration_time_ms  # reservado para futuras calibrações

        self.set_color_filter(self.FILTER_RED)
        time.sleep_ms(10)
        red = self.ler_frequencia()

        self.set_color_filter(self.FILTER_GREEN)
        time.sleep_ms(10)
        green = self.ler_frequencia()

        self.set_color_filter(self.FILTER_BLUE)
        time.sleep_ms(10)
        blue = self.ler_frequencia()

        max_val = max(red, green, blue)
        if max_val > 0:
            red = (red / max_val) * 255
            green = (green / max_val) * 255
            blue = (blue / max_val) * 255
        else:
            red = green = blue = 0

        return red, green, blue
