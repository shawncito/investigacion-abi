# Monólogo de presentación — Marvin Moncada
### Interoperabilidad y ABI

> Léelo en voz alta una vez antes de dormir. No memorices palabras — entiende la idea.
> El día de la presentación, mira la pantalla y habla de lo que ves.

---

## ¿De qué trata todo esto? — La respuesta de 30 segundos

Si el profe te corta y dice *"explícame en una frase de qué va esto"*, di:

> *"Investigamos qué pasa a nivel binario cuando dos programas escritos en lenguajes distintos
> se intentan comunicar — y demostramos en código real qué pasa cuando esa comunicación
> se hace mal: los datos llegan corruptos, sin ningún error visible."*

---

## LAS 3 COSAS MÁS IMPORTANTES

Si el profe dice *"tienen mucho, ¿cuáles son las más importantes y por qué?"*:

---

### #1 — El bug del dato corrupto `0xABAB5A12`

**Por qué es lo más importante:**
Es la prueba empírica de todo. No es teoría. Es un número real, incorrecto, producido
por código correcto. Eso es lo que hace peligrosa a la ABI: no avisa cuando falla.

**Cómo decirlo:**
> *"La más importante es el experimento del dato corrupto. Guardamos el número 305 millones
> y C nos devolvió casi 3 mil millones. Nadie lanzó una excepción. Nadie avisó.
> El error fue que Python y C tenían una definición distinta de dónde empieza un campo
> dentro de la estructura. Eso es un error de ABI — no de lógica, no de algoritmo.
> Y ese tipo de error en producción puede pasar meses sin detectarse."*

---

### #2 — La incompatibilidad Windows/Ubuntu

**Por qué es importante:**
Porque es real y les pasó a ellos. No es un ejemplo de libro.

**Cómo decirlo:**
> *"La segunda es que vivimos la incompatibilidad de ABI entre plataformas mientras preparábamos
> esto. Desarrollamos en Windows, llegamos al Ubuntu de la presentación, y el binario
> no corría — error de formato. El código fuente C es exactamente el mismo.
> Los binarios son incompatibles. Eso tiene nombre: diferencia de ABI entre plataformas.
> Windows usa una convención de llamada. Linux usa otra. Mismo procesador, distinto contrato."*

---

### #3 — La interoperabilidad real funcionando

**Por qué es importante:**
Porque demuestra el lado positivo: cuando el contrato ABI se respeta, dos lenguajes
se comunican perfectamente sin saber nada el uno del otro.

**Cómo decirlo:**
> *"Y la tercera es el pipeline completo funcionando. Python construye datos,
> C los procesa, Python lee los resultados. Dos lenguajes distintos intercambiando
> información real a través de un contrato binario. Eso es interoperabilidad.
> No es una API bonita — es un contrato de bytes, offsets y registros."*

---
---

## SECCIÓN POR SECCIÓN — Monólogo completo

---

### PARTE 1 — La teoría (celdas 1 a 12)

Cuando empieces a hablar de la teoría:

> *"Antes de la demo, dos conceptos clave que son fáciles de confundir:
> API y ABI. La API es el contrato de código fuente — la firma de una función,
> qué parámetros recibe, qué devuelve. La ABI es el contrato binario —
> cómo esos parámetros viajan físicamente en registros del CPU o en la pila,
> cómo se alinean en memoria, cómo se llaman los símbolos en el archivo compilado.*
>
> *Una API te dice qué hacer. La ABI define cómo queda eso en el binario.
> Y si dos lenguajes no coinciden en la ABI, aunque las firmas sean idénticas,
> los datos llegan mal."*

---

### PARTE 2 — Las simulaciones Python (celdas 7, 9, 11)

Si el profe se detiene en las simulaciones:

> *"Estas celdas son simulaciones didácticas — no son el código real de la demo,
> son para visualizar los conceptos antes de verlos en C.*
>
> *La primera muestra que una misma estructura puede pesar 12 bytes o 6 bytes
> dependiendo de cómo se declare. La segunda simula en cuáles registros del CPU
> caerían los argumentos según la convención System V de Linux.
> La tercera muestra cómo C++ genera nombres de símbolo 'mangleados' que
> hacen imposible el enlazado con C sin usar extern 'C'.*
>
> *No son el resultado final — son el mapa antes de ver el territorio real."*

---

### PARTE 3 — Compilación en vivo (celda 19)

> *"Aquí compilamos el módulo C ahora mismo. No es un binario prearmado.
> El archivo structs.c está en el repositorio — pueden verlo.
> Lo que hace GCC con ese archivo cambia dependiendo de la plataforma:
> en Windows produce un .dll, en Linux produce un .so.
> Ambos binarios hacen lo mismo, pero son incompatibles entre sí.
> Eso ya es la primera demostración de ABI en acción."*

---

### PARTE 4 — Tamaños y offsets reales (celda 20)

> *"Estos números no los calculamos nosotros — los reporta GCC directamente.
> sizeof y offsetof son funciones del lenguaje C que preguntan al compilador
> cuánto pesa una estructura y en qué posición cae cada campo.*
>
> *EventoNormal pesa 12 bytes aunque sus campos sumen 6.
> Los 6 bytes extra son padding — relleno que GCC inserta automáticamente.*
>
> *¿Por qué? Porque el CPU x86 lee enteros de 32 bits más eficientemente
> cuando están en una dirección divisible por 4. GCC honra eso.
> Esa decisión del compilador es parte del contrato ABI."*

---

### PARTE 5 — Mapa de memoria (celda 21)

> *"Aquí se ven los bytes físicos en memoria. El 0x41 es la 'A' del campo flag.
> Los tres 0x00 siguientes son el padding — basura de alineación, no datos.
> El 0x78, 0x56, 0x34, 0x12 son el valor 305 millones en little-endian —
> los bytes al revés porque x86 guarda el byte menos significativo primero.*
>
> *Esto es exactamente lo que C ve cuando lee la estructura.
> Si alguien le dice que la estructura tiene otro layout, lee desde la posición
> equivocada. Eso es lo que mostramos después."*

---

### PARTE 6 — El bug (celda 22) ← LA CELDA MÁS IMPORTANTE

> *"Guardamos el número 305 millones en un struct empaquetado — sin padding.
> En ese struct, el campo value empieza en el byte 1.*
>
> *Después le pasamos esos mismos bytes a una función C que espera un struct normal,
> donde value empieza en el byte 4. C lee desde el byte 4.*
>
> *¿Qué hay en el byte 4 del struct empaquetado? El último byte de nuestro valor.
> En los bytes 5, 6 y 7 hay el campo id y bytes de relleno que pusimos como centinela.*
>
> *C toma esos cuatro bytes y los lee como un entero: 2 mil 880 millones.
> Ese número aparece en pantalla. Nadie lanzó error. Nadie se quejó.
> El código de C es correcto. El de Python es correcto.
> Solo el contrato ABI estaba mal."*

---

### PARTE 7 — El fix (celda 23)

> *"El arreglo es una sola cosa: declarar el struct en Python con el mismo padding
> que tiene en C. Le decimos explícitamente: hay 3 bytes de relleno entre flag y value.*
>
> *Ahora los dos lados leen desde la misma posición y el número llega intacto.*
>
> *En Rust esto se escribe con el atributo #[repr(C)] en la definición del struct.
> Una línea que le dice al compilador: no reorganices este struct, usa el layout de C.
> Sin esa línea, Rust puede reordenar los campos para optimizar su propio uso de memoria,
> y el resultado es exactamente el bug que acabamos de ver."*

---

### PARTE 8 — El .dll falla en Ubuntu (celda 25)

> *"El archivo structs.dll lo compilamos en Windows — está en el repositorio.
> Aquí intentamos cargarlo en Ubuntu.*
>
> *El error dice 'invalid ELF header'. ELF es el formato binario de Linux.
> PE es el formato de Windows. Son incompatibles a nivel de formato de archivo,
> de calling convention y de sistema de enlazado.*
>
> *El código fuente C es el mismo. Los binarios no se pueden intercambiar.*
>
> *Esto nos pasó a nosotros. Llegamos a este Ubuntu con el .dll y no corría.
> Recompilamos desde el mismo .c y funcionó. Eso es ABI entre plataformas."*

---

### PARTE 9 — Pipeline de interoperabilidad (celda 26)

> *"Aquí está la interoperabilidad funcionando correctamente.*
>
> *Python construye un lote de cinco eventos — le asigna flags, valores e IDs.
> Llama a una función C pasando ese lote y una estructura para los resultados.
> C recorre el lote, suma los valores, encuentra el máximo, cuenta los activos.*
> *Python lee la estructura de resultados y muestra los números.*
>
> *Python no sabe qué hace C internamente.
> C no sabe que lo llama Python.
> Solo hablan a través del contrato ABI:
> el layout del struct y la convención de llamada.*
> *Eso es exactamente lo que queríamos demostrar."*

---

### PARTE 10 — Símbolos con nm (celda 24)

> *"nm es la herramienta que usan los linkers para ver qué símbolos exporta un binario.*
>
> *Vean los nombres: llenar_normal, procesar_lote, leer_value_normal.
> Nombres planos, exactamente como los escribimos en el .c.*
>
> *El linker conecta una llamada de función con su implementación usando el nombre.
> Si C++ genera un nombre mangleado como _Z14procesar_loteP12EventoNormali,
> el linker de C no lo encuentra y la compilación falla.*
>
> *extern 'C' le dice al compilador: exporta este símbolo con nombre limpio.
> Sin eso, la interoperabilidad entre lenguajes que compilan por separado
> es imposible."*

---

### PARTE 11 — Assembly real (celda 29) ← EL ABOVE AND BEYOND

> *"Esta es la celda que más nos costó entender y la que más nos gustó.*
>
> *Compilamos una función con la opción -S de GCC, que da el assembly directamente.
> Y se puede leer en qué registros del CPU caen los argumentos.*
>
> *En Ubuntu: EDI, ESI, EDX, ECX. Eso es System V — la convención de Linux.*
> *En Windows: ECX, EDX, R8D, R9D. Eso es Microsoft x64.*
>
> *Son los mismos argumentos, mismo procesador físico, diferente convención.
> Por eso no se pueden mezclar binarios de Windows y Linux aunque el hardware sea igual.*
>
> *Y nota que EDI corresponde al primer argumento — que es exactamente lo que
> simulamos en la celda 9 con la lista RDI, RSI, RDX. La teoría y el binario real
> dicen lo mismo."*

---

### PARTE 12 — Binding Rust (celda 30)

> *"Aquí mostramos cómo se vería el lado Rust de todo lo que demostramos.*
>
> *El struct con #[repr(C)] es el equivalente de nuestro layout explícito en Python.
> El bloque extern 'C' es el equivalente de los nombres planos que vimos con nm.*
>
> *Lo interesante es el bloque unsafe. En Python, llamar código C es siempre
> implícitamente inseguro — el compilador no te avisa de nada.
> En Rust, tienes que escribir unsafe explícitamente. No porque sea malo,
> sino porque marca el punto donde el compilador ya no puede verificar la corrección.*
>
> *La frontera ABI es literalmente el límite de lo que Rust puede garantizar.*
> *Esa honestidad en el diseño del lenguaje es lo que hace valioso a Rust
> para sistemas que mezclan C y código moderno."*

---
---

## RESPUESTAS RÁPIDAS — Para preguntas del profe

---

**"¿Qué es ABI en una oración?"**
> *"Es el contrato de cómo un programa compilado se ve en binario: dónde van los argumentos,
> cómo están organizados los datos en memoria, cómo se llaman los símbolos."*

---

**"¿En qué se diferencia de una API?"**
> *"La API es el contrato de código fuente — qué función llamar y con qué parámetros.
> La ABI es el contrato binario — dónde físicamente en el CPU o en memoria van esos parámetros.
> Puedes cambiar la implementación sin romper la API. Si cambias el layout de un struct,
> rompes la ABI aunque la API sea idéntica."*

---

**"¿Por qué eligieron C y Rust?"**
> *"Porque es la combinación más relevante hoy. C tiene 50 años de ecosistema estable.
> Rust tiene seguridad de memoria garantizada en compile-time. La estrategia real en la industria
> es mantener el núcleo legado en C y migrar módulos críticos a Rust.
> Para que eso funcione, necesitas ABI compatible entre los dos."*

---

**"¿Qué hace el #[repr(C)] en Rust?"**
> *"Le dice al compilador que no reorganice los campos del struct para optimizar.
> Por defecto Rust puede reordenar campos para reducir padding. Con #[repr(C)],
> usa el mismo orden y alineación que usaría GCC. Eso garantiza que ambos lados
> lean desde el mismo offset."*

---

**"¿Qué es little-endian?"**
> *"Es el orden en que x86 guarda los bytes de un entero en memoria.
> El byte menos significativo va primero. El número 0x12345678 se guarda
> como 78 56 34 12 — al revés. Por eso cuando C lee desde la posición equivocada
> no solo lee campos incorrectos sino que los interpreta en orden incorrecto también."*

---

**"¿Funciona esto en producción o es solo académico?"**
> *"Es directamente aplicable. Motores de bases de datos como PostgreSQL tienen
> extensiones en C. Navegadores como Firefox usan módulos en Rust conectados
> al núcleo C++. Python mismo usa ABI C para todos sus módulos de extensión
> — si cambias la versión de Python, tienes que recompilar tus módulos .so
> exactamente por esto."*

---

**"¿Cuál fue la parte más difícil de esto?"**
> *"Encontrar el bug real. Sabíamos que el padding causaría un error, pero no sabíamos
> exactamente qué número íbamos a ver en pantalla. Cuando ejecutamos y apareció
> 0xABAB5A12, tuvimos que entender de dónde venía cada byte. Eso es lo que nos
> confirmó que realmente entendíamos el mecanismo, no solo la teoría."*

---

*Tiempo total de demo: ~12 minutos ejecutando todo en orden.*
*Si el profe pide saltar a una parte, usa el índice de arriba.*
