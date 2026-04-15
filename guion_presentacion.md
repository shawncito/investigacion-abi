# Guion completo de presentación: ABI e interoperabilidad

## Roles
- Reyshawn: explicación de riesgos ABI, fix y validación
- Marvin: contexto, investigación, demo bug y cierre

## Tabla de ejecución en vivo
| minuto | persona | texto exacto | accion en vivo | resultado esperado |
|---|---|---|---|---|
| 00:00 | Marvin | Buenas tardes. Hoy mostramos cómo la ABI define la interoperabilidad real entre lenguajes. | Abrir cuaderno_presentacion.ipynb y mostrar portada | Audiencia entiende objetivo de la charla |
| 01:00 | Reyshawn | Nuestro problema: dos módulos pueden compilar bien y aun así intercambiar datos corruptos por una ABI mal alineada. | Mostrar sección de narrativa | Contexto técnico del riesgo ABI |
| 02:30 | Marvin | Investigamos API vs ABI, calling conventions, mangling de símbolos y layout de memoria. | Ejecutar celda de extracción y narrativa | Resumen investigativo con evidencia |
| 04:00 | Reyshawn | Vamos al demo en vivo: compilamos C en este momento. | Ejecutar celda demo_setup_compile | Compilación exitosa de structs.so |
| 05:00 | Marvin | Ahora provocamos un bug ABI real: mismo valor escrito, lectura corrupta. | Mostrar salida bug en demo_bug_y_fix | Aparece valor corrupto 0xABAB5A12 |
| 06:30 | Reyshawn | Aplicamos el fix: mismo layout que C, y el valor vuelve a ser correcto. | Mostrar salida fix en demo_bug_y_fix | Valor correcto 0x12345678 |
| 08:00 | Marvin | La interoperabilidad sí funciona cuando respetamos el contrato ABI. | Mostrar salida demo_pipeline | Total 5, suma 855, máximo 400, activos 3 |
| 09:30 | Reyshawn | Validamos automáticamente que el bug/fix/pipeline están correctos antes de exponer. | Ejecutar celda de asserts | Validaciones críticas en verde |
| 10:30 | Marvin | Este gráfico resume el impacto: ABI mal definida produce datos incorrectos sin excepción. | Ejecutar celda de visuales | Gráfico y artefactos exportados |
| 12:00 | Reyshawn | Conclusión: la ABI no es detalle académico, es contrato binario de producción. | Mostrar cierre técnico | Mensaje final claro |
| 13:00 | Marvin | Gracias. Estamos listos para preguntas y para re-ejecutar cualquier demo en vivo. | Cerrar con sección final | Transición a preguntas |

## Texto literal de cierre

**Reyshawn:** "El código fuente puede verse bien, pero si la ABI no coincide, el sistema falla en silencio."

**Marvin:** "Por eso diseñar bien la frontera ABI es diseñar software confiable entre lenguajes."
