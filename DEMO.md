# Guía de presentación — Interoperabilidad y ABI

## Setup en Ubuntu (hacer esto antes de que llegue el profe)

```bash
# 1. Clonar o actualizar el repo
git clone <url>   # o: git pull

# 2. Instalar Jupyter si no está
pip install notebook

# 3. Verificar que gcc está instalado
gcc --version     # si no: sudo apt install gcc

# 4. Abrir el notebook
jupyter notebook cuaderno.ipynb
```

**El notebook compila el C automáticamente** — no hay que hacer nada extra.

---

## Orden de ejecución el día de la presentación

Correr las celdas **en orden, de arriba a abajo**. No saltar ninguna —
las celdas de la demo real usan variables definidas en celdas anteriores.

| Celda | Qué hace | Quién explica |
|-------|----------|---------------|
| Teoría (1–12) | ABI, calling convention, name mangling | Ambos |
| Labs Python (14, 16) | Struct checker, overhead ABI | Presentador A |
| **Demo real — Paso 1** | Compila el C en vivo | Presentador A |
| **Demo real — Paso 2** | sizeof y offsets reales desde GCC | Presentador A |
| **Demo real — Paso 3** | Mapa de memoria byte a byte | Presentador A |
| **Demo real — Paso 4** | EL BUG: 0x12345678 → 0xABAB5A12 | Presentador B |
| **Demo real — Paso 5** | EL FIX: valor correcto | Presentador B |
| **Cross-platform** | .dll falla en Linux | Presentador B |
| **Interoperabilidad** | Pipeline Python→C→Python | Presentador B |
| **Rust binding** | Cómo se vería en Rust | Ambos |
| **Assembly** | Registros System V reales | Presentador A |
| Resumen | Cuadro final | Ambos |

---

## Líneas clave para decir (no memorizar — leer la pantalla)

**Al compilar en vivo:**
> "Compilamos el C aquí mismo. No es un binario prearmado."

**Al ver el bug (0xABAB5A12):**
> "Guardamos 0x12345678. C leyó ese número. No es un error de lógica —
> es un error de contrato ABI. El código de C es correcto. El de Python es correcto.
> Solo el layout estaba mal."

**Al intentar cargar el .dll en Ubuntu:**
> "Este .dll lo compilamos en Windows. Miren lo que pasa."
> *(ejecutar → error)*
> "Mismo código fuente. Binario incompatible. Eso es incompatibilidad de ABI entre plataformas.
> Y lo vivimos preparando esta presentación."

**Al mostrar el pipeline de interoperabilidad:**
> "Python construyó los datos. C los procesó. Python leyó los resultados.
> Dos lenguajes, sin saber nada el uno del otro, hablando a través del contrato ABI."

**Al mostrar el assembly:**
> "La celda 9 simula System V con RDI, RSI, RDX.
> Aquí está el assembly que GCC generó en este Ubuntu.
> La teoría y el binario real dicen exactamente lo mismo."

---

## Si algo falla

| Problema | Solución |
|----------|----------|
| `ModuleNotFoundError: ctypes` | No debería pasar — es stdlib. Verificar Python 3. |
| `gcc: command not found` | `sudo apt install gcc` |
| `nm: command not found` | `sudo apt install binutils` |
| Celda de bug da valor incorrecto | Recompilar: re-ejecutar celda 1 |
| Jupyter no abre | `pip install notebook` o `pip install jupyterlab` |

---

## Resumen de lo que demuestran

1. **Padding real** — sizeof(EventoNormal)=12 vs sizeof(EventoEmpaquetado)=6, desde GCC
2. **Bug ABI en vivo** — dato corrupto real, no simulado
3. **Fix ABI** — mismo dato, layout correcto
4. **Cross-platform** — .dll no corre en Linux, hay que recompilar
5. **Interoperabilidad** — Python↔C intercambiando datos reales
6. **Name mangling** — símbolos reales con nm
7. **Calling convention** — assembly real con registros System V
8. **Rust FFI** — cómo se vería el mismo binding en el lenguaje del tema
