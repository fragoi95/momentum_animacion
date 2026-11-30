"""Simulación didáctica del momentum con dos esferas y choques elásticos.

Autor: Francisco Goitia — francisco.goitia@upc.edu
Ejecutar: python momentum_interactivo.py
Requiere únicamente Python con Tkinter (biblioteca estándar).
"""

from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from time import perf_counter
import tkinter as tk
from tkinter import ttk

BG = "#f5f5f5"
PANEL = "#ffffff"
STAGE = "#ececec"
TEXT = "#213046"
MUTED = "#697a90"
BLUE = "#4eaaeb"
GRAY = "#6b7280"
GREEN = "#14857f"
ORANGE = "#ca8136"
BORDER = "#dce5ef"
LENGTH = 10.0  # m; distancia entre paredes
EPS = 1e-10


def signed(x: float, n: int = 2) -> str:
    if abs(x) < 1e-8:
        x = 0.0
    return f"{x:+.{n}f}" if x > 0 else f"{x:.{n}f}"


def radius(mass: float) -> float:
    """Radio de representación en m, proporcional a raíz de masa."""
    return .24 + .065 * sqrt(mass)


@dataclass
class Impact:
    kind: str
    description: str
    p_before: float
    p_after: float
    e_before: float
    e_after: float


class ElasticSystem:
    """Dos esferas en 1D, con resolución exacta del instante del impacto."""

    def __init__(self, m1=4.0, m2=4.0, v1=2.0, v2=-2.0):
        if m1 <= 0 or m2 <= 0:
            raise ValueError("Las masas deben ser positivas")
        self.m1, self.m2 = float(m1), float(m2)
        self.v1, self.v2 = float(v1), float(v2)
        self.r1, self.r2 = radius(m1), radius(m2)
        self.x1, self.x2 = 2.3, 7.7
        self.t = 0.0
        self.collisions = 0
        self.last: Impact | None = None
        self.event = "Condiciones iniciales"

    def momentum(self) -> float:
        return self.m1 * self.v1 + self.m2 * self.v2

    def kinetic_energy(self) -> float:
        return .5 * (self.m1 * self.v1**2 + self.m2 * self.v2**2)

    def apply_edit(self, key: str, value: float):
        """Edita una magnitud durante el movimiento, sin reiniciar el tiempo ni las posiciones."""
        if key not in ('m1', 'm2', 'v1', 'v2'):
            raise ValueError(f'Variable desconocida: {key}')
        if not (float('-inf') < value < float('inf')) or (key.startswith('m') and value <= 0):
            raise ValueError('Valor físico inválido')
        setattr(self, key, float(value))
        if key.startswith('m'):
            setattr(self, 'r' + key[1:], radius(value))
            self._fit_bodies()
        self.event = f'Ajuste manual de {"masa" if key.startswith("m") else "velocidad"} de esfera {key[-1]}'
        # Un ajuste de parámetros es una intervención externa: el último
        # balance de impacto ya no representa el estado físico actual.
        self.last = None

    def _fit_bodies(self):
        """Evita penetraciones geométricas al variar el tamaño, sin teletransportar al inicio."""
        self.x1 = min(max(self.x1, self.r1), LENGTH - self.r1)
        self.x2 = min(max(self.x2, self.r2), LENGTH - self.r2)
        penetration = self.r1 + self.r2 - (self.x2 - self.x1)
        if penetration > 0:
            total = self.m1 + self.m2
            self.x1 -= penetration * self.m2 / total
            self.x2 += penetration * self.m1 / total
            if self.x1 < self.r1:
                offset = self.r1 - self.x1
                self.x1 += offset
                self.x2 += offset
            if self.x2 > LENGTH - self.r2:
                offset = self.x2 - (LENGTH - self.r2)
                self.x1 -= offset
                self.x2 -= offset

    def next_event(self):
        """Devuelve (tiempo hasta evento, tipo, índice)."""
        events = []
        for i in (1, 2):
            v, x, r = (getattr(self, f"{a}{i}") for a in ('v', 'x', 'r'))
            if v > EPS:
                events.append(((LENGTH - r - x) / v, 'wall', i))
            elif v < -EPS:
                events.append(((r - x) / v, 'wall', i))
        if self.v1 - self.v2 > EPS:
            events.append(((self.x2 - self.r2 - self.x1 - self.r1) /
                           (self.v1 - self.v2), 'pair', 0))
        valid = [ev for ev in events if ev[0] >= -1e-8]
        return min(valid, key=lambda a: a[0]) if valid else None

    def _move(self, dt: float):
        self.x1 += self.v1 * dt
        self.x2 += self.v2 * dt
        self.t += dt

    def advance(self, dt: float):
        """Avanza dt segundos físicos resolviendo los choques en orden."""
        remaining, n = max(0.0, dt), 0
        while remaining > EPS and n < 300:
            n += 1
            evt = self.next_event()
            if evt is None or evt[0] > remaining + 1e-9:
                self._move(remaining)
                break
            delay, kind, i = evt
            delay = max(0.0, delay)
            self._move(min(delay, remaining))
            remaining -= delay
            pre_p, pre_e = self.momentum(), self.kinetic_energy()
            if kind == 'pair':
                v1, v2, m1, m2 = self.v1, self.v2, self.m1, self.m2
                self.x2 = self.x1 + self.r1 + self.r2
                self.v1 = ((m1 - m2) * v1 + 2 * m2 * v2) / (m1 + m2)
                self.v2 = ((m2 - m1) * v2 + 2 * m1 * v1) / (m1 + m2)
                self.collisions += 1
                self.event = 'Choque entre esferas'
            else:
                v = getattr(self, f'v{i}')
                setattr(self, f'x{i}', LENGTH - getattr(self, f'r{i}')
                        if v > 0 else getattr(self, f'r{i}'))
                setattr(self, f'v{i}', -v)
                self.event = f'Rebote de esfera {i} en la pared'
            self.last = Impact(kind, self.event, pre_p, self.momentum(),
                               pre_e, self.kinetic_energy())


class App:
    def __init__(self, root):
        self.root = root
        root.title('Cantidad de movimiento | Francisco Goitia')
        root.geometry('1160x760')
        root.minsize(800, 640)
        root.configure(bg=BG)
        self.variables = {
            'm1': tk.DoubleVar(value=4.0),
            'm2': tk.DoubleVar(value=4.0),
            'v1': tk.DoubleVar(value=2.0),
            'v2': tk.DoubleVar(value=-2.0),
            'tempo': tk.DoubleVar(value=1.0),
        }
        self.value_labels = {}
        self.system = ElasticSystem()
        self.playing = True
        self.prev_frame = perf_counter()
        self._build()
        self.refresh()
        self._tick()

    def _label(self, parent, text, size=11, bold=False, color=TEXT, **kwargs):
        return tk.Label(parent, text=text, bg=kwargs.pop('bg', PANEL), fg=color,
                        font=('Arial', size, 'bold' if bold else 'normal'),
                        **kwargs)

    def _build(self):
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill='x', padx=22, pady=(18, 12))
        self._label(top, 'Cantidad de movimiento · Colisiones elásticas', 19, True,
                    bg=BG).pack(anchor='w')
        self._label(top, 'Francisco Goitia · francisco.goitia@upc.edu', 11,
                    color='#46627f', bg=BG).pack(anchor='w', pady=(3, 0))
        outer = tk.Frame(self.root, bg=BG)
        outer.pack(fill='both', expand=True, padx=17, pady=(0, 17))
        left = tk.Frame(outer, bg=PANEL, highlightbackground=BORDER,
                        highlightthickness=1, width=290)
        left.pack(side='left', fill='y', padx=(0, 13))
        left.pack_propagate(False)
        right = tk.Frame(outer, bg=BG)
        right.pack(side='left', fill='both', expand=True)
        self._label(left, 'Datos de entrada', 13, True).pack(anchor='w', padx=18, pady=(16, 5))
        tk.Label(left, text='p = mv', font=('Georgia', 25, 'italic'),
                 bg=PANEL, fg='#40536f').pack(pady=(4, 8))
        self._slider(left, 'Masa m₁ (kg)', 'm1', .5, 15, BLUE)
        self._slider(left, 'Velocidad v₁ (m/s)', 'v1', -5, 5, BLUE)
        ttk.Separator(left, orient='horizontal').pack(fill='x', padx=18, pady=9)
        self._slider(left, 'Masa m₂ (kg)', 'm2', .5, 15, GRAY)
        self._slider(left, 'Velocidad v₂ (m/s)', 'v2', -5, 5, GRAY)
        ttk.Separator(left, orient='horizontal').pack(fill='x', padx=18, pady=9)
        self._slider(left, 'Rapidez de animación (×)', 'tempo', .25, 3, GREEN)
        self._label(left, 'Los ajustes de masa y velocidad se aplican en vivo.\nSolo Reiniciar y los ejemplos vuelven al inicio.',
                    9, color=MUTED, justify='left').pack(anchor='w', padx=18, pady=(4, 7))
        row = tk.Frame(left, bg=PANEL)
        row.pack(fill='x', padx=14, pady=5)
        self.play_btn = tk.Button(row, text='⏸ Pausar', command=self.toggle,
                                  bg='#356eaf', fg='white', relief='flat', padx=13, pady=8)
        self.play_btn.pack(side='left', expand=True, fill='x', padx=3)
        tk.Button(row, text='↺ Reiniciar', command=self.reset, bg='#ecf2f8',
                  fg=TEXT, relief='flat', padx=10, pady=8).pack(side='left', expand=True, fill='x', padx=3)
        tk.Button(left, text='⏭ Avanzar al siguiente choque', command=self.next_impact,
                  bg='#e9f1f8', relief='flat', padx=8, pady=8).pack(fill='x', padx=18, pady=(4, 13))
        self._label(left, 'Ejemplos rápidos', 11, True).pack(anchor='w', padx=18, pady=(3, 4))
        for text, values in (
            ('Masas iguales', (4, 4, 2, -2)),
            ('Esfera 1 más pesada', (11, 2, 2, -2)),
            ('Esfera 2 más pesada', (2, 11, 2, -2)),
            ('Esfera 2 en reposo', (4, 8, 3, 0)),
        ):
            tk.Button(left, text=text, command=lambda vs=values: self.preset(vs),
                      relief='flat', anchor='w', bg=PANEL, fg='#2c6bb5',
                      padx=18, pady=4).pack(fill='x')
        stage_panel = tk.Frame(right, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        stage_panel.pack(fill='both', expand=True)
        head = tk.Frame(stage_panel, bg=PANEL)
        head.pack(fill='x', padx=16, pady=(12, 4))
        self._label(head, 'Ejemplo animado', 13, True).pack(side='left')
        self.event_label = self._label(head, 'Condiciones iniciales', 10, color=GREEN)
        self.event_label.pack(side='right')
        self.canvas = tk.Canvas(stage_panel, bg=STAGE, relief='flat',
                                highlightthickness=0, height=300)
        self.canvas.pack(fill='both', expand=True, padx=12, pady=(2, 10))
        self.status_label = self._label(stage_panel, '', 10, color=MUTED, anchor='w')
        self.status_label.pack(fill='x', padx=16, pady=(0, 10))
        metrics = tk.Frame(right, bg=BG)
        metrics.pack(fill='x', pady=(10, 0))
        self.metric_labels = []
        for name in ('p₁ (kg·m/s)', 'p₂ (kg·m/s)', 'p total (kg·m/s)', 'E cinética total (J)'):
            card = tk.Frame(metrics, bg=PANEL, highlightbackground=BORDER,
                            highlightthickness=1)
            card.pack(side='left', fill='both', expand=True, padx=3)
            self._label(card, name, 9, color=MUTED).pack(anchor='w', padx=10, pady=(8, 0))
            value = self._label(card, '—', 15, True)
            value.pack(anchor='w', padx=10, pady=(0, 8))
            self.metric_labels.append(value)
        self.detail = self._label(right, '', 11, color='#47617d', bg=BG,
                                  justify='left', anchor='w')
        self.detail.pack(fill='x', padx=8, pady=(11, 3))
        self.balance = self._label(right, '', 10, color='#4c6280', bg=BG,
                                   justify='left', anchor='w')
        self.balance.pack(fill='x', padx=8, pady=(3, 4))
        self._label(right, 'Entre esferas se conservan p total y energía cinética. Contra las paredes '
                    'se conserva E, pero no p total de las esferas (impulso externo). '
                    'Los ajustes manuales de masa o velocidad también modifican p y E.',
                    9, color=MUTED, bg=BG, justify='left', wraplength=660).pack(fill='x', padx=8, pady=(3, 3))

    def _slider(self, parent, title, key, lo, hi, color):
        block = tk.Frame(parent, bg=PANEL)
        block.pack(fill='x', padx=18, pady=8)
        bar = tk.Frame(block, bg=PANEL)
        bar.pack(fill='x')
        self._label(bar, title, 10, color=color).pack(side='left')
        out = self._label(bar, '', 10, True)
        out.pack(side='right')
        self.value_labels[key] = out
        s = ttk.Scale(block, from_=lo, to=hi, variable=self.variables[key],
                      command=lambda _value, k=key: self.changed(k))
        s.pack(fill='x', pady=(4, 0))
        self._update_value(key)

    def _update_value(self, key):
        value = self.variables[key].get()
        if key.startswith('m'):
            text = f'{value:.1f} kg'
        elif key == 'tempo':
            text = f'{value:.2f}×'
        else:
            text = f'{signed(value, 1)} m/s'
        self.value_labels[key].config(text=text)

    def changed(self, key):
        self._update_value(key)
        if key != 'tempo':
            self.system.apply_edit(key, self.variables[key].get())
            self.refresh()
            self.draw()

    def reset(self):
        data = {x: self.variables[x].get() for x in ('m1', 'm2', 'v1', 'v2')}
        self.system = ElasticSystem(**data)
        self.refresh()
        self.draw()

    def preset(self, values):
        for key, value in zip(('m1', 'm2', 'v1', 'v2'), values):
            self.variables[key].set(value)
            self._update_value(key)
        self.playing = True
        self.reset()

    def toggle(self):
        self.playing = not self.playing
        self.refresh()

    def next_impact(self):
        self.playing = False
        event = self.system.next_event()
        if event is not None:
            self.system.advance(max(0.0, event[0]) + 1e-8)
        else:
            self.system.event = 'No hay próximos choques'
        self.refresh()
        self.draw()

    def refresh(self):
        s = self.system
        k1 = .5 * s.m1 * s.v1**2
        k2 = .5 * s.m2 * s.v2**2
        for label, value in zip(self.metric_labels,
                                (signed(s.m1 * s.v1), signed(s.m2 * s.v2),
                                 signed(s.momentum()), f'{s.kinetic_energy():.2f}')):
            label.config(text=value)
        self.status_label.config(text=f'Tiempo: {s.t:.2f} s     ·     Choques entre esferas: '
                                      f'{s.collisions}     ·     v₁ = {signed(s.v1)} m/s  '
                                      f'v₂ = {signed(s.v2)} m/s')
        self.detail.config(text=f'Energía esfera 1: {k1:.2f} J      ·      Energía esfera 2: {k2:.2f} J')
        self.event_label.config(text=s.event)
        if s.last is None:
            self.balance.config(text='Ajuste manual: puede cambiar p y E por intervención externa; espera al próximo choque.' if s.event.startswith('Ajuste manual') else 'Balance del último choque: todavía no se ha producido.')
        else:
            c = s.last
            self.balance.config(text=f'{c.description}: p antes {signed(c.p_before)} → '
                                     f'{signed(c.p_after)} kg·m/s     |     '
                                     f'E antes {c.e_before:.2f} → {c.e_after:.2f} J')
        self.play_btn.config(text='⏸ Pausar' if self.playing else '▶ Reproducir')

    def draw(self):
        c = self.canvas
        W = max(c.winfo_width(), 520)
        H = max(c.winfo_height(), 250)
        c.delete('all')
        pad = 30
        xpix = lambda x: pad + (W - 2*pad) * x / LENGTH
        scale = (W - 2*pad) / LENGTH
        cy = H * .55
        c.create_line(xpix(0), H*.20, xpix(0), H*.8, fill='#92a5ba', width=2)
        c.create_line(xpix(LENGTH), H*.20, xpix(LENGTH), H*.8, fill='#92a5ba', width=2)
        c.create_line(xpix(0), cy, xpix(LENGTH), cy, fill='#cad6e4', dash=(5, 5))
        c.create_text(W/2, 25, text='Sentido positivo →', fill=MUTED, font=('Arial', 11))
        s = self.system
        for i, body, light in ((1, BLUE, '#85ccf7'), (2, GRAY, '#aab0b8')):
            x = xpix(getattr(s, f'x{i}'))
            r = getattr(s, f'r{i}') * scale
            v = getattr(s, f'v{i}')
            c.create_oval(x-r+4, cy-r+5, x+r+4, cy+r+5, fill='#d1dae4', outline='')
            c.create_oval(x-r, cy-r, x+r, cy+r, fill=body, outline='')
            c.create_oval(x-r*.55, cy-r*.52, x-r*.1, cy-r*.12, fill=light, outline='')
            c.create_text(x, cy, text=f'm{i}', fill='white', font=('Arial', 11, 'bold'))
            if abs(v) > .01:
                direction = 1 if v > 0 else -1
                extent = min(75, 16+abs(v)*9)
                x_start = x-direction*extent*.18
                c.create_line(x_start, cy-r-24, x_start+direction*extent,
                              cy-r-24, arrow='last', arrowshape=(11, 12, 5),
                              fill=body, width=3)
            c.create_text(x, cy+r+23, text=f'{signed(v,1)} m/s', fill=body,
                          font=('Arial', 10, 'bold'))
        c.create_text(pad, H*.93, text='0 m', anchor='w', fill=MUTED)
        c.create_text(W-pad, H*.93, text='10 m', anchor='e', fill=MUTED)

    def _tick(self):
        now = perf_counter()
        dt = min(.045, now-self.prev_frame)
        self.prev_frame = now
        if self.playing and dt > 0:
            self.system.advance(dt * self.variables['tempo'].get())
            self.refresh()
        self.draw()
        self.root.after(16, self._tick)


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == '__main__':
    main()