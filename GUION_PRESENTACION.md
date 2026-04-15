# Guion completo — Interoperabilidad y ABI
## Marvin Moncada · Reyshawn Lawrence | UNADECA · Compiladores e Intérpretes

**Duración estimada:** 12–15 minutos  
**Notebook:** `cuaderno_presentacion.ipynb`  
**Regla de oro:** ejecutar las celdas **en orden, de arriba a abajo**. No saltar ninguna.

---

## Antes de que llegue el profesor

```bash
# En la terminal, desde la carpeta del proyecto:
jupyter notebook cuaderno_presentacion.ipynb
```

Tener abierto el notebook con el kernel conectado y la pantalla compartida lista.

---

---

# PARTE 1: INTRODUCCIÓN Y CONTEXTO
## Presentador: MARVIN

---

### [Celda 1 — Portada] Abrir el notebook

**Acción:** Mostrar la portada en pantalla. NO ejecutar (es markdown).

**Marvin dice:**

> *"Hola. Nuestro proyecto es sobre interoperabilidad entre lenguajes de programación,
> específicamente sobre la ABI — la Application Binary Interface.*
>
> *La pregunta central que guía todo el trabajo es esta:*
> *¿Cómo logran comunicarse dos módulos escritos en lenguajes distintos*
> *sin romper compatibilidad en tiempo de ejecución?*
>
> *No vamos a quedar en teoría — todo lo que van a ver aquí*
> *se compila en vivo y produce resultados reales en esta máquina."*

---

### [Celda 2 — Agenda] Presentar el plan

**Acción:** Mostrar la agenda. NO ejecutar (es markdown).

**Marvin dice:**

> *"Esta es la estructura de la presentación.*
> *Yo voy a cubrir la parte de contexto, la compilación en vivo,*
> *los tamaños de structs, el mapa de memoria, los símbolos y el assembly.*
>
> *Reyshawn va a presentar la parte que más impacta:*
> *el bug, el fix, la incompatibilidad entre plataformas*
> *y el pipeline de interoperabilidad.*
>
> *Al final cerramos juntos."*

---

### [Celda 3 — Contexto] ¿Qué es ABI?

**Acción:** Mostrar la celda de contexto. NO ejecutar (es markdown).

**Marvin dice:**

> *"¿Qué es la ABI? La diferencia con la API es importante.*
>
> *Una API es el mapa: te dice qué funciones existen y cómo usarlas.*
> *La ABI es la estructura que evita que todo colapse:*
> *define cómo esa función viaja en binario.*
>
> *Concretamente: en qué registro del CPU va el primer parámetro,*
> *cómo están ordenados los bytes en un struct,*
> *qué nombre tiene el símbolo en el binario compilado.*
>
> *Cuando dos módulos de distintos lenguajes —digamos C y Rust—*
> *necesitan compartir datos, la ABI es el único contrato que importa.*
> *Si ese contrato está mal... el sistema falla sin avisar.*
>
> *Eso es exactamente lo que vamos a demostrar."*

---

---

# PARTE 2: COMPILACIÓN EN VIVO
## Presentador: MARVIN

---

### [Celda 4 — Setup] Compilar el módulo C

**Acción:** Ejecutar la celda. Sale:
```
✓ Compilación exitosa  → demo_real/structs.so  (15696 bytes)
✓ Plataforma detectada → Linux (System V x86-64 ABI)
```

**Marvin dice:**

> *"Esto no es un archivo prearmado.*
> *Estamos compilando el código C ahora mismo, en vivo, en este Ubuntu.*
>
> *El archivo `demo_real/structs.c` contiene los structs reales*
> *que vamos a usar: dos versiones del mismo struct —*
> *una con padding automático del compilador y otra empaquetada.*
>
> *GCC detectó que estamos en Linux y usó la extensión `.so`.*
> *Si estuviéramos en Windows, habría generado `.dll`.*
> *Eso ya es una primera diferencia de ABI entre plataformas."*

---

---

# PARTE 3: TAMAÑOS Y MAPA DE MEMORIA
## Presentador: MARVIN

---

### [Celda 5 — Tamaños y offsets] sizeof y offsetof reales

**Acción:** Ejecutar la celda. Sale:
```
=== Tamaños reales reportados por GCC ===
  sizeof(EventoNormal)       = 12 bytes
  sizeof(EventoEmpaquetado)  = 6 bytes
  Bytes extra por padding    : 6  bytes desperdiciados

=== Offsets reales de cada campo ===
  EventoNormal (padding automático del compilador):
    flag  → offset 0
    value → offset 4   ← salta 3 bytes de padding
    id    → offset 8
  EventoEmpaquetado (#pragma pack(1) — sin padding):
    flag  → offset 0
    value → offset 1   ← sin padding
    id    → offset 5
```

**Marvin dice:**

> *"Dos structs, mismos tres campos: un `char`, un `int`, otro `char`.*
>
> *El struct normal tiene 12 bytes. El empaquetado tiene 6.*
> *¿Por qué el doble? Por el padding.*
>
> *El procesador lee más eficientemente cuando los enteros de 4 bytes*
> *están alineados a múltiplos de 4 en memoria.*
> *Por eso GCC inserta automáticamente 3 bytes vacíos*
> *entre el campo `flag` y el campo `value`.*
>
> *Eso hace que `value` empiece en el offset 4 en el struct normal,*
> *pero en el offset 1 en el struct empaquetado.*
>
> *Mismos datos. Distinto mapa de memoria.*
> *Ahora van a ver qué pasa cuando mezclas ambos layouts."*

---

### [Celda 6 — Mapa de memoria] Byte a byte

**Acción:** Ejecutar la celda. Sale el mapa visual de bytes.

**Marvin dice:**

> *"Esta es la representación real de cómo se distribuyen los bytes en memoria.*
>
> *Fila superior: el índice de cada byte.*
> *Fila del medio: el valor hexadecimal en ese byte.*
> *Fila inferior: a qué campo pertenece ese byte.*
>
> *El valor que guardamos, 0x12345678, es little-endian.*
> *Eso significa que el byte menos significativo — el 78 — se guarda primero.*
> *En el struct normal esos cuatro bytes están en las posiciones 4, 5, 6 y 7.*
> *En el struct empaquetado están en las posiciones 1, 2, 3 y 4.*
>
> *Mismos datos. Distinto layout.*
>
> *Ahora le paso la palabra a Reyshawn*
> *para mostrar qué pasa cuando C lee el layout equivocado."*

---

---

# PARTE 4: EL BUG Y EL FIX
## Presentador: REYSHAWN

---

### [Celda 7 — Intro Bug] El escenario

**Acción:** Mostrar el texto markdown. NO ejecutar.

**Reyshawn dice:**

> *"Gracias Marv.*
>
> *El escenario es este: tenemos un valor, 0x12345678,*
> *guardado en un struct empaquetado.*
> *El módulo C que lo va a leer espera encontrarlo en un struct normal.*
>
> *Dos módulos distintos. El contrato ABI entre ellos está mal.*
>
> *Lo que van a ver ahora no es un ejemplo inventado.*
> *Es un bug real que ocurre exactamente así en producción:*
> *sin excepción, sin crash,*
> *el programa 'funciona'... pero el número está equivocado."*

---

### [Celda 8 — EL BUG] 0xABAB5A12

**Acción:** Ejecutar la celda. Sale:
```
============================================================
  DEMOSTRACIÓN DE BUG ABI EN VIVO
============================================================
  Valor que guardamos   : 0x12345678  (305419896)
  Valor que C leyó      : 0xABAB5A12  (2880133650)
  Datos corruptos?      : SI
============================================================
```

**Reyshawn dice:**

> *"Guardamos 0x12345678 en un struct empaquetado.*
> *En memoria little-endian, ese valor se almacena como los bytes: 78 56 34 12.*
> *En el struct empaquetado, esos cuatro bytes están en los offsets 1, 2, 3 y 4.*
>
> *¿Qué hace C?*
> *C toma el buffer y busca `value` en el offset 4.*
> *Pero en el offset 4 ya no están los bytes de nuestro valor —*
> *está el byte 12, que era el último byte de value...*
> *más el byte 5A, que es la letra 'Z' del campo `id`...*
> *más los bytes AB AB, que son el marcador centinela que pusimos para rastrear.*
>
> *Esos cuatro bytes leídos como entero little-endian dan 0xABAB5A12.*
>
> *No hubo excepción.*
> *No hubo crash.*
> *El código de C es correcto.*
> *El código de Python es correcto.*
> *Solo el contrato ABI estaba mal.*
> *Eso es lo más peligroso de los errores de ABI."*

---

### [Celda 9 — EL FIX] Layout correcto

**Acción:** Ejecutar la celda. Sale:
```
============================================================
  DESPUÉS DEL FIX (layout correcto)
============================================================
  Valor que guardamos   : 0x12345678  (305419896)
  Valor que C leyó      : 0x12345678  (305419896)
  Datos correctos?      : SI, son iguales
============================================================
```

**Reyshawn dice:**

> *"El fix es simple en concepto, pero crítico en precisión:*
> *declarar el struct en Python con exactamente el mismo padding que tiene en C.*
> *Tres bytes de relleno entre `flag` y `value`.*
>
> *Ahora los dos lados del contrato ABI están de acuerdo.*
> *Python y C ven la misma memoria de la misma manera.*
> *Y el valor regresa correcto: 0x12345678.*
>
> *En Rust, esto se hace con una sola línea:*
> *`#[repr(C)]`*
> *Esa directiva le dice al compilador: no reorganices este struct,*
> *usa el mismo layout que usaría C.*
>
> *La lección es clara: no alcanza con tener los mismos campos.*
> *El orden, el tipo y el padding deben coincidir bit a bit."*

---

---

# PARTE 5: CROSS-PLATFORM E INTEROPERABILIDAD
## Presentador: REYSHAWN

---

### [Celda 10 — Cross-platform] El .dll en Linux

**Acción:** Ejecutar la celda. Sale (en Linux sin .dll):
```
structs.dll no encontrado en el repo.
(El .gitignore lo excluye en Linux — hay que recompilar desde el .c)

Esa es exactamente la situación:
  → Desarrollamos en Windows, compilamos structs.dll
  → Llegamos a este Ubuntu: el .dll no corría
  → Tuvimos que recompilar desde el mismo .c → structs.so
```

*(Si el .dll sí existe en el repo, saldrá el error "invalid ELF header" que es aún más impactante)*

**Reyshawn dice:**

> *"Este .dll lo compilamos en Windows. Es formato PE.*
> *Linux espera formato ELF. Son binarios incompatibles.*
>
> *Aunque el código fuente sea idéntico,*
> *los binarios generados para distintas plataformas no son intercambiables.*
>
> *Esto no fue un ejemplo inventado para la presentación.*
> *Lo vivimos preparando este trabajo:*
> *desarrollamos en Windows, llegamos a este Ubuntu,*
> *y el binario no corría.*
> *Tuvimos que recompilar desde el mismo `.c`.*
> *Ese es el resultado de incompatibilidad de ABI entre plataformas.*
>
> *Misma fuente. Binarios incompatibles. ABI."*

---

### [Celda 11 — Intro Pipeline] Qué habilita la ABI correcta

**Acción:** Mostrar el texto markdown. NO ejecutar.

**Reyshawn dice:**

> *"Hasta ahora mostramos qué rompe la ABI cuando está mal.*
> *Ahora muestro qué habilita cuando está bien definida.*
>
> *Este es el pipeline de interoperabilidad real:*
> *Python construye datos, C los procesa, Python lee los resultados.*
> *Dos lenguajes, sin saber nada el uno del otro.*
> *Solo hablan a través del contrato ABI."*

---

### [Celda 12 — Pipeline] Python → C → Python

**Acción:** Ejecutar la celda. Sale:
```
Paso 1 — Python construye el lote:
  evento[0]: flag='A' value=100 id='1'
  evento[1]: flag='A' value=250 id='2'
  evento[2]: flag='I' value=75 id='3'
  evento[3]: flag='A' value=400 id='4'
  evento[4]: flag='I' value=30 id='5'

Paso 2 — C procesa el lote (Python no sabe cómo, solo llama la función)

Paso 3 — Python lee el resultado:
  Total eventos    : 5
  Suma de valores  : 855
  Valor máximo     : 400
  Eventos activos  : 3

=======================================================
  Python y C intercambiaron datos reales.
  El contrato que lo hizo posible es la ABI.
  Sin padding correcto, sin repr(C), esto falla.
=======================================================
```

**Reyshawn dice:**

> *"Python construyó los datos.*
> *C los procesó — contó los activos, calculó la suma, encontró el máximo.*
> *Python leyó los resultados.*
>
> *Dos lenguajes. Sin saber nada el uno del otro.*
> *Solo hablan a través del contrato ABI:*
> *el layout del struct y la convención de llamada.*
>
> *Eso es la definición exacta de interoperabilidad.*
>
> *Ahora le paso la palabra a Marvin para ver los símbolos del binario."*

---

---

# PARTE 6: SÍMBOLOS, ASSEMBLY Y RUST
## Presentador: MARVIN

---

### [Celda 13 — nm] Símbolos del binario

**Acción:** Ejecutar la celda. Sale los símbolos exportados.

**Marvin dice:**

> *"Con el comando `nm` podemos ver qué nombres exporta el binario compilado.*
>
> *Todos los nombres son planos, sin decoración:*
> *`llenar_normal`, `leer_value_normal`, `procesar_lote`.*
> *Eso es estilo C puro.*
>
> *Cualquier lenguaje — Rust, Python, Go, lo que sea —*
> *puede enlazar con esta biblioteca buscando exactamente ese nombre.*
>
> *Si esto fuera C++ sin `extern "C"`, el nombre sería algo como:*
> *`_Z12llenar_normalP12EventoNormalicc`*
> *Eso es name mangling: el compilador codifica los tipos en el nombre.*
>
> *Por eso existe `extern \"C\"`:*
> *para exportar nombres estables que crucen la frontera ABI sin problema."*

---

### [Celda 14 — Assembly] Calling convention real

**Acción:** Ejecutar la celda. Sale el assembly generado por GCC.

**Marvin dice:**

> *"Aquí vemos el assembly que GCC generó para una función con cuatro parámetros.*
>
> *En Linux, con la convención System V x86-64:*
> *el primer parámetro va en RDI,*
> *el segundo en RSI,*
> *el tercero en RDX,*
> *y el cuarto en RCX.*
>
> *Eso es exactamente lo que dice la especificación System V ABI.*
> *La teoría y el binario real dicen lo mismo.*
>
> *En Windows sería distinto: el orden es RCX, RDX, R8, R9.*
> *Mismo código C. Distinta convención. Si mezclas binarios de ambas plataformas,*
> *los parámetros llegan en el orden equivocado y el resultado es basura.*
>
> *Lo vimos en el bug de antes. La causa raíz es la misma:*
> *el contrato binario entre módulos no coincide."*

---

### [Celda 15 — Rust binding] Comparación

**Acción:** Ejecutar la celda. Sale el código Rust ilustrativo y la tabla comparativa.

**Marvin dice:**

> *"Esto es cómo se vería el mismo binding en Rust.*
>
> *El struct tiene `#[repr(C)]` — garantiza el mismo layout que en C.*
> *El bloque `extern \"C\"` declara el símbolo exacto que vió `nm`.*
> *El wrapper usa `unsafe` — en Rust, cualquier llamada a FFI es unsafe*
> *porque el compilador no puede verificar que el otro lado cumpla los contratos.*

**Reyshawn (señalando la tabla):**

> *"Y la comparación de la tabla resume bien todo:*
> *Python con ctypes es más fácil de explorar — lo usamos para este notebook.*
> *Rust con FFI es más seguro y más rápido — cero overhead en la frontera.*
> *C es el lenguaje que conecta ambos mundos.*
>
> *La ABI es lo que hace posible que los tres convivan."*

---

---

# CIERRE — AMBOS JUNTOS

---

### [Celda 16 — Resumen visual] Leer el cuadro

**Acción:** Ejecutar la celda. Sale el resumen en recuadro con los 7 puntos demostrados.

**Marvin y Reyshawn leen juntos (uno por punto, alternando):**

- Marvin: *"Padding real: GCC confirmó 12 versus 6 bytes"*
- Reyshawn: *"Bug ABI en vivo: dato corrupto sin excepción"*
- Marvin: *"Fix: alinear layout resuelve el problema"*
- Reyshawn: *"Cross-platform: mismo .c, binarios incompatibles"*
- Marvin: *"Interoperabilidad: pipeline Python-C-Python con datos reales"*
- Reyshawn: *"Símbolos reales con nm: sin mangling, enlazado estable"*
- Marvin: *"Assembly y calling convention: la teoría y el binario dicen lo mismo"*

---

### [Celda 17 — Conclusiones] Cierre final

**Acción:** Mostrar el texto markdown. NO ejecutar.

**Marvin:**
> *"Empezamos con una pregunta: cómo se comunican dos módulos escritos*
> *en lenguajes distintos sin romperse en tiempo de ejecución."*

**Reyshawn:**
> *"La respuesta no está en el código fuente.*
> *Está en el binario. En los offsets, los registros, los nombres de símbolos."*

**Marvin:**
> *"La ABI no es teoría de compiladores.*
> *Es la diferencia entre un sistema que funciona*
> *y uno que lee 0xABAB5A12 cuando debería leer 0x12345678."*

**Reyshawn:**
> *"Los errores de ABI no generan excepción.*
> *Simplemente dan el número equivocado.*
> *Eso los hace los defectos más peligrosos en sistemas híbridos."*

**Juntos:**
> *"Esto no fue un ejemplo inventado.*
> *Fue lo que nos pasó desarrollando en Windows y presentando en Ubuntu.*
> *El código era idéntico. El binario era incompatible.*
> *Eso tiene nombre: ABI."*

> *"Gracias."*

---

---

## Tabla resumen de roles

| Sección | Celda | Quien | Duración estimada |
|---------|-------|-------|-------------------|
| Portada + Agenda | 1–2 | Marvin | 1 min |
| Contexto: qué es ABI | 3 | Marvin | 2 min |
| Compilar C en vivo | 4 | Marvin | 1 min |
| Tamaños y offsets reales | 5 | Marvin | 1.5 min |
| Mapa de memoria | 6 | Marvin | 1.5 min |
| Intro el Bug | 7 | Reyshawn | 0.5 min |
| **EL BUG** 0xABAB5A12 | 8 | **Reyshawn** | 2 min |
| **EL FIX** | 9 | **Reyshawn** | 1 min |
| Cross-platform .dll | 10 | Reyshawn | 1 min |
| Intro pipeline | 11 | Reyshawn | 0.5 min |
| **Pipeline Python→C→Python** | 12 | **Reyshawn** | 1 min |
| Símbolos nm | 13 | Marvin | 1 min |
| Assembly calling convention | 14 | Marvin | 1 min |
| Rust binding + tabla | 15 | Ambos | 1 min |
| Resumen visual | 16 | Ambos | 0.5 min |
| Conclusiones finales | 17 | Ambos | 1 min |
| **TOTAL** | | | **~18 min** |

---

## Si algo falla

| Problema | Solución rápida |
|----------|-----------------|
| `gcc: command not found` | `sudo apt install gcc` |
| `nm: command not found` | `sudo apt install binutils` |
| Celda da error de variable no definida | Re-ejecutar desde la celda 4 hacia abajo |
| `ModuleNotFoundError` | `pip install notebook` y reiniciar kernel |
| El resumen visual no imprime bien | Ejecutar de nuevo — a veces el kernel tarda |

---

*Marvin Moncada · Reyshawn Lawrence — UNADECA 2025*
