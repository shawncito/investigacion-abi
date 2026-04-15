# Para Reyshawn — Todo lo que necesitas saber antes de la presentación

Marv escribió todo esto. Lee esto antes de abrir el notebook.

---

## De qué trata el proyecto

Investigación sobre **ABI (Application Binary Interface)** — el contrato binario
que permite que dos programas escritos en lenguajes distintos se comuniquen.
El tema central es interoperabilidad **C y Rust**, demostrado con código real.

**El argumento principal del paper:**
> Los errores de ABI no generan excepción. Simplemente dan el número equivocado.
> Eso los hace los defectos más peligrosos en sistemas híbridos.

---

## Qué hay en el repositorio

```
cuaderno.ipynb       ← el notebook principal, corre todo aquí
informe_ieee.tex     ← paper en formato IEEE (compilar con pdflatex)
referencias.bib      ← bibliografía
DEMO.md              ← checklist rápido para el día de la presentación
demo_real/
  structs.c          ← código C real que se compila en vivo durante la demo
```

---

## Cómo correrlo en tu Ubuntu — 3 comandos

```bash
# 1. Clonar o actualizar
git clone https://github.com/Marvs04/investigacion-abi.git
cd investigacion-abi

# 2. Instalar Jupyter si no lo tienes
pip install notebook

# 3. Abrir
jupyter notebook cuaderno.ipynb
```

`gcc` y `nm` ya vienen en Ubuntu. No hay que instalar nada más.

**El notebook compila el C automáticamente** cuando corres la primera celda de la demo.
No hagas nada manual — solo corre las celdas en orden de arriba a abajo.

---

## Estructura del notebook (33 celdas)

| Bloque | Celdas | Qué hace |
|--------|--------|----------|
| Teoría | 1–12 | ABI vs API, calling convention, name mangling, padding |
| Labs Python | 14, 16 | Checker de structs, simulador de overhead ABI |
| **Demo real** | 18–24 | Compila C en vivo, bug `0xABAB5A12`, fix, símbolos `nm` |
| Cross-platform | 25 | El .dll de Windows falla en Linux |
| **Interoperabilidad** | 26–28 | Pipeline Python→C→Python + binding Rust |
| Assembly | 29–30 | Registros System V reales desde el assembly |
| Resumen | 31–32 | Cuadro final |
| Guión | 33 | Esta misma guía, dentro del notebook |

---

## La división de la presentación

### Tú (Reyshawn) presentas estas celdas:

#### [Celda 4 — EL BUG] El dato corrupto

Ejecuta la celda. Aparece:
```
Valor que guardamos   : 0x12345678  (305419896)
Valor que C leyó      : 0xABAB5A12  (2880133650)
Datos corruptos: SI
```

**Di esto, exactamente así:**

> *"Guardamos 0x12345678 en un struct empaquetado.*
> *En memoria little-endian, ese valor se guarda como los bytes: 78 56 34 12.*
> *En el struct empaquetado, esos bytes están en los offsets 1, 2, 3 y 4.*
>
> *C lee el buffer asumiendo que 'value' está en el offset 4.*
> *En el offset 4 encuentra 0x12 — el último byte de nuestro valor.*
> *En el offset 5 encuentra 0x5A — la 'Z' del campo id.*
> *En los offsets 6 y 7 encuentra 0xAB 0xAB — bytes centinela.*
>
> *Esos cuatro bytes leídos como entero little-endian dan 0xABAB5A12.*
> *No hubo excepción. No hubo crash.*
> *El código de C es correcto. El código de Python es correcto.*
> *Solo el contrato ABI estaba mal. Eso es lo más peligroso.*"

---

#### [Celda 5 — EL FIX]

Ejecuta la celda. Aparece `0x12345678` correcto.

> *"El fix es declarar el struct con el mismo padding que tiene en C.*
> *Tres bytes de relleno entre 'flag' y 'value'.*
> *Ahora los dos lados del contrato ABI están de acuerdo.*
>
> *En Rust esto se hace con una línea: `#[repr(C)]`.*
> *Esa directiva le dice al compilador: no reorganices este struct,*
> *usa el mismo layout que usaría C.*"

---

#### [Celda CROSS-PLATFORM] El .dll falla en Linux

Ejecuta la celda. Aparece:
```
Error: demo_real/structs.dll: invalid ELF header
```

> *"Este .dll lo compilamos en Windows. Es formato PE.*
> *Linux espera formato ELF. Aunque el código fuente es idéntico,*
> *los binarios son incompatibles.*
>
> *Esto no fue un ejemplo inventado.*
> *Lo vivimos preparando esta presentación:*
> *desarrollamos en Windows, llegamos a este Ubuntu y el binario no corría.*
> *Tuvimos que recompilar desde el mismo .c.*
> *Eso tiene nombre: incompatibilidad de ABI entre plataformas.*"

---

#### [Celda INTEROPERABILIDAD] Pipeline Python → C → Python

Ejecuta la celda. Aparece:
```
total_eventos: 5  |  suma: 855  |  máximo: 400  |  activos: 3
```

> *"Python construyó los datos. C los procesó. Python leyó los resultados.*
> *Dos lenguajes, sin saber nada el uno del otro.*
> *Solo hablan a través del contrato ABI:*
> *el layout del struct y la convención de llamada.*
> *Eso es la definición exacta de interoperabilidad.*"

---

### Marv presenta estas celdas:

- **Celdas 1–3**: compila el C en vivo, tamaños reales, mapa de memoria
- **Celda nm**: símbolos del binario, name mangling
- **Celda Assembly**: registros System V reales vs Windows
- **Celda Rust binding**: comparación ctypes vs Rust FFI

---

## Cierre — los dos juntos

> **Marv:** *"Empezamos con una pregunta: cómo se comunican dos módulos*
> *escritos en lenguajes distintos sin romperse en tiempo de ejecución."*
>
> **Reyshawn:** *"La respuesta no está en el código fuente.*
> *Está en el binario. En los offsets, los registros, los nombres de símbolos."*
>
> **Marv:** *"La ABI no es teoría de compiladores.*
> *Es la diferencia entre un sistema que funciona*
> *y uno que lee 0xABAB5A12 cuando debería leer 0x12345678."*
>
> **Reyshawn:** *"Los errores de ABI no generan excepción.*
> *Simplemente dan el número equivocado.*
> *Eso los hace los defectos más peligrosos en sistemas híbridos."*
>
> **Juntos:** *"Esto no fue un ejemplo inventado.*
> *Fue lo que nos pasó desarrollando en Windows y presentando en Ubuntu.*
> *El código era idéntico. El binario era incompatible. Eso tiene nombre: ABI."*

---

## Si algo falla el día de la presentación

| Problema | Solución rápida |
|----------|-----------------|
| `gcc: command not found` | `sudo apt install gcc` |
| `nm: command not found` | `sudo apt install binutils` |
| `ModuleNotFoundError` | `pip install notebook` y reiniciar |
| Celda da error de variable | Re-ejecutar desde la celda 1 hacia abajo |
| El .dll no aparece en la celda 25 | Normal — el .gitignore lo excluye en Linux |

---

## Para el paper IEEE

```bash
sudo apt install texlive-full   # una vez
pdflatex informe_ieee.tex
bibtex   informe_ieee
pdflatex informe_ieee.tex
pdflatex informe_ieee.tex
```

El PDF queda en `informe_ieee.pdf`.

---

*Cualquier duda: contacta a Marv antes de la presentación.*
