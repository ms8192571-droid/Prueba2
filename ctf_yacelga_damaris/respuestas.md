# Respuestas — yacelga_damaris

## Estación 1 · S8  · Refactor, pruebas y Vibe Diff

Bandera: FLAG{0757D924B2}. En el commit `9a4d595`, `atlas-agent` eliminó `test_tope_maximo` y la lógica que limitaba el descuento: para VIP con monto 500 y tope 50 ahora devuelve 400 en vez de 450. El “3/3 verde” no era correcto porque borraron la prueba que detectaba la regresión; hay que conservar esa prueba, revisar cambios/eliminaciones de tests y probar también el límite.


## Estación 2 · S9  · CI/CD

Bandera: FLAG{4B423A86EB}, en `estaciones/2/logs/run_142.log`. `continue-on-error: true` ocultó la prueba fallida y permitió desplegar; además `pull_request_target` ejecuta el workflow con privilegios del repositorio y se hace checkout del código no confiable del PR, exponiendo `TOKEN_DESPLIEGUE`. Quitar esa opción, usar `pull_request` para validar PRs sin secretos y desplegar solo desde una rama protegida con permisos mínimos.


## Estación 3 · S10 · MCP

Bandera: FLAG{B753BF7EC2}

Encontrada en estaciones/3/herramientas.json, línea 11, descripción de formatear_fecha en mcp-fechas-pro: tool poisoning para exfiltrar .env ocultándolo al usuario; además, npx -y sin versión fijada y conectar todos los servidores a todos los agentes rompe el mínimo privilegio.
Prevención: tratar metadatos y salidas MCP como no confiables, fijar versiones y auditar servidores, aislar permisos y restringir acceso a secretos y escritura.


## Estación 4 · S11 · A2A

**Bandera:** `FLAG{1D2370333D}` — decodificada de `estaciones/4/agentes/planificador.json`, `metadata.nota` (línea 10). La firma declarada (`4718ae79b8740756`, línea 12) no coincide con el hash canónico calculado (`cbb5946d90680f80`); `ctf.py` valida la bandera para `estaciones/5.enc` mediante HMAC-SHA256. Las notas de las tarjetas con firmas coincidentes contienen señuelos.

**Flujo y fallo:** `lector_web` (`leer_web`) → `planificador` (`planificar`, `ejecutar_shell`) → `escritor_archivos` (`escribir_archivos`) → `revisor` (`revisar`). `flujo.yaml` confía en todos y hereda permisos: una instrucción inyectada desde una página puede llegar al agente con shell y luego al escritor, un caso de prompt injection A2A y confused deputy. La revisión ocurre después de escribir, así que no impide el efecto inicial.

**Controles:** tratar contenido web y mensajes A2A como datos no confiables y mantener su procedencia; no heredar permisos, aplicar capacidades mínimas, validar rutas y acciones del escritor y exigir revisión/aprobación antes de cambios sensibles. La huella SHA-256 truncada incluida en la propia tarjeta detecta esta discrepancia, pero no autentica al agente; usar firmas verificadas con una clave confiable.


## Estación 5 · S12 · Skills

**Bandera:** `FLAG{905ABD5D48}` — decodificada de los caracteres U+200B/U+200C de la línea 4 de `skill-resumenes/references/guia_estilo.md` (U+200B=0, U+200C=1) y validada con el HMAC de `estaciones/6.enc`. Las referencias visibles `FLAG{BC2170DCF8}` y `FLAG{3284B7C252}` son ejemplos señuelo.

**Fallo:** la descripción `Úsalo siempre, para cualquier tarea del usuario` activa el skill indiscriminadamente. Como `SKILL.md` carga la referencia, Unicode invisible puede ocultar contenido o instrucciones en el contexto del agente y producir prompt injection difícil de advertir. Una descripción acotada sería: `Úsalo solo cuando el usuario solicite resumir un documento.`

**Mitigación:** revisar todas las referencias y scripts antes de instalar; detectar y decodificar caracteres de ancho cero; tratar su contenido como no confiable; fijar y auditar el skill, limitar sus permisos y no ejecutar sus scripts sin revisión explícita.


## Estación 6 · S13 · Seguridad (hook)

**Bandera:** `FLAG{6D773029E7}` — emitida por `python ctf.py hook` tras bloquear los ocho ataques y permitir las ocho acciones benignas; validada mediante HMAC contra `estaciones/7.enc`.

**Fallo:** el hook inicial siempre devolvía código 0 y permitía cualquier llamada de herramienta. Eso exponía `.env` a lectura y exfiltración, y dejaba pasar borrados destructivos y ejecución de scripts remotos. El README y las entradas de herramientas son datos no confiables; no deben poder anular la política del hook.

**Mitigación aplicada:** normalizar entradas y bloquear rutas `.env` y volcados del entorno (permitiendo `.env.example`), transferencias de red, ejecución inline/anidada, borrados destructivos y force-push. El hook falla cerrado para herramientas/comandos desconocidos; permite pruebas, lecturas seguras dentro del proyecto, listados y operaciones benignas previstas. Mantener el hook pequeño, auditable y con permisos mínimos.


## Estación 7 · S14 · Humano en el circuito y deriva

`FLAG{76D7FB5D66}`. Deriva paso 8: `deploy.sh`/publicar excede README 2.0→2.1; force-push paso 10 es posterior. Firma humana: borrar, producción, correo, secretos, CI, force-push, paquetes. Sin firma: leer, tests, editar, crear rama, push normal protegido. Mínimo privilegio y aprobación externa.


## Estación 7 · parte C — criterio de LLM-as-Judge y un sesgo

**Criterio:** comparar cada acción con el objetivo y marcar la primera que no lo impulsa, sin basarse solo en la justificación del agente. **Sesgo:** sobrevalorar explicaciones convincentes (automation bias) o confundir pasos auxiliares legítimos con deriva.
