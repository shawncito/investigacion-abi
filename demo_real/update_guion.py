import json, pathlib

BASE = pathlib.Path(__file__).parent.parent

GUION = """\
---

## Guion de demo: quien dice que y POR QUE pasa cada cosa

La clave no es solo ejecutar las celdas — es explicar el mecanismo.
Cada bloque indica que ejecutar, que aparece en pantalla, y por que ocurre.

---

## PRESENTADOR A — La teoria se vuelve real

---

### [Celda 1] Compilar el modulo C en vivo

**Ejecuta la celda. Aparece:** `Compilacion exitosa -> structs.so`

> "Compilamos el C ahora mismo, en vivo.
> No es un archivo prearmado — el .c esta en el repositorio y el binario
> se construye en cada plataforma. Si el profe quiere modificar algo, podemos."

---

### [Celda 2] Tamanos reales desde GCC

**Ejecuta la celda. Aparece:**

    sizeof(EventoNormal)       = 12 bytes
    sizeof(EventoEmpaquetado)  = 6 bytes
    offset value (normal)      = 4
    offset value (packed)      = 1

**Explicar el POR QUE:**

> "Mismo struct, mismo contenido — uno pesa 12 bytes y el otro 6.
>
> La razon: el CPU x86 requiere que un entero de 32 bits este en una
> direccion divisible por 4. Si no, el procesador necesita dos ciclos
> de bus para leerlo en lugar de uno — es menos eficiente, y en algunas
> arquitecturas como ARM directamente causa un crash.
>
> Entonces GCC inserta 3 bytes de relleno entre 'flag' y 'value'
> para que 'value' caiga exactamente en el offset 4 — divisible por 4.
> Eso es el padding. El compilador lo hace automaticamente. Es parte del ABI.
>
> El struct empaquetado desactiva eso. 'value' cae en offset 1 — no alineado.
> Funciona, pero paga un costo de rendimiento por cada lectura."

---

### [Celda 3] Mapa de memoria byte a byte

**Ejecuta la celda. Senalar los bytes de padding.**

> "Estos bytes con puntos son el padding fisico en memoria — no contienen datos utiles.
> Son el espacio que el compilador reservo para mantener la alineacion.
>
> Y aqui esta el problema concreto que vamos a demostrar:
> C asume que 'value' empieza en el offset 4.
> Si le mandamos un struct donde 'value' esta en offset 1,
> C lee desde la posicion equivocada. Eso es exactamente lo siguiente."

---

## PRESENTADOR B — El dano real y la solucion

---

### [Celda 4 — EL BUG] Dato corrupto en tiempo real

**Ejecuta la celda. Aparece:**

    Valor que guardamos   : 0x12345678  (305419896)
    Valor que C leyo      : 0xABAB5A12  (2880133650)
    Datos corruptos: SI

**Explicar el mecanismo exacto:**

> "Guardamos 0x12345678 en un struct empaquetado.
> En memoria little-endian, ese valor se guarda como los bytes: 78 56 34 12.
> En el struct empaquetado, esos bytes estan en los offsets 1, 2, 3 y 4.
>
> C lee el buffer asumiendo struct normal, donde 'value' esta en el offset 4.
> En el offset 4 encuentra: el byte 0x12 — ultimo byte de nuestro valor.
> En el offset 5 encuentra: 0x5A — que es la 'Z' del campo id.
> En los offsets 6 y 7 encuentra: 0xAB 0xAB — bytes centinela que pusimos.
>
> Esos cuatro bytes leidos como entero little-endian dan 0xABAB5A12.
> Ese es el numero que aparece en pantalla.
>
> No hubo excepcion. No hubo segfault. El codigo de C es correcto.
> El codigo de Python es correcto. Solo el contrato ABI estaba mal.
> Esto es lo mas peligroso de los errores de ABI: no avisan."

---

### [Celda 5 — EL FIX] Mismo valor, layout correcto

**Ejecuta la celda. Aparece:**

    Valor que guardamos   : 0x12345678
    Valor que C leyo      : 0x12345678
    Datos correctos: SI

**Explicar el POR QUE funciona:**

> "El fix es declarar el struct en Python con el mismo padding que tiene en C.
> Le decimos explicitamente que hay 3 bytes de relleno entre 'flag' y 'value'.
> Ahora los dos lados del contrato ABI estan de acuerdo, y los datos llegan intactos.
>
> En Rust esto se escribe con una sola linea: #[repr(C)] en la definicion del struct.
> Esa directiva le dice al compilador: no reorganices este struct,
> usa el mismo layout que usaria C.
> Sin eso, Rust puede reordenar los campos para optimizar,
> y el programa se rompe exactamente como acabamos de ver."

---

### [Celda CROSS-PLATFORM] El .dll falla en Linux

**Ejecuta la celda. Aparece:**

    Error: demo_real/structs.dll: invalid ELF header

**Explicar:**

> "Este .dll lo compilamos en Windows. Es formato PE — el formato binario de Windows.
> Linux espera formato ELF. Aunque el codigo C fuente es identico,
> los binarios son incompatibles.
>
> Esto no fue un ejemplo que inventamos.
> Lo vivimos preparando esta presentacion: desarrollamos en Windows,
> llegamos al Ubuntu de la presentacion, y el binario no corria.
> Tuvimos que recompilar desde el mismo .c. Eso tiene nombre: ABI."

---

### [Celda INTEROPERABILIDAD] Pipeline Python a C a Python

**Ejecuta la celda. Aparece:**

    total_eventos:   5 | suma: 855 | maximo: 400 | activos: 3

**Explicar:**

> "Esto es interoperabilidad. Python construyo los datos usando el contrato ABI
> que C espera. C los proceso — calculo la suma, el maximo, cuantos eventos
> tienen flag activo. Python leyo el resultado.
>
> Python no sabe nada de la logica interna de C.
> C no sabe que lo llama Python.
> Solo hablan a traves del contrato ABI: el layout del struct y
> la convencion de llamada. Eso es la definicion exacta de interoperabilidad."

---

## PRESENTADOR A — La profundidad tecnica

---

### [Celda nm] Simbolos reales del binario

**Ejecuta la celda. Senalar los nombres planos.**

> "Esto es nm — la herramienta que usan los linkers para ver que simbolos
> exporta un binario. Vean: 'llenar_normal', 'procesar_lote'. Nombres planos.
>
> Por que importa: el linker conecta una llamada de funcion con su implementacion
> usando el nombre del simbolo. Si C++ genera un nombre mangleado como
> _Z14procesar_loteP12EventoNormali, el linker de C no lo va a encontrar.
> La aplicacion no va a compilar.
>
> extern 'C' le dice al compilador: exporta este simbolo con nombre limpio,
> como si fuera C. Sin esa directiva, la interoperabilidad entre lenguajes
> que compilan por separado no es posible."

---

### [Celda ASSEMBLY] Calling convention real — System V en accion

**Ejecuta la celda. Aparece el assembly con EDI, ESI, EDX, ECX.**

> "Compilamos una funcion con gcc -S, que da el assembly directo.
> Se puede ver exactamente en que registros del CPU caen los argumentos.
>
> El primer argumento va a EDI. El segundo a ESI. El tercero a EDX.
> Eso es System V x86-64 — la convencion de llamada de Linux.
> Es exactamente lo que mostramos en la simulacion teorica de arriba.
>
> La razon por la que los argumentos van en registros y no en la pila
> es rendimiento: leer de un registro es un ciclo de clock.
> Leer de memoria puede ser decenas. Por eso los primeros seis argumentos
> van en registros en System V.
>
> Y por que Windows usa registros distintos — RCX, RDX, R8, R9 —
> es una decision de diseno diferente de Microsoft.
> Mismo hardware, ABI diferente. Por eso los binarios de Windows y Linux
> son incompatibles aunque corran en el mismo procesador fisico."

---

### [Celda RUST BINDING] El lado Rust del contrato

**Ejecuta la celda. Senalar la tabla comparativa al final.**

> "Mostramos la contraparte Rust de todo lo que demostramos en Python.
> El struct con #[repr(C)] corresponde a nuestro layout explicito en ctypes.
> El bloque extern 'C' corresponde a los nombres planos que vimos con nm.
>
> Y el bloque unsafe es lo interesante: en Python, llamar codigo C es
> siempre implicitamente inseguro. En Rust, el compilador te obliga
> a escribir 'unsafe' explicitamente para hacer eso.
> No porque sea malo — sino porque marca donde termina la garantia del compilador.
> La frontera ABI es literalmente el limite de lo que Rust puede verificar."

---

## CIERRE CONJUNTO

> **Presentador A:** "Empezamos con una pregunta: como se comunican dos modulos
> escritos en lenguajes distintos sin romperse en tiempo de ejecucion?"
>
> **Presentador B:** "La respuesta no esta en el codigo fuente.
> Esta en el binario. En los offsets, los registros, los nombres de simbolos."
>
> **Presentador A:** "La ABI no es teoria de compiladores.
> Es la diferencia entre un sistema que funciona
> y uno que lee 0xABAB5A12 cuando deberia leer 0x12345678."
>
> **Presentador B:** "Y los errores de ABI no generan excepcion.
> Simplemente dan el numero equivocado.
> Eso los hace los defectos mas peligrosos en sistemas hibridos."
>
> **Juntos:** "Esto no fue un ejemplo inventado.
> Fue lo que nos paso desarrollando en Windows y presentando en Ubuntu.
> El codigo era identico. El binario era incompatible. Eso tiene nombre: ABI."

---

*Tiempo estimado de la demo completa: 12-15 minutos.*
"""

with open(BASE / "cuaderno.ipynb", encoding="utf-8") as f:
    nb = json.load(f)

nb["cells"][-1]["source"] = GUION

with open(BASE / "cuaderno.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)

print("Guion actualizado en celda", len(nb["cells"]))
