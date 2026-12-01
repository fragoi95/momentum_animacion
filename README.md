# Cantidad de movimiento y energía cinética — Simulación de colisiones

**Francisco Goitia** · [francisco.goitia@upc.edu](mailto:francisco.goitia@upc.edu)

### [Abrir la simulación interactiva](https://fragoi95.github.io/momentum_animacion/)

Este ejemplo está pensado para acompañar el estudio de la **cantidad de movimiento lineal (momentum)** y la **energía cinética**. Se representan dos esferas que se desplazan en una dimensión, chocan entre sí y rebotan contra paredes idealmente elásticas.

## Cómo trabajar con el ejemplo

En el panel de controles puedes modificar la masa y la velocidad de cada esfera. Los cambios se aplican mientras la animación continúa, sin devolver las esferas a su posición inicial. Su tamaño varía con la masa para facilitar la comparación visual.

Te propongo comenzar con las dos masas iguales y velocidades opuestas. Observa qué sucede cuando chocan. Después, aumenta la masa de una esfera y repite la experiencia. Puedes probar también el caso en que una de ellas está inicialmente en reposo.

Durante la simulación encontrarás los valores de velocidad, cantidad de movimiento y energía cinética de cada esfera. La comparación **antes y después del choque** permite identificar qué magnitudes se conservan.

Para analizar un impacto con calma, utiliza **Pausar** o **Siguiente choque**. El control de rapidez de reproducción solo modifica la velocidad a la que vemos la simulación, no las velocidades físicas de las esferas.

## Qué debemos observar

La cantidad de movimiento es una magnitud vectorial. En este ejemplo, como el movimiento es unidimensional, su signo indica el sentido de desplazamiento:

```text
p = m·v
Eₖ = ½·m·v²
```

En una colisión perfectamente elástica **entre las dos esferas**, la cantidad de movimiento total y la energía cinética total se conservan:

```text
m₁·v₁ᵢ + m₂·v₂ᵢ = m₁·v₁𝒻 + m₂·v₂𝒻
½·m₁·v₁ᵢ² + ½·m₂·v₂ᵢ² = ½·m₁·v₁𝒻² + ½·m₂·v₂𝒻²
```

Ten presente una diferencia importante: **cuando una esfera golpea una pared, la pared ejerce un impulso externo** sobre el sistema formado por las dos esferas. Por eso, su cantidad de movimiento total puede cambiar, aunque en este modelo la energía cinética se conserva. Si modificas directamente una masa o velocidad con los controles, también estás interviniendo sobre el sistema; ese cambio no debe interpretarse como una colisión aislada.

## Acceso al programa

Puedes utilizar la [versión web](https://fragoi95.github.io/momentum_animacion/) sin instalar nada, o descargar [`index.html`](./index.html) y abrirlo en un navegador.

El repositorio incluye también la [versión Python](./momentum_interactivo.py), que se ejecuta con `python momentum_interactivo.py` y requiere Tkinter.

**Alcance:** se consideran choques elásticos ideales en una dimensión. El ejemplo se utiliza para interpretar los principios físicos, no para representar pérdidas de energía o deformaciones reales durante el impacto.
