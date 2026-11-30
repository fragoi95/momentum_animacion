# Momentum y energía cinética — simulador interactivo

**Francisco Goitia** · [francisco.goitia@upc.edu](mailto:francisco.goitia@upc.edu)

[**Abrir simulación interactiva (GitHub Pages)**](https://fragoi95.github.io/momentum_animacion/)

Aplicación didáctica para visualizar colisiones elásticas unidimensionales de dos esferas entre paredes rígidas e idealmente elásticas.

## Funcionalidades

- Ajustar **masa y velocidad inicial de cada esfera**.
- Modificar las masas y velocidades **durante la animación, sin reiniciar las posiciones ni el tiempo**.
- Observar el cambio de tamaño de las esferas cuando cambia su masa.
- Pausar, reanudar, reiniciar y avanzar al siguiente choque.
- Utilizar ejemplos predefinidos con masas iguales, diferentes y una esfera inicialmente detenida.
- Consultar velocidades, momento lineal y energía cinética, así como los valores inmediatamente anteriores y posteriores a cada choque.
- Ajustar la rapidez de reproducción independientemente de las velocidades físicas.

Las esferas mantienen los colores originales del ejemplo: azul y gris.

## Modelo físico

Para un choque **entre las esferas**, en ausencia de impulsos externos durante la colisión, se cumplen las expresiones:

```text
p = m·v
E_c = ½·m·v²

m₁·v₁ᵢ + m₂·v₂ᵢ = m₁·v₁𝒻 + m₂·v₂𝒻
½·m₁·v₁ᵢ² + ½·m₂·v₂ᵢ² = ½·m₁·v₁𝒻² + ½·m₂·v₂𝒻²
```

En los rebotes contra las paredes, la energía cinética se conserva, pero el momento lineal total de **las dos esferas** puede variar debido al impulso externo de la pared. Cambiar manualmente una masa o velocidad también altera el estado del sistema y no constituye una colisión aislada.

## Cómo usarlo

**En el navegador:** abrir el [ejemplo en GitHub Pages](https://fragoi95.github.io/momentum_animacion/). La versión web está en [`index.html`](./index.html) y puede abrirse localmente sin instalar nada.

**En Python:** ejecutar `python momentum_interactivo.py` desde la carpeta del proyecto. Requiere Python con Tkinter disponible.

Este programa tiene fines educativos; utiliza colisiones elásticas ideales en una dimensión.
