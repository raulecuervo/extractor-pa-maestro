# Changelog — extractor-pa

Formato basado en fases del plan (`../_codigo_extraido_pp/PLAN_EXTRACTOR_MAESTRO.md`).
Capa de seguimiento: ver `../_codigo_extraido_pp/PLAN_EXTRACTOR_SEGUIMIENTO.md`.

**Cambia cifras.** Estas versiones cambian lo que un aplicativo calcula o
muestra para los mismos archivos. Subir el pin a través de una de ellas mueve
cifras o alertas, así que conviene subir juntos los aplicativos que se comparan
entre sí (`python scripts/pines_consumidores.py`):
0.12.0 (fórmulas A, B y C) · 0.13.0 (trayectoria ideal) · 0.14.0 (año sin meta,
decreciente a cero) · 0.15.0 (umbrales de las alertas) · 0.16.0 (PAV) ·
0.17.0 (AV de CONSTANTE sin reportes) · 0.19.0 (códigos con prefijo, pesos del
objetivo y en «2.86%», planes antiguos 2021–2025) · 0.20.0 (unidad de medida
de las fichas técnicas; fichas de Juventud) ·
0.21.0 (años sueltos en las fechas, tolerancia de los acumulados, formatos sin
bloques de %) · 0.22.0 (fechas escritas como texto día/mes/año) ·
0.24.0 (códigos con punto doble, BOM o espacio por punto) ·
0.26.0 (exigencia de reporte por años con meta; CONSTANTE sin reporte exigible = 0) ·
0.27.0 (fin efectivo según periodicidad; metas anteriores al inicio cuentan) ·
0.30.0 (la meta del período de un CONSTANTE es la meta del año).

**Cambia alertas.** Igual que las anteriores, pero sobre las alertas de
calidad (tipos, severidades o cuándo saltan) y no sobre las cifras:
0.29.0 (tolerancia de pesos 0,1 pp; sobre ejecución Info / posible escala
Advertencia; exigencia de reporte con fin efectivo y periodicidad del plan;
reglas nuevas del plan, la serie y el cruce).

## [0.30.0] — La meta de un CONSTANTE es la de su propio año (23-dic-2026)

**Cambia cifras** de los CONSTANTE cuya meta cambia de un año a otro.

- **`calc_meta_periodo`**: en CONSTANTE con meta distinta de 0, `MP = MV` en todos
  los cortes. Antes interpolaba desde la meta del año anterior,
  `MV₋₁ + (MV − MV₋₁)·f`: al pasar de 140.000 a 100.000 exigía 120.000 a junio;
  ahora, 100.000. Es la regla del formato oficial 3.9 (columnas «Acumulada» y
  «Aux meta del periodo») desde el 23-dic-2026.
- Rige también cuando el año aún no exige reporte (anual a junio): la meta es la
  del año, aunque el avance siga siendo el de la última vigencia que lo exigió.
- Cambian MP, MA, PAV, PHV y TID de esos indicadores. PAF no cambia: divide por
  la meta final. Tampoco cambian los años sin meta (sostienen el último nivel),
  los CONSTANTE con la misma meta todos los años ni los demás tipos.
- Pruebas: `tests/test_constante_meta_del_anio.py`.

## [0.29.1] — Unidades de las ponderaciones en los mensajes (1-nov-2026)

Corrección de texto. **No cambia cifras ni alertas**: los mismos hallazgos, con la
misma severidad y el mismo `valor`; solo cambia la descripción.

- **`PLAN_NO_VIGENTE_CON_PESO`** (V18, `vigencia_ponderacion`): en un plan en
  fracción el mensaje imprimía el peso crudo con «%» («No Vigente pero pondera
  0.005%»). Ahora lo lleva a puntos porcentuales con la escala del plan (el mismo
  `_factor` de V0–V2, calculado sobre los pesos sueltos de IR e IP): «pondera
  0.5%». El texto con «%» («0,5%») no se multiplica. `valor` conserva el número
  tal como lo trae el plan.
- **`CRUCE_IND_NO_EN_SEGUIMIENTO`**: el detalle decía «peso 0.005» sin unidad y
  en la escala del archivo; ahora «peso 0.5%», con la escala del plan.
- Revisados sin cambio: V0/V1/V2 (`PLAN_PESO_*`, ya en puntos), `SEG_NO_VIGENTE_CON_PESO`
  (muestra el número del formato sin «%»), las reglas de la serie y de
  sobre ejecución (formatean la fracción con `:.0%`) y las descripciones del catálogo.
- Pruebas: `tests/test_b2_jerarquia.py::test_v18_*`.

## [0.29.0] — Reglas unificadas de calidad: decisiones F0, reglas del pipeline y nuevas (1-nov-2026)

**Cambia alertas** (ADR-001, `docs/adr/ADR-001-catalogo-alertas.md`). No cambia
cifras. Los consumidores que se comparan entre sí (alertas-seguimientos,
sispp-gobierno, sispp-SDP) deben subir juntos; el gate de paridad de la app
cambia en las severidades y en `ADVERTENCIA_META_SIN_REP`.

### Cambiado

- **Tolerancia de las sumas de ponderación: 0,1 pp** (`TOLERANCIA_PESO_PP`,
  antes 0,5). V0, V1 y V2 alertan diferencias mayores que 0,1 puntos.
- **Sobre ejecución y escala.** `ADVERTENCIA_AVANCE`, `ADVERTENCIA_LIMITE_VIG`,
  `ADVERTENCIA_ACUM_META_VIG`, `ADVERTENCIA_ACUM_META_FIN` y el lado alto de
  `ADVERTENCIA_PCT_HASTA_VIG` pasan a severidad **Info** (sobre ejecución, techo
  naranja del semáforo) y suben a **Advertencia** por encima de **250 %** de la
  meta (`UMBRAL_ESCALA`; posible error de escala). Los tipos conservan su nombre.
  `validar_archivo` / `validar_consistencia` reciben `umbral_escala=`.
- **`ADVERTENCIA_META_SIN_REP` (meta sin reporte exigible)** usa las reglas de
  exigencia de la 0.27.0: `exige_reporte_en` (solo años con meta programada y
  no después del año de fin), `sin_iniciar_al_corte`, `trimestre_exigible` y
  **`fin_efectivo`** (un anual que termina en junio no exige Q2; un trimestral
  que termina en junio no exige Q3). Con `periodicidad_plan={código: periodicidad}`
  (nuevo parámetro de `validar_archivo` / `validar_consistencia`) manda la
  **periodicidad del plan**; `calidad.evaluar(plan=…, seguimiento=…)` la pasa
  sola. Es la misma regla que da «Sin reporte» en `estado_reporte` del tablero.
- **V15 `meta_fuera_de_rango`** se parte en dos alertas del mismo tipo: metas
  anteriores a la fecha de inicio (con `metas_antes_de_inicio`: solo metas > 0;
  regla `META_ANTES_INICIO`) y metas posteriores a la fecha de fin (con meta
  programada; `PLAN_META_DESPUES_FIN`).
- **V17 `metas_vs_meta_final`** se parte en tres (`PLAN_SUMA_METAS_VS_MF`,
  `PLAN_CONSTANTE_METAS_DISTINTAS` —ahora compara **todas** las metas del
  CONSTANTE, no solo la última—, `PLAN_ULTIMA_META_VS_MF`). La tolerancia (0,5)
  se acota al 1 % de la meta: 0,8 frente a 1 sí alerta.
- `codigo_seguimiento_sin_plan` pasa de INFO a ADVERTENCIA (como `CRUCE_IND_NO_EN_PLAN`).
- `ParametrosCalidad.incluir_no_vigentes` es `False` por defecto: los No Vigentes
  solo conservan «No Vigente con ponderación» y el cambio de estado (RN-06).

### Añadido

- Reglas nuevas del **plan** (en `validar_reglas`, tipo = código canónico):
  `PLAN_METAS_NO_MONOTONAS` (CRECIENTE que baja / DECRECIENTE que sube),
  `PLAN_FECHA_VACIA`, `PLAN_FECHA_COMO_TEXTO`, `PLAN_VIGENCIA_VACIA`,
  `PLAN_SIN_RESPONSABLE` (producto vigente sin entidad), `PLAN_CODIGO_MAL_ESCRITO`
  (`utilidades.codigo_mal_escrito` hecho alerta).
- Reglas nuevas del **seguimiento** (`calidad.reglas_seguimiento`, solo por
  `evaluar`): `SEG_REPORTE_NEGATIVO`, `SEG_NO_VIGENTE_CON_PESO`, `SERIE_RETROCESO`,
  `SERIE_REPORTE_SIN_META`, `SERIE_ESCALA` (> 250 % o meta 0–1 con reporte > 1 en
  años cerrados), `SERIE_SOBREEJECUCION` (Info), `META_ANTES_INICIO` sobre las
  metas del formato cuando no hay plan.
- Reglas de **cruce** plan ↔ seguimiento (`calidad.reglas_cruce`):
  `CRUCE_IND_NO_EN_PLAN` (solo vigentes), `CRUCE_IND_NO_EN_SEGUIMIENTO` (vigente,
  con peso e iniciado al corte), `CRUCE_PERIODICIDAD_DISTINTA`.
- `evaluar(..., corte=(año, trimestre))` sitúa el seguimiento en ese corte.
- Funciones de conveniencia: `calidad.alertas_plan(plan)` (paso 01 del
  pipeline, `list[Alerta]`), `calidad.observaciones_desde(plan, seguimiento,
  corte, politica_key=…)` (paso 06, filas de `observaciones_politica`, con los
  indicadores que no cruzan agrupados por política) y
  `calidad.hallazgos_app(seguimiento, base, parametros, plan)` (dicts de
  `as_finding()` para la app).
- `crear_hallazgo(..., severidad=)` fuerza la severidad de un hallazgo.
- `docs/CATALOGO_CALIDAD.md`: 81 reglas.

### Pruebas

- `tests/test_calidad_reglas.py`: un caso que activa y otro que no por cada
  regla y decisión (tolerancia, 125/250 %, anual que termina en junio,
  Educación 4.5.3, periodicidad del plan, No Vigentes, cruce, salidas).

## [0.28.0] — Catálogo único de reglas de calidad y motor `calidad.evaluar` (1-nov-2026)

No cambia cifras ni alertas: las reglas existentes se envuelven tal cual.

### Añadido

- **`extractor_pa.calidad`** (ADR-001, `docs/adr/ADR-001-catalogo-alertas.md`):
  - `CATALOGO_CALIDAD` / `REGLAS`: una `Regla` por chequeo, con código canónico
    estable (`PLAN_…`, `SEG_…`, `CARGA_…`, `CRUCE_…`, `EXT_…`), severidad, nivel
    del objeto, a qué se aplica, familia, acción sugerida y los tipos legados que
    sustituye (`regla_de_tipo`). Generado a `docs/CATALOGO_CALIDAD.md`
    (`scripts/gen_catalogo_calidad.py`).
  - `Hallazgo`, que extiende `HallazgoSeguimiento` (mismo `as_finding()`, gate de
    paridad intacto) con `regla`, `aplica_a`, objeto (`cod_objetivo`/`cod_ir`/
    `cod_ip`), `accion`, `afecta_avance`, `cortes`, `fuente`; y dos salidas más:
    `a_alerta()` (la `Alerta` del plan, ida y vuelta sin pérdida) y
    `a_observacion(politica_key=…)` (fila de `observaciones_politica` del tablero
    de sispp-gobierno, columnas `COLS_OBSERVACION`).
  - `ParametrosCalidad`: semáforo, tolerancias, corte, catálogos inyectados,
    No Vigentes, reglas activas/inactivas.
  - `evaluar(plan=…, seguimiento=…, base=…, corte=…, parametros=…)`: corre las
    reglas cuyos datos están disponibles y devuelve `list[Hallazgo]`; envuelve
    `validar_reglas`, `validar_archivo` / `validar_consistencia` y las alertas
    estructurales de `res.alertas`. Filtros `aplica_a`, `familias`, `codigos`.
- `validar_reglas(..., tolerancia_peso_pp=, tolerancia_meta_final=)` (opcionales;
  por defecto las de siempre). Constantes `TOLERANCIA_PESO_PP` y
  `TOLERANCIA_META_FINAL` en `validacion.py` (`EPSILON` se conserva).

### Pruebas

- `tests/test_calidad_catalogo.py`: mismas alertas que `validar_reglas` /
  `validar_archivo` / `validar_consistencia` (no regresión), cobertura del
  catálogo legado, severidades idénticas, filtros y columnas de las salidas.

## [0.27.0] — Producto terminado según su periodicidad y metas antes del inicio (OAP SDG, 31-oct-2026)

**Cambia cifras.** Aplica a la trayectoria ideal (TID), la meta acumulada (MA)
y los tres porcentajes (PAV, PHV, PAF) de `metricas_corte` para productos con
`fecha_fin` en el año del corte, con metas antes de su `fecha_inicio` o SUMA
sin filas de seguimiento de años anteriores.

### Cambiado

- **Fin efectivo según la periodicidad** (`fin_efectivo(fecha_fin,
  periodicidad)`, nueva y pública). El producto termina al cierre del periodo
  de reporte que contiene la fecha de fin: trimestral (y mensual, bimestral) →
  el trimestre de la fecha; semestral → Q2 o Q4; anual y plurianuales → Q4 del
  año de la fecha. Un anual que termina en junio espera al reporte de Q4: en
  Q2 no se le exige ni está terminado; en Q4 sí. Desde el fin efectivo la MA es
  la meta final (trayectoria 100 %), como en la 0.26.0 pero con el fin efectivo
  en lugar del trimestre de la fecha.
- **En el año final la meta del año se reparte hasta el fin efectivo.** Un
  trimestral con meta anual 100 (= MF) que termina el 30-jun: Q1 → MA 50,
  TID 50 % (la 0.26.0 daba 25 %); Q2 → MA 100, TID 100 %. Con meta 100 en 2025
  y 100 en 2026 (MF 200): Q1 2026 → 150 (75 %), Q2 → 200 (100 %). Un anual que
  termina en junio con las mismas metas: Q2 → 100 (50 %), Q4 → 200 (100 %). Un
  trimestral que termina en septiembre: 1/3, 2/3 y 3/3 de la meta del año.
- **La exigencia del año final también usa el fin efectivo**: después de él
  no se exige reporte (PAV y `avance_constante`). Un CONSTANTE trimestral que
  termina en junio y reportó en Q2 conserva ese reporte en Q3, Q4 y los años
  siguientes (la 0.26.0 lo dejaba en 0 en Q3). `avance_constante` recibe `fin`.
- **Se toman todas las metas del plan, también las anteriores a la fecha de
  inicio** (se revierte el filtro de la 0.26.0, commit `ee2c719`). Educación
  4.5.3 inicia en 2023 y el plan trae meta en 2022: esa meta vuelve a contar en
  la MA (SUMA) y como meta previa (CRECIENTE/DECRECIENTE). La exigencia sigue
  rigiéndose por la fecha de inicio: antes del año de inicio no se exige
  reporte, y el peso lo sigue decidiendo `sin_iniciar_al_corte`.
- **SUMA: las metas del plan de todos los años anteriores al corte cuentan**
  en `suma_metas_anteriores_suma`, aunque el indicador no tenga filas de
  seguimiento de esos años (antes solo contaban los años anteriores al último
  año con filas, y sin filas la MA era solo la del año: un SUMA trimestral que
  nunca reportó, con metas 10/10/10 y MF 30, quedaba a 2026 Q2 con MA 5 en vez
  de 25).

### Agregado

- **`metas_antes_de_inicio(metas_plan, fecha_inicio) -> list[int]`**: años con
  meta mayor que 0 anteriores al año de inicio. Para la alerta de calidad
  «meta programada antes de la fecha de inicio: probable error del plan de
  acción» de los consumidores (alertas-seguimientos).
- `metricas_corte` devuelve además `fin_efectivo` (`(año, trimestre)` o None)
  y `terminado`.

### Sin cambio (documentado en pruebas)

- **Nunca reportado y exigible queda en 0 %**: PAV, PHV y PAF en 0 (no vacíos),
  peso completo (`sin_iniciar` False) y trayectoria normal, en SUMA,
  CONSTANTE, CRECIENTE y DECRECIENTE, con filas vacías o sin ninguna fila.
  Si en el año aún no le toca reportar (anual a junio), el PAV sigue vacío.
- Las demás reglas de la 0.26.0.

Pruebas: `tests/test_reglas_terminado_metas_027.py`.

## [0.26.0] — Reglas de exigencia de reporte (OAP, 30-oct-2026)

**Cambia cifras.** Aplica a los tres porcentajes (PAV, PHV, PAF) y a la
trayectoria ideal (TID) de `metricas_corte`.

### Cambiado

- **Solo exigen reporte los años con meta.** Un año con meta vacía o 0 no
  exige reporte (`exige_reporte_en`); tampoco los años posteriores a la fecha
  de finalización ni al último año con meta. Las periodicidades plurianuales
  se tratan como anuales en los años con meta: Movilidad Cero 1.1.5 (Suma
  quinquenal, meta solo en 2025) queda con trayectoria 25 % en 2026 y no se le
  pide reporte ni en 2026 Q4. `trimestre_efectivo` recibe `exige`.
- **CONSTANTE sin reporte en el trimestre exigible vale 0**
  (`avance_constante`). Afro 4.1.12 (trimestral, 1 en 2025 Q4, nada en 2026)
  pasa de 100 % a 0 % a 2026 Q2; uno que reporta en Q1 y no en Q2 también vale
  0 en Q2. Si en el año aún no le toca reportar (anual a junio, año sin meta)
  vale lo de la última vigencia que sí exigía, con la misma regla (Afro 2.1.3,
  anual sin reporte en 2025 → 0 en 2025 Q4 y en 2026 Q2). Un CONSTANTE sin
  meta en el año toma el último año con meta y su reporte (Rrom 13.1.5 → 100 %).
- **PAV cuando le tocaba reportar y no lo hizo:** SUMA y CONSTANTE cuentan un
  reporte de 0; CRECIENTE/DECRECIENTE repiten el último valor (o la LB si nunca
  reportó). Antes el PAV quedaba vacío. Si en el año aún no le toca, sigue vacío.
- **Metas del plan para años sin fila de seguimiento.** `metas_plan` ya no es
  solo para SUMA: completa la meta del año de un indicador que nunca reportó
  (Afro 3.2.4, Creciente trimestral sin reportes: a 2026 Q2 MA = 0,0225 y TID
  12,9 %, prorrateada al trimestre exigible).
- **Producto terminado** (`fecha_fin`, nuevo parámetro de `metricas_corte`):
  desde el trimestre que contiene la fecha de fin la trayectoria es la meta
  final (100 %) y el avance queda en su último acumulado o reporte (Seguridad
  2.3.1 termina el 31-dic-2025: en 2025 Q4 ya tiene la meta final).
- **Metas anteriores a la fecha de inicio no cuentan** cuando llegan en
  `metas_plan` (Educación 4.5.3 inicia en 2023 y el plan trae meta en 2022;
  Vendedores 3.1.10 inicia en 2026 con meta en 2025).
- **Un año ausente entre metas conocidas no exige reporte**: si se conocen las
  metas del indicador, un año que no aparece es un año sin meta
  (Comunicación Comunitaria 1.1.3: metas en 2024 y 2026, ninguna en 2025). Sin
  ningún dato de metas, el año sigue exigiendo.

Las mismas reglas quedaron en el formato de seguimiento 3.4 de la OAP
(«Formato_de_Seguimiento_a_Indicadores_3.4-_2026_reglas_OAP.xlsx»): con 22
productos reales en 2025 Q4, 2026 Q2 y 2026 Q4, el formato y `metricas_corte`
dan lo mismo.

### Sin cambio (documentado en pruebas)

- Ponderación 0 mientras no llega su primer reporte exigible
  (`sin_iniciar_al_corte`): Seguridad 3.1.6, Ruralidad 3.1.8.
- Anual que nunca reportó, a junio: trayectoria de la vigencia anterior
  (Afro 3.1.48 → 30 %). Si un consumidor obtiene 40 %, el error está en cómo
  arma las filas o la meta del año, no aquí.
- CRECIENTE que baja: se deja lo reportado, el PAF puede ser negativo; el
  acotado a 0–100 % es de la agregación de cada aplicativo.
- Reporte antes de lo exigido: cuenta ese trimestre (Vendedores 1.1.12).

Pruebas: `tests/test_reglas_exigencia_2026.py`.

## [0.25.0] — Avisar los códigos mal escritos para corregirlos en la fuente

No cambia cifras: agrega funciones y no toca la extracción ni las reglas.

Desde la 0.24.0 «2..1..3», «2.2 10» o la marca BOM se leen bien, así que el
indicador ya no se pierde, pero el texto sigue mal escrito en el plan y en el
formato de seguimiento que se copia de él. Los aplicativos con un pin anterior
siguen perdiendo esos productos.

### Agregado

- **`utilidades.codigo_mal_escrito(texto, niveles)`**: el código tal como se
  escribió cuando `extraer_codigo` lo lee pero no está escrito «N.N.N»; None si
  está bien escrito o si no hay código. Señala el punto doble, el espacio en
  lugar de un punto o junto a él («1. 1. 11.», «1 .3.15»), el carácter
  invisible delante (se devuelve como «[carácter invisible]») y el prefijo
  P/R/O/OE. No señala el punto final ni el texto pegado al código, ni un
  carácter invisible en el nombre y no en el código. En S1-2026 aparece, por
  ejemplo, en Negra-Afro, Migrantes, Mujeres y Seguridad, y en los 15 códigos
  mal escritos de los formatos de seguimiento, que vienen escritos igual en el
  plan vigente. Lo usan el Validador de Plan de Acción y el Generador de
  Comentarios de alertas-seguimientos.
- **`seguimiento.niveles_predominantes` y `seguimiento.codigo_del_indicador`**:
  la regla con que el extractor de seguimiento relee un código corto («2.2 10»
  en un archivo de productos es el 2.2.10) pasa a ser pública, antes como
  `_niveles_predominantes` y `_codigo_indicador`. alertas-seguimientos la
  necesita para leer el «Panel de Control» del formato con los mismos códigos.

### Pruebas

- `tests/test_unidades.py`: los casos reales de S1-2026 y lo que no es un
  código mal escrito (punto final, texto pegado, número en el texto, carácter
  invisible en el nombre, texto sin código).
- `tests/test_contrato_consumidores.py`: los nombres nuevos y
  `lector_fichas.codigo_de_hoja_ficha`, que el validador del plan pasa a usar.

## [0.24.0] — Los productos con el código mal escrito ya no se pierden

### Corregido

- **`utilidades.py::extraer_codigo`** lee tres errores de captura que hacían
  omitir el indicador. Son los 4 productos que la alerta `codigo_no_reconocido`
  destapó en la 0.19.0 y que seguían sin llegar al listado de indicadores:
  - **punto doble**: «2..1..3 Instrumentos jurídicos…» → 2.1.3 (Negra-Afro);
  - **marca BOM** (`\ufeff`) o un espacio de ancho cero delante del código:
    «\ufeff4.2.1 Estrategia para la no estigmatización…» → 4.2.1 (Seguridad).
    `str.strip()` no los quita;
  - **espacio en lugar de un punto**, solo con `niveles>=3` y como respaldo de
    la lectura con puntos: «2.2 10 Estrategia pedagógica…» → 2.2.10
    (Negra-Afro), «3. 1 4. Parques…» → 3.1.4 (Migrantes) y, en sispp-SDP,
    «5 1.1 Fortalecimiento…» → 5.1.1 (Habitabilidad en Calle). Tiene que quedar
    al menos un punto y cada nivel leído así es un número de 1 a 3 cifras que
    no empieza en 0: «2 3 Algo», «1.1 2024 Plan…» y «1 1.000 personas» siguen
    sin código. Con `niveles=None` o `2` no cambia nada («2.2 10…» sigue
    siendo 2.2).
- **El seguimiento lee esos mismos códigos** (`seguimiento/extractor.py`). La
  hoja no dice si la fila es de producto o de resultado, así que un código con
  menos niveles que la mayoría del archivo se relee con esos niveles: en el
  seguimiento de Negra-Afro «2.2 10…» llegaba como el 2.2 y en el de Migrantes
  «3. 1 4.» como el 3.1, y ninguno cruzaba con su producto del plan. El
  cualitativo usa los mismos niveles, para que el código empate.

En los 98 planes de sispp-gobierno y sispp-SDP solo aparecen esos productos
(Negra-Afro 2.1.3 y 2.2.10, Seguridad 4.2.1, Migrantes 3.1.4, en los dos
aplicativos, y Habitabilidad en Calle 5.1.1 en sispp-SDP) y ya no queda ningún
`codigo_no_reconocido`; ningún otro IR, IP ni objetivo cambia. En los 106
seguimientos de sispp-gobierno, sispp-SDP y alertas-seguimientos solo cambian
los códigos 2.2.10 de Negra-Afro y 3.1.4 de Migrantes. Golden: cambian
`plan_negra_afro`, `plan_seguridad`, `plan_migrantes`, `seg_afro` y
`seg_migrantes`, y nada más.

En sispp-gobierno (corrida completa de los pasos 1–6) los 4 productos llegan a
`dim_indicadores`, a las metas y al avance. Los avances de esas tres políticas
cambian porque su ponderación ahora está completa (Seguridad Q4-2025: 37,0 % →
38,4 % del total), y desaparecen sus alertas «reportado sin plan», de
ponderación y la de la cadena resultado-productos del 4.2 de Seguridad.

### Pruebas

- `tests/test_unidades.py`: los casos reales y el espacio de ancho cero; que el
  espacio por punto es solo respaldo (no cambia «1.1.1 2 estrategias», ni lee
  años, números con cero adelante o números sueltos sin punto como nivel, ni
  actúa sin niveles o con 2); y que el seguimiento relee el código corto solo
  en un archivo de productos.
- `tests/test_smoke.py::test_codigos_con_prefijo_y_no_reconocidos`: «2..1..1»
  era su ejemplo de código no reconocible y ahora se lee; el ejemplo pasa a ser
  un producto con solo dos niveles («2.1 …») y se agregan filas con punto
  doble, BOM y espacio por punto, que se extraen con su IR.
- Golden regenerados de las cinco políticas que cambian.

## [0.23.1] — Listado 1.0.2: grafías de los planes de sispp-gobierno y sispp-SDP

No cambia cifras. Agrega grafías que aparecieron en los planes de acción
vigentes de sispp-gobierno (oct-2026) y que hasta la 1.0.1 el aplicativo solo
resolvía por parecido (su fuzzy de respaldo). Ningún nombre oficial, sector ni
sigla cambia; `integridad` sigue en `[]`.

### Cambiado

- **`data/entidades_distrito.json` pasa a la versión 1.0.2** (2026-10-20).
  Erratas nuevas (se agrupan, pero el Validador debe avisar): «Secretaría
  Distrittal de Gobierno» (SDG; pa negra-afro), «Instituto Distrital de la
  Participacón y Acción Comunal» (IDPAC; pa LEO), «TRANSMILENO S.A»
  (TRANSMILENIO; pa negra-afro), «Secretaría de Cultura Recreación y Deportes»
  (SCRD; pa LEO, LGBTI y DRAFE, también con «Recreaciòn» y «deportes» en
  minúscula), «Secretaría Distrital de Integración - SDIS» (SDIS; pa acción
  comunal), «Region Administrativa de Planeación Especial» (RAP-E; pa
  servicios públicos) y «Secretaría Distrital de Hábitat y Territorio» (SDHT;
  pa servicios públicos: no es un nombre de la Secretaría). Alias nuevos (se
  reconocen sin avisar): «Secretaría del Hábitat» (SDHT; pa servicios
  públicos), «Empresa Metro» (EMB; pa negra-afro) y «Secretaría
  Distrital de Seguridad y Convivencia» (SDSCJ; pa LEO); en los sectores,
  «Desarrollo Económico y Turismo» (pa LEO), «Integración» (pa acción comunal)
  y «Sector Planeación» (pa LGBTI). Todas vienen de columnas de corresponsable.
- De los planes de sispp-SDP: erratas «Unidad Administrativa de Servicios
  Públicos» (UAESP; pa habitabilidad en calle), «Instituto Distrital de
  Recreación y Deportes» (IDRD; pa familias y habitabilidad en calle) y, en los
  sectores, «Desarrollo Econimico Industria y Turismo» (pa adultez); alias
  «Sector Desarrollo Económico» (pa habitabilidad en calle). «Secretaría
  Distrital del Hábitat (SDH)» (pa adultez) no se agrega: la 1.0.1 la retiró
  porque «SDH» es la sigla de Hacienda.
- **Una sola regla para «Deportes».** «Deportes» por «Deporte» es una errata
  en todas sus grafías, también en las que la 1.0.1 tenía como alias: el
  sector «Cultura, Recreación y Deportes», «Secretaría Distrital de Cultura,
  Recreación y Deportes» (SCRD) e «Instituto Distrital de Recreación y
  Deportes - IDRD» (IDRD). Siguen resolviendo a la misma entidad o sector; lo
  que cambia es que el Validador avisa.

### Pruebas

- `tests/test_catalogo_entidades.py`: versión 1.0.2; cada errata nueva
  resuelve a su entidad y se clasifica como «errata»; cada alias nuevo, como
  «alias» (los de sector no resuelven como entidad); la errata con acento
  grave («Recreaciòn») da la misma clave; «Secretaría Distrital del Hábitat
  (SDH)» sigue sin resolver; ninguna grafía con «Deportes» queda como alias.

## [0.23.0] — El listado oficial de entidades y sectores vive en la librería

No cambia cifras. Cambia qué sectores y entidades se consideran oficiales (regla
V4) y cómo se sugiere la grafía correcta.

### Añadido

- **`extractor_pa/data/entidades_distrito.json`**, el listado: 18 sectores y
  67 entidades del Distrito con sigla, etiqueta («Nombre, SIGLA»), sector, tipo
  (distrital, nacional, regional, categoría genérica), estado (`activa`), alias
  y erratas. Lo consolidó alertas-seguimientos a partir de los ocho catálogos
  que tenían los aplicativos (versión 1.0.0, 2026-10-14) y se publica en la
  versión **1.0.1** (2026-10-19). Es la **fuente única** de sectores y
  entidades de la librería: viaja dentro del paquete (`package-data`) y cambia
  solo con versión.
- **Listado 1.0.1: las erratas van aparte de los alias.** Un alias es otra
  forma legítima de escribir el mismo nombre (nombre corto, nombre anterior,
  sigla con variantes, texto del desplegable sin espacios) y se reconoce sin
  avisar; una errata es una grafía mal escrita que apareció en formatos reales:
  se reconoce para agrupar bien, pero el Validador debe avisar para que la
  entidad corrija su formato. Pasan de `alias` a `erratas`: en los sectores,
  «Cultura, Recrecación y Deporte», «Desarrollo Econimico», «Secretaría,
  Convivencia y Justicia» y «Entidades No Distrtitales»; en las entidades,
  «Instituto Disitrital de Gestión de Riesgos y Cambio Climático IDIGER»
  (IDIGER), «Instituto Disitrital de Protección y Bienestar Animal» (IDPYBA),
  «Corporación para el Desarollo y la productividad Bogotá Región Invest In
  Bogotá» (Invest in Bogotá), «Agencia Distrital para la Eduacción Superior,
  la Ciencia y la Tecnología» (ATENEA), «Secretaría de Educación del
  Distrital» y «Secretaría de Educación del Distrito (SDE)» (SED), «Insituto
  Distrital de la Participación y Acción Comunal - IDPAC» (IDPAC), «Secretaría
  Disrital de Gobierno» (SDG), «Unidad Administrativa Especial de Serecios
  Publicos - UAESP» (UAESP), «Secretaria Distrial de Integración Social» (SDIS)
  y «Entidades No Distrtitales» (entidad genérica). Correcciones del dato:
  alias «Secretaría de Movilidad» (SDM) y «Secretaría de Ambiente» (SDA); se
  retiran los alias que, normalizados, repetían el nombre, la etiqueta o la
  sigla de su propia entidad (SCRD, Invest in Bogotá ×2, Alcaldías Locales,
  Renobo, FONCEP, Transmilenio ×2, IDCBIS, SDSCJ y ATENEA) y «Cultura
  Recreación y Deporte», que repetía el nombre del sector sin la coma;
  «Nacional-ICBF» deja de ser alias del sector «Entidades no distritales» (es
  una grafía de la entidad ICBF, no un sector); y se retira «Secretaría
  Distrital del Hábitat (SDH)» de la SDHT, porque «SDH» es la sigla de Hacienda
  y una búsqueda por sigla la confundiría. Decidido el 2026-10-19: el sector 16
  se llama «Entes de Control»; «Órganos de Control», el nombre que trae la hoja
  «Listas» del formato de la SDP, queda como alias.
- **`extractor_pa/catalogo_entidades.py`**: `cargar(ruta=None) -> Listado`
  (caché por ruta, mtime y tamaño; `huella` = sha256 del JSON canónico);
  `Sector`, `Entidad` (los dos con `alias` y `erratas`) y `Listado` (con
  `entidad()`, `sector()` y `sector_de()`); `normalizar` (la regla única: sin
  tildes, minúsculas, sin puntuación, espacios colapsados) y `clave_compacta`
  (sin espacios, para los desplegables tipo «IntegraciónSocial»);
  `canonizar_entidad` / `canonizar_sector` (exacta normalizada contra etiqueta,
  nombre, sigla y alias, después contra las erratas; si no, por clave compacta;
  **sin coincidencia difusa**: lo desconocido devuelve `None`);
  `clasificar_entidad` / `clasificar_sector`, que devuelven `(clase, objeto)`:
  `"oficial"` (nombre, etiqueta o sigla), `"alias"` (un alias, o la clave
  compacta de un nombre oficial o de un alias), `"errata"` (una errata) o
  `(None, None)` si no coincide —lo que necesita el Validador para avisar y no
  solo agrupar—; `sector_de`; `entidad_sector_norm()` (el mapa que se inyecta a
  `validacion_seg.validar_consistencia`; incluye las erratas);
  `sectores_oficiales()` y `entidades_oficiales()`; `integridad(listado)`
  (nombres y alias repetidos, sector inexistente, sigla repetida, grafía
  compartida con un sector ajeno, `nombre_normalizado` desactualizado, alias que
  repite el nombre, la etiqueta o la sigla de su propia entidad, errata que
  repite un nombre oficial o un alias —propio o ajeno— y errata en dos entidades
  o dos sectores). `construir` acepta un JSON 1.0.0, sin `erratas`. La variable
  de entorno `EXTRACTOR_PA_LISTADO` apunta a otro JSON como camino de urgencia.
  `extractor_pa` exporta `catalogo_entidades`, `cargar_listado`,
  `canonizar_entidad`, `canonizar_sector`, `clasificar_entidad`,
  `clasificar_sector`, `sector_de`, `entidad_sector_norm`, `normalizar`,
  `Listado`, `Entidad` y `Sector`.
- `scripts/gen_entidad_sector.py` regenera el derivado `data/entidad_sector.json`.

### Cambiado

- **`catalogo_oficial.py` ya no tiene listas escritas en código.**
  `SECTORES_OFICIALES` (de 16 a 18: se suman «Concejo de Bogotá» y «Entidades
  no distritales»; «Entes de Control» se mantiene) y `ENTIDADES_OFICIALES`
  (nombre, etiqueta y sigla de cada entidad del listado) se calculan al importar
  desde el JSON. `CatalogoOficial`, `CATALOGO_OFICIAL_DEFECTO`,
  `sugerencias_normalizacion`, `aplicar_normalizacion`, `norm_entidad`,
  `ENTIDAD_SECTOR` y `sector_oficial_de` siguen existiendo con la misma firma.
  La membresía (`es_sector_oficial` / `es_entidad_oficial`) ignora ahora
  también la puntuación, y las sugerencias salen de equivalencias conocidas:
  acentos y caso, clave compacta y alias o erratas del listado («Secretaría de
  Integración Social» y «Secretaria Distrial de Integración Social» →
  «Secretaría Distrital de Integración Social»).
- `norm_entidad` es la regla única `catalogo_entidades.normalizar`; produce lo
  mismo que antes.
- `data/entidad_sector.json` pasa a ser un **derivado** del listado
  ({etiqueta: sector}; de 25 a 67 entidades). La librería ya no lo lee; se
  conserva porque los `.spec` de PyInstaller de sispp-gobierno y sispp-SDP lo
  nombran por ruta. Una prueba lo mantiene sincronizado.
- Si el JSON del listado no está (un ejecutable congelado que no lo empaquetó),
  `import extractor_pa` falla con un mensaje que dice qué incluir, en vez de
  validar en silencio contra una lista vacía.

### Retirado

- La **normalización difusa** con `rapidfuzz` y el extra `fuzzy` de
  `pyproject.toml`: `pip install extractor-pa[fuzzy]` ya no hace falta y `dev`
  ya no lo instala. `CatalogoOficial(umbral_fuzzy=…)` se acepta y se ignora.
  Nada se corrige por parecido: si una grafía debe reconocerse, se agrega al
  listado en la versión siguiente, como alias si es legítima o como errata si
  está mal escrita. «Secretaría de Movilidad» se sigue sugiriendo porque el
  listado 1.0.1 la trae como alias de la SDM, no porque se parezca.

### Cómo migrar

- Los consumidores que importaban `SECTORES_OFICIALES`, `ENTIDADES_OFICIALES`,
  `CatalogoOficial` o `norm_entidad` siguen funcionando sin cambios.
- Para reconocer variantes de grafía, `canonizar_entidad(texto)` y
  `canonizar_sector(texto)` (devuelven la `Entidad` o el `Sector`, o `None`) y
  `sector_de(texto)`; para la regla ADVERTENCIA_SECTOR_ENTIDAD,
  `validar_consistencia(base, nuevo, entidad_sector=entidad_sector_norm())`.
- Para avisar de una grafía mal escrita sin dejar de agruparla,
  `clasificar_entidad(texto)` / `clasificar_sector(texto)`: `("errata", e)`
  pide corregir el formato; `("oficial", e)` y `("alias", e)` no.
- Una grafía nueva no se arregla editando el JSON en el aplicativo: allí se
  administra como equivalencia propia y se propone, como alias o como errata,
  para la versión siguiente del listado (README, «Listado oficial de entidades
  y sectores»).
- PyInstaller: empaquetar `extractor_pa/data/entidades_distrito.json` (o toda
  la carpeta `extractor_pa/data/`).

### Pruebas

- `tests/test_catalogo_entidades.py` (nuevo): integridad del JSON publicado,
  versión 1.0.1 (sin fijar el número de sectores y entidades), huella estable
  entre cargas y sensible a un alias (no al formato), caché que recoge el
  archivo cambiado, normalización y clave compacta, canonización de ICBF
  («ICBF», «Nacional-ICBF», «Instituto Colombiano de Bienestar Familiar
  ICBF»), de Invest in Bogotá y de los sectores pegados («IntegraciónSocial»,
  «Gestiónpública»), coincidencia exacta y ausencia de difusa, entidades
  inactivas, `EXTRACTOR_PA_LISTADO`, errores claros, `entidad_sector_norm`,
  `sectores_oficiales` / `entidades_oficiales` e `integridad` con cada tipo de
  problema. Alias y erratas: cada grafía movida a `erratas` sigue resolviendo
  a su sector o entidad y `clasificar_*` la devuelve como «errata»; toda
  grafía del JSON se clasifica con su dueño y su clase; «Secretaría de
  Movilidad» → SDM como «alias», «SDM» → «oficial», «IntegraciónSocial» →
  «alias»; «SDH» → Hacienda y no Hábitat; «Nacional-ICBF» → entidad ICBF y
  como sector `None`; ningún alias repite una grafía oficial de su dueño; un
  JSON 1.0.0 sin `erratas` carga igual; e `integridad` denuncia el alias que
  repite el nombre oficial, la errata que repite un nombre o un alias (propio
  o ajeno) y la errata duplicada.
- `tests/test_catalogo_oficial.py`: `test_sugerencia_fuzzy` pasa a
  `test_sugerencias_deterministas` (su aserción «Secretaria de Movilidad» → SDM
  dependía de rapidfuzz; ahora se sugiere porque el listado 1.0.1 la trae como
  alias, una errata del listado también se corrige y un parecido, «Secretaria
  de Mobilidad», no) y se añaden las listas desde el JSON, V4 con sugerencia
  sin fuzzy, un catálogo propio sin los alias del listado, la errata que no es
  oficial y el derivado `entidad_sector.json` sincronizado.

## [0.22.0] — Fechas escritas como texto día/mes/año

### Corregido

- **Una fecha escrita como texto «01/01/2024» ya no queda sin fecha**
  (`seguimiento/extractor.py::_fecha`, `seguimiento/metricas.py::periodo_de_fecha`).
  La capa de seguimiento solo leía el serial de Excel, el año suelto y el texto
  «AAAA-MM-DD»; un texto día/mes/año se guardaba tal cual y el aplicativo
  trataba el indicador como si no tuviera fecha de inicio: no sabía si ya había
  iniciado ni le ponía semáforo (Educación 3.1.5, S1-2026). Ahora `_fecha` lo
  convierte a ISO al leer el archivo y `periodo_de_fecha` también lo reconoce
  si ya está guardado como texto. Día primero, como lo muestra Excel en
  español; si así la fecha no existe, mes primero (US). También se leen «-» y
  «.» como separadores y «AAAA/MM/DD», que antes caía siempre en el primer
  trimestre.
- **Una sola lectura de fechas** (`utilidades.fecha_de_valor`): la usan el plan
  (`validacion._parse_fecha`, que ya leía día/mes/año) y el seguimiento. Se
  reexporta desde `seguimiento.metricas` para los aplicativos.
- `_fecha` devuelve la fecha ISO también cuando la celda llega como `datetime`
  (antes quedaba el objeto tal cual).

## [0.21.0] — Lo que apareció al cruzar las actas de revisión de S1-2026 con el motor

Numerada después de la 0.20.0 (fichas, PR #12). Los cuatro casos salieron de
comparar las 45 actas de revisión de S1-2026 con las alertas que el motor saca
de los mismos archivos; cada uno tiene su prueba en
`tests/test_seguimiento_corpus_s1_2026.py`.

### Corregido

- **Un año escrito suelto en una columna de fecha ya no queda en 1905**
  (`seguimiento/extractor.py::_fecha`). «2024» en *Fecha de inicio* o *Fecha de
  finalización* se leía como el serial de Excel 2024, el 16 de julio de 1905. En
  los formatos enviados de S1-2026 eran **244 fechas**, y disparaban alertas de
  fechas incoherentes («el indicador inicia en 1905…»). Un entero entre 1900 y
  2100 es ahora un año: «2024-01-01», como ya lo leían
  `validacion._parse_fecha` (plan) y `metricas.periodo_de_fecha`.
- **Una celda con error de fórmula se nombra como en Excel**
  (`seguimiento/loader.py`). pyxlsb entrega un `#REF!` como el texto `'0x17'`;
  ahora sale `'#REF!'` —lo mismo que entrega openpyxl en un `.xlsx`— y
  `ERROR_NO_NUMERICO` dice «La celda de 2026 Q3 tiene un error de fórmula de
  Excel (#REF!): corregir la fórmula o dejar la celda vacía» en vez de «el valor
  '0x17' no es numérico» (Salud Mental, S1-2026).
- **`ADVERTENCIA_ACUM_META_FIN` y `ADVERTENCIA_ACUM_META_VIG` toleran el ruido
  de punto flotante** (`seguimiento/validacion_seg.py::_supera`). Un acumulado
  de 0.1 + 0.2 = 0.30000000000000004 «superaba» una meta final de 0.3
  (Seguridad + Paz 4.3.9). Se compara con una tolerancia relativa de 1e-9: un
  exceso de verdad sigue alertando.

### Añadido

- **Formatos sin los bloques de porcentaje** (`seguimiento/resolutor.py`). Solo
  *Avance y seguimiento* y *Metas programadas* son anclas obligatorias. Un
  archivo sin los tres bloques de % —el formato propio con que Movilidad Cero
  envió S1-2026— se rechazaba entero con `anclas_no_encontradas`; ahora se leen
  avances, acumulados y metas, los porcentajes (y la meta acumulada, que se
  ubica desde ellos) quedan vacíos y sale la alerta nueva
  `anclas_porcentaje_ausentes` (ADVERTENCIA). Los aplicativos calculan esos
  porcentajes por su cuenta. Comparado con la versión 3.1 que transcribió el
  SDP, coinciden metas, meta final y los trimestres reportados.

**Cambia cifras**: menos alertas de fechas y de meta final superada en los
archivos afectados, y archivos que antes no daban indicadores.

## [0.20.0] — La unidad de medida de la ficha es la de la casilla marcada; se leen las fichas «F IR#…»

No cambia ninguna cifra (metas, avances, porcentajes). Cambia la **unidad de
medida** y los demás datos de ficha que reciben los aplicativos.

### Corregido

- **`lector_fichas.py::_leer_unidad`** devolvía la unidad equivocada cuando la
  opción marcada no estaba en la primera columna de la cuadrícula. El bloque
  «Unidad de medida» del formato trae tres opciones por fila (columnas 3, 5 y
  8), cada una con su casilla a la derecha (4, 6 y 9). La función buscaba la
  «x» solo en las columnas 1 a 6 y devolvía primero la etiqueta de la columna
  3, así que:
  - con **«Porcentaje»** marcado (casilla en la columna 6) entregaba
    **«Personas»**: 694 fichas del corpus;
  - con **«Tasa»** o **«Unidad productiva rural»** marcados (casilla en la
    columna 9) no veía la marca y entregaba `None`: 15 y 8 fichas.

  Ahora la unidad es la opción **pegada a la casilla marcada**: la celda con
  texto más cercana a la izquierda de la «x» en su fila (y, si no hay ninguna,
  la más cercana a la derecha), buscando la marca en las columnas 2 a 12. Una
  marca en «otro» sigue remitiendo a lo escrito en «¿Cuál?», y sin ninguna
  marca se toma esa respuesta, como antes.

  Comparación sobre las 3.744 fichas de los 47 planes del corpus: la unidad
  cambia en **720 fichas de 39 planes** (Seguridad 72, Negra-Afro 55, Mujer 52,
  Rrom 43, Derechos Humanos 41, Juventud 40, ASP 39, LGBTI 31, Indígena 31…) y
  no cambia en 7 (Biodiversidad, Comunicación Comunitaria, Espacio Público,
  LEO, Pobreza, Servicio a la Ciudadanía, Talento Humano). En 717 de las 720 la
  casilla marcada está exactamente a la derecha de la unidad que ahora se
  entrega. Las 3 restantes son fichas ambiguas, con dos señales a la vez:
  - Cultos «P.2.2.2»: marcas en «Personas» y en «otro» → «Personas» (antes
    «Porcentaje»).
  - Educación «IP #1.3.1»: marca en «Unidad productiva rural» y además un texto
    en «¿Cuál?» → manda la marca (antes, el texto).
  - Ruralidad «IP#2.2.5»: marcas en «Unidad productiva rural» y en «Personas» →
    la primera en orden de lectura (antes «Personas»).

- **`lector_fichas.py::codigo_de_hoja_ficha`** no reconocía las hojas de ficha
  del plan de **Juventud**, que abrevia «Ficha» como «F»: «F IR#1.1.»,
  «F IP#1.1.1.». La expresión se ancla al inicio del nombre y solo admitía la
  palabra completa, así que el plan entero quedaba sin fichas: 0 de 136, con
  135 avisos de «sin ficha técnica» en los aplicativos. Ahora se leen las 136.
  La «F» abreviada exige un espacio después («Formato 2024», «Fuentes 1.2» o
  «F1.2» siguen sin ser fichas). En los otros 46 planes del corpus las hojas
  reconocidas son exactamente las mismas (3.608).

  sispp-sdis tenía un lector de respaldo para este plan
  (`etl_maestro._fichas_de_respaldo`). Con esta versión la librería entrega para
  Juventud las mismas unidades que ese respaldo (Personas 52, Porcentaje 42,
  Número 17, Tasa 11), de modo que puede retirarse al subir el pin. Diferencia
  que queda: `dias_rezago` llega como entero, como en todos los demás planes
  («10 días» → 10, «1 mes» → 1), donde el respaldo guardaba el texto.

### Pruebas

- `tests/test_unidades.py`: nombres de hoja con «F» abreviada; lectura de fichas
  de un libro con esos nombres; y la cuadrícula de unidades con la marca en cada
  una de las tres columnas, en «otro», una celda más allá de «otro», sin marca
  y con dos marcas.
- Los golden no cambian: la huella no incluye los datos de ficha. La comparación
  de arriba se hizo aparte, ficha por ficha, contra la 0.19.0.

## [0.19.0] — Los códigos con prefijo de tipo («P1.1.1», «R1.1», «OE1.») ya no se pierden

### Corregido

- **`utilidades.py::extraer_codigo`** tolera un prefijo de tipo delante del
  código: `P` (producto), `R` (resultado), `O` u `OE` (objetivo), en mayúscula o
  minúscula y con o sin un espacio o punto en medio («P1.1.1Acciones…»,
  «r 1.1», «P.1.1.1», «OE1. Promover…»). La regex se anclaba en el primer
  dígito, así que esos códigos daban None:
  - **Trata** (Decreto 193 de 2022): `estrategias/nuevo.py` descartaba sin
    rastro 27 de sus 53 productos. Pasa de 26 a 53 IP, y su seguimiento cruza
    con el plan en 28 de 28 indicadores (antes 1).
  - **Trabajo Decente**: sus objetivos «OE1.»–«OE4.» quedaban sin código, sin
    entidad `Objetivo` y con sus 8 IR y 47 IP colgando de ninguno (las reglas
    V0/V1 los agrupaban en `SIN_OBJ`). Ahora tiene sus 4 objetivos y cada IR e
    IP sabe a cuál pertenece. Sus IR e IP no cambian.

  En el resto del corpus (45 planes y 51 seguimientos) no cambia ningún IR, IP
  ni objetivo. La lista es cerrada: «Plan 2024…», «Producto 3», «PR1.1» u
  «OEA1.» siguen sin código. Como el seguimiento usa la misma función, también
  reconoce «P1.1.1» en las hojas cuantitativa y cualitativa. Cubre todo lo que
  hacía el parche `dashboard_pp/parche_extractor.py` de sispp-gobierno, que
  puede retirarse cuando ese repo use esta versión.

### Agregado

- **Alerta `codigo_no_reconocido`** (ADVERTENCIA, capa extracción): la celda de
  resultado o de producto trae texto pero no un código reconocible (IR = N.N,
  IP = N.N.N). Dice la fila, el texto y qué se perdió: la fila descartada por el
  prefiltro, el IP omitido o el IR que no se creó. El resultado se avisa una vez
  por texto, aunque el forward-fill lo repita en varias filas. Las celdas sin
  letras ni dígitos (un «.» de relleno) no avisan. En el corpus destapa 4
  productos que hoy se pierden en silencio por códigos mal escritos:
  Negra-Afro «2..1..3» y «2.2 10», Seguridad «4.2.1» precedido de un BOM
  (`\ufeff`) y Migrantes «3. 1 4.».
- **`lector_filas.prefiltrar_filas(..., descartadas=None)`** — si se le pasa una
  lista, recibe las filas descartadas que sí traían texto en resultado o
  producto. Sin ella se comporta igual que antes.
- **`utilidades.tiene_contenido(valor)`** — True si la celda trae al menos una
  letra o un dígito.

### Cambiado

- `docs/CATALOGO_ALERTAS.md` regenerado: incluye `codigo_no_reconocido` y los 4
  tipos de seguimiento que ya estaban en el catálogo y faltaban en el documento.
- Golden de Trata, Negra-Afro, Seguridad y Migrantes actualizados: son los
  únicos 4 de 100 que cambian, con exactamente lo descrito arriba. El de Trabajo
  Decente no cambia porque la huella no incluye los objetivos.

### Corregido — el peso del objetivo sale de su fila vigente

- **`validacion.py::_ponderacion`** (V0/V1) y la entidad **`Objetivo`**
  (`estrategias/nuevo.py`) tomaban el peso del objetivo de su primera fila. Si
  esa fila es la versión histórica No Vigente con peso 0, ese 0 tapaba el peso
  de los IR vigentes. Ahora las dos usan **`utilidades.elegir_peso_objetivo`**:
  el peso de la primera fila vigente (Vigente y peso del IR > 0, la misma que
  asciende el normalizador: `utilidades.es_fila_vigente`) y, si ninguna lo trae,
  el primero numérico, como antes. La entidad y V0/V1 dan el mismo peso en todos
  los objetivos del corpus.
  - **Trabajo Decente** OE2 (IR 2.1 No Vigente con 0; 2.2–2.4 vigentes con
    48,48 %): desaparecen los ERROR «Los 4 objetivo(s) suman 51.51%» y «Pesos
    de IRs del OBJ '2' suman 48.48% pero el peso del objetivo es 0.00%». Salían
    desde que «OE1.» se reconoce (arriba) y sus IR dejaron de ir a `SIN_OBJ`.
  - **Trata** OE1–OE3 (cada uno abre con un IR No Vigente con 0): desaparecen
    sus 4 ERROR de V0/V1 («Los 3 objetivo(s) suman 0.00%»); los objetivos pesan
    40, 30 y 30 %.
  - La entidad `Objetivo` de Espacio Público (3), Seguridad Alimentaria (3),
    Discapacidad (4) y Seguridad (4) tenía `peso_pct=None` porque la primera
    fila del objetivo venía sin peso (celdas combinadas descuadradas o un IR No
    Vigente vacío). Ahora tiene 0.33, 0.35, 0.1 y 0.25: el peso que ya usaba V0.

  En los otros 41 de los 47 planes no cambia nada, y en ninguno aparece una
  alerta. Donde el peso solo está en la fila No Vigente (Espacio Público OE2:
  0.34 en una celda combinada que abarca todo el objetivo) se sigue usando.
  `IndicadorResultado.peso_objetivo_pct` no cambia: sigue siendo el de la fila
  de cada IR. Los golden no cambian (la huella no incluye reglas ni objetivos).

  En otros 88 planes únicos (por hash) de las carpetas hermanas (copias,
  versiones anteriores y plantilla 2021–2025) cambian 9: copias y versiones
  anteriores de Trata, Discapacidad y Espacio Público, igual que arriba, y Mujer
  v5-2025. Esa plantilla vieja ya se leía mal (196 «objetivos», con el texto del
  objetivo en la columna del peso): su `peso_pct` pasa de ese texto a None,
  porque un peso que no es numérico no cuenta. Sus alertas no cambian.

### Corregido — un peso escrito como «2.86%» ya no cambia la escala de todo el plan

- **`validacion.py::_ponderacion`** (V0/V1/V2) — el factor de escala era uno
  para todo el plan: ×100 si todos los pesos eran ≤ 1 (decimales), ×1 si no.
  Como `a_float("2.86%")` da 2.86, un solo peso escrito como texto con «%» en un
  plan decimal pasaba el plan entero a ×1, y los demás pesos (0.0377,
  0.1418…) se leían como 0.04 % y 0.14 %. Al revés, un «0,5%» da 0.5 ≤ 1 y se
  multiplicaba por 100: medio punto se leía como el 50 %.

  Ahora las sumas se hacen en puntos porcentuales y cada peso se lleva a puntos
  por su cuenta (`_leer_peso` → `(número, trae_pct)`): el texto con «%» va tal
  cual, porque no es ambiguo, y los números sueltos se multiplican por el factor
  del plan, que `_factor` decide mirando **solo los números sueltos**. El peso
  del objetivo se sigue eligiendo de su fila vigente (arriba) y luego se lee
  igual que los demás. Los planes que escriben todos sus pesos como «%» o como
  números > 1 (Ruralidad, el único de escala porcentaje del corpus, con 43 de
  sus pesos de IP ≤ 1) dan lo mismo que antes. Las alertas no cambian de tipo,
  de nivel ni de redacción.
  - **Juventud** v9-26: desaparece el ERROR falso «Los 7 objetivo(s) suman
    1.00%»: suman 100.00 %. El V1 del objetivo 7 se mantiene, porque el
    descuadre es real, pero ahora con cifras reales: «suman 17.04% pero el peso
    del objetivo es 14.18%» (antes «3.00% … 0.14%»). Los IR 7.1 a 7.4 suman
    exactamente 14.18; el 7.5, el único peso escrito como texto («2.86%»), se
    agregó sin rebajar el objetivo, y todos los IR suman 102.86 %. Además, con
    el factor ×1 el V2 no podía dispararse en este plan, porque toda diferencia
    era menor que 0,5 «puntos». Ahora revisa de verdad sus 37 IR, y todos
    cuadran.
  - **Seguridad Alimentaria** v7-26: desaparece el ERROR falso «Pesos de IPs
    del IR '2.2' suman 101.00% pero el peso del IR es 2.00%». Los IP 2.2.2 y
    2.2.3 traen «0,5%» como texto; 1 + 0,5 + 0,5 = 2.

  Comparado antes/después con `incluir_reglas_negocio=True` sobre los 47 planes
  de `sispp-gobierno/01_planes_accion`, con el arreglo del peso del objetivo ya
  aplicado: solo cambian esas dos políticas, con exactamente lo descrito.
  `ponderacion_objetivos` pasa de 1 a 0 (el de Juventud era el último del
  corpus) y `ponderacion_ip` de 40 a 39; `ponderacion_ir` se queda en 1 (el de
  Juventud, ahora con cifras reales), y `ponderacion_faltante`,
  `vigencia_ponderacion` y el resto de las alertas no se mueven. En los 63
  archivos únicos de `alertas-seguimientos/Repositorio_Documentos_Politicas`
  (7 en formato antiguo) cambian solo las copias de esos dos planes.

  Ningún aplicativo hermano llama a `validar_reglas`: el cambio se ve en el CLI,
  en `tablero` y en los scripts de este repo. `validador_plan_accion`
  (`reglas_ponderacion.py::_detectar_factor`) tiene su propia copia de la regla
  vieja y el mismo error.

  Descartado durante el arreglo:
  - **Dividir entre 100 en `a_float`**: lo usan también las metas, la línea
    base y las reglas V14 y V17, y su convención («74.97%» → 74.97, en puntos)
    es la misma de `leer_celda_escala`. Además, una celda sola no sabe en qué
    escala está el plan: en Ruralidad un «14.7%» debe seguir siendo 14.7.
  - **Normalizar en `leer_celda_escala` o en `estrategias/nuevo.py`**: los
    pesos se leen como valores (`leer_filas`), no como celdas, y `peso_pct`
    sale crudo del modelo a propósito. Los consumidores lo leen así con sus
    propios parsers, y la estrategia antigua necesitaría el mismo arreglo. La
    escala de un número suelto solo se puede decidir con el plan entero, y eso
    pasa únicamente en `validacion`, que es donde se suma.
  - **Decidir la escala por mayoría**: rompería Ruralidad.

  Queda igual que antes un número suelto en la escala equivocada (2.86
  tecleado como número en un plan decimal): sin el formato de la celda es
  ambiguo. No hay ninguno en el corpus.

  Pruebas: 7 casos de V0/V1/V2 en `test_b2_jerarquia.py`. Fallan sin este
  arreglo los de Juventud, Seguridad Alimentaria, un plan decimal con un «%» y
  un descuadre en tres escalas. Los de todo «%» y escala porcentaje (Ruralidad)
  son guardas que pasan antes y después. Uno combina los dos arreglos (el peso
  vigente del objetivo viene como «50%») y falla con cualquiera de los dos
  solo. En `test_unidades.py`, `_leer_peso` y `_factor`. Los golden no cambian:
  la huella se extrae sin `incluir_reglas_negocio` y no incluye V0–V18.

### Pruebas — la regresión golden de planes vuelve a correr

No cambia la librería: solo las pruebas, el corpus y `scripts/gen_golden.py`.

- **La regresión golden de planes estaba apagada desde 2026-09-21.** Ese día
  los planes de `sispp-gobierno/01_planes_accion` se renombraron
  (`PA_BTI_V4-26_DP.xlsx` → `29__pa_bti_v4-26_dp_v1.xlsx`) y, como la clave del
  golden salía del nombre del archivo, los 47 planes daban «golden no generado»
  y se saltaban; el corpus curado apuntaba a archivos que ya no existían. Nada
  falló. Las versiones 0.13.0 a 0.18.0 no se probaron contra los golden de
  planes; corridas ahora sobre los 38 archivos viejos (recuperados del
  historial de `sispp-gobierno`) reproducen sus golden **sin una sola
  diferencia**.
- **Claves golden por política** (`tests/corpus.py::slug_politica`): sin
  prefijos de catálogo, de tipo ni sufijo de versión. Un renombrado conserva la
  clave; una versión nueva del plan falla con sus diferencias. La comparación
  ignora el campo `archivo` de la huella. Convención en
  `docs/REGRESION_Y_PARIDAD.md`.
- **`tests/test_corpus.py`**: la convención de claves se prueba sin datos
  reales, así que corre también en el CI (incluye los renombrados de 2026-09).
- **Raíz del corpus configurable** con `EXTRACTOR_PA_CORPUS`
  (por defecto `C:\Users\RaulEsteban\Proyectos`).
- **La regresión no se apaga en silencio**: `test_corpus_cubierto_por_golden`
  falla si el corpus existe y ningún archivo tiene golden;
  `test_corpus_claves_unicas` falla ante dos versiones del mismo plan; una
  política curada ausente falla en vez de saltarse.
- **`gen_golden.py`** lista lo que cambia contra el golden previo, tiene
  `--revisar` (sin escribir) y `--podar` (borra huérfanos), y se niega a correr
  con claves repetidas.
- `test_smoke.py` y `test_cli.py` toman las rutas del corpus; el formato
  antiguo se prueba ahora con Adultez v2-2023 (el CTI v4-25 salió del corpus:
  su versión v5-26 ya viene en formato nuevo).

> **Cambia cifras** en los planes de plantilla antigua: aparecen metas, líneas
> base y registros financieros que antes salían vacíos. Los 92 planes de la
> plantilla vigente del corpus (100 archivos) extraen exactamente lo mismo.

### Corregido — los planes antiguos 2021–2025 conservan metas, línea base y financiero

- **`pipeline.py::_ubicar_encabezados`** — las filas de encabezado y de datos se
  ubican por el ancla «Resultado esperado» en vez de fijarse en 9–11 / 12. Los
  planes 2021–2025 (Familias, Vejez, Habitabilidad en Calle, Indígena v2,
  Negra-Afro v2) las tienen en 10–12 / 13: se extraían sin metas anuales, sin
  línea base, sin fechas y sin bloque financiero (ningún IR con metas). Servicio
  a la Ciudadanía v5, con la cabecera de corresponsables, las tiene en 24–26 / 27
  y terminaba en `estructura` con 0 indicadores; ahora 7 IR, 37 IP y 315
  registros financieros. Un `mapeo` explícito se sigue respetando tal cual.
- **`resolutor_columnas.py`**:
  - los encabezados repetidos (IR / IP) se buscan en la fila de detalle y en la
    del medio. En Negra-Afro v2 la «Fecha de inicio» del IR se tomaba de la
    columna del IP (19 alertas `inconsistencia_en_ir` falsas); en Adultez v2 el
    «Tipo de anualización» y el «Enfoque» salían vacíos;
  - el bloque financiero se reconoce por sus encabezados («Costo Estimado» o
    «Costo», con o sin código de proyecto) y el año se lee en la fila del medio,
    no en la 10 fija;
  - sector, entidad y dirección del responsable se leen por sus subencabezados:
    en Adultez v2 el título combinado empieza una columna antes, sobre «Costo
    total», y el sector quedaba con el costo;
  - redacciones anteriores de las anclas («Responsable de la ejecución»,
    «Ponderación relativa del producto (%)», «Importancia relativa de productos
    (%)», «Importancia relativa del indicador de resultado (%)») se prueban solo
    si la vigente no aparece. El CTI v4-25 recupera los responsables de sus 32 IP.
- **`detector_formato.py`** — la heurística H1 compara las anclas normalizadas,
  como el resolutor, y la de «muchas hojas de ficha técnica → antiguo» va después
  de «datos desde la fila 12 → nuevo», porque los planes nuevos también traen fichas.
- **`extraer_plan_accion`** cumple lo que promete su docstring: una excepción
  inesperada ya no llega al llamador. En la extracción queda como la alerta fatal
  `error_extraccion`; en las etapas opcionales (fichas técnicas, reglas de
  negocio), como `error_etapa_opcional` (ADVERTENCIA) y el plan se conserva.

### Agregado — enfoque del IR, año de corte, objetivos en las salidas, API del seguimiento y CI

- **`IndicadorResultado.enfoque`** — el «Enfoque» del bloque IR del formato
  antiguo. `MAPEO_ANTIGUO` ya lo resolvía (`enfoque_ir`) pero no llegaba al modelo.
- **`Metadatos.anio_corte`** — año de corte usado para `meta_vigencia_actual` /
  `_anterior`: el `anio_vigencia` pedido o, si no se pidió, el del reloj. Pasarlo
  de nuevo reproduce la extracción.
- **`to_dict()`, `tablas()` y los exportadores** incluyen los `objetivos` (B2,
  v0.9.11), que hasta ahora no salían en JSON, CSV ni Excel.
- **API pública del seguimiento** — `safe_float`, `parse_lb`, `parse_period`,
  `limites_de_semaforo` y `suma_metas_anteriores_suma` (nombre público de
  `_suma_metas_prev_suma`, que se conserva como alias) se exportan desde
  `extractor_pa.seguimiento`. `CatalogoOficial` y sus funciones entran en
  `extractor_pa.__all__`.
- **`tests/test_contrato_consumidores.py`** — los nombres que importan los
  aplicativos hermanos; falla si alguno desaparece.
- **`scripts/pines_consumidores.py`** — qué versión fija cada aplicativo vecino.
- **CI**: ruff (errores y nombres sin usar) y Python 3.13–3.14 en la matriz.
  **`release.yml`**: cada tag `vX.Y.Z` construye el wheel y el sdist y los adjunta
  a un Release.

### Documentación — consumidores, versiones y estado

- README: el repositorio es público, instalación por tag o por wheel del Release,
  consumidores y versiones, estabilidad por capa. ESTADO.md al día; los planes de
  trabajo anteriores pasan a `docs/historico/`.
- `scripts/gen_catalogo.py` toma la carpeta del repo de su propia ubicación: tenía
  escrita la ruta del checkout principal y, corrido desde un worktree, escribía allá.

## [0.18.0] — El seguimiento también se lee en `.xlsx` (formato 3.4)

### Agregado

- **`seguimiento/loader.py`** — lee el seguimiento en `.xlsx` además de `.xlsb`.
  Desde el formato 3.4 (2026, «fórmulas retrocompatibles») el SDP lo entrega en
  `.xlsx` con la misma estructura: mismas hojas y mismas filas de bloques, años y
  encabezados que el 3.2 en `.xlsb`. El `.xlsx` se lee con openpyxl (ya era
  dependencia; no necesita pyxlsb) con los valores que guardó Excel, y cada celda
  sale con el tipo que entrega pyxlsb: números `float` y fechas como serial de
  Excel. Así el resto del extractor no distingue el formato: el mismo archivo de
  Economía Circular S1-26 guardado en los dos formatos da el mismo modelo,
  indicador por indicador.
- **`loader.formato_de(ruta)`** — reconoce el formato por el contenido
  (`xl/workbook.bin` o `xl/workbook.xml`), no por la extensión: un `.xlsx`
  renombrado a `.xlsb` se lee igual.
- **`loader.EXTENSIONES`** = `(".xlsb", ".xlsx")`.

### Cambiado

- **`tablero.construir_tablero`** busca seguimientos `*.xlsb` y `*.xlsx`.
- El CLI (`extractor-pa seguimiento`) y la alerta `apertura_seguimiento` hablan
  de `.xlsb` o `.xlsx`.

## [0.17.0] — Un CONSTANTE sin reportes avanza 0, no su línea base

### Corregido

- **`metricas.py::metricas_corte`** — el avance acumulado (AV) de un indicador
  CONSTANTE que no ha reportado nada hasta el corte es **0**. Antes era la línea
  base, como en CRECIENTE y DECRECIENTE, y eso inflaba `PHV = AV/MA` y
  `PAF = AV/MF`, que en CONSTANTE no restan la LB. Economía Circular 3.1.12
  (CONSTANTE, LB 382, meta y meta final 0,2, sin reportes) daba PHV y PAF de
  1910, un 191.000 %; ahora 0 %. Si MA o MF es 0 el porcentaje sigue vacío, y
  PAV no cambia (ya quedaba vacío sin reportes en el año). CRECIENTE y
  DECRECIENTE siguen partiendo de la LB.

### Agregado

- **`metricas.py::avance_sin_reportes(tipo, lb)`** — el AV de un indicador de
  nivel sin reportes: LB en CRECIENTE/DECRECIENTE, 0 en CONSTANTE. Con esto
  ningún camino de CONSTANTE lee la LB (un test lo verifica comparando
  `metricas_corte` con LB 0 y LB 382 en varios escenarios).

## [0.16.0] — El % de avance en la vigencia se mide contra la meta prorrateada al corte

### Agregado

- **`metricas.py::calc_pct_vigencia`** — % de avance en la vigencia (PAV): lo
  logrado en el año contra la **meta del período (MP)**, la meta del año
  prorrateada hasta el corte según el tipo de anualización y la periodicidad.
  Es la cuenta de la columna «Porcentaje de Avance en la Vigencia» del Excel del
  SDP:

  | Tipo | PAV |
  |---|---|
  | SUMA | Σ reportes del año hasta el corte / MP |
  | CONSTANTE | último reporte del año / MP |
  | CRECIENTE, DECRECIENTE | (último reporte del año − LB) / (MP − LB) |

  Sin reportes en el año no hay PAV. Antes Alertas y Seguimiento dividía por la
  meta anual completa y a mitad de año daba la mitad de lo que muestra el Excel
  (DDHH S1-26: 2.5.3 Suma trimestral 193,4 % y no 96,7 %; 4.5.4 semestral 25 %
  y no 12,5 %; 2.11.5 Creciente 191,7 % y no 95,8 %).
- **`metricas.py::reportes_vigencia`** — valores reportados en un año hasta un
  trimestre, en orden y sin filas sintéticas.
- **`metricas_corte`** devuelve también `pav`.

### Cambiado

- **`ADVERTENCIA_DISCREPANCIA_PCT`** calcula con `calc_pct_vigencia` (ya dividía
  por MP; ahora es la misma función que usa el aplicativo).
- **`ADVERTENCIA_LIMITE_VIG`** compara el PAV con el techo del semáforo, igual
  que `ADVERTENCIA_AVANCE` hace con el PAV del archivo. Antes comparaba el
  reporte con la meta del año entero: a mitad de año no saltaba aunque el
  archivo mostrara el doble de lo programado (Suma trimestral, 70 de 100 a Q2 →
  140 % de MP 50), y en DECRECIENTE saltaba cuando el indicador seguía por
  encima de su meta, que es ir atrasado.
- Una meta anual 0 cuenta como meta en las dos alertas solo en un DECRECIENTE
  con meta final 0 (`hay_meta`), como en `metricas_corte`.

## [0.15.0] — Las alertas de sobre ejecución y de rango usan el semáforo de quien valida

### Cambiado

- **`validacion_seg.py::validar_archivo` / `validar_consistencia`** — nuevo
  parámetro `umbrales={"rojo", "amarillo", "naranja"}` (en %), el semáforo del
  aplicativo que valida. El rojo es el piso de `ADVERTENCIA_PCT_HASTA_VIG` y el
  naranja el techo de `ADVERTENCIA_AVANCE`, `ADVERTENCIA_LIMITE_VIG` y
  `ADVERTENCIA_PCT_HASTA_VIG`. Alertas y Seguimiento pasa los de su
  Parametrización: con rojo 40 y naranja 110 alerta a partir de 110 % y no por
  debajo de 50 %. Sin `umbrales`, los de siempre (50 % y 125 %).
- El detalle de cada alerta dice el umbral usado («supera el 110%»). Las
  etiquetas del catálogo (`TIPOS_HALLAZGO`) ya no fijan el número: «supera el
  umbral de sobre ejecución», «fuera del rango del semáforo».
- **`limites_de_semaforo`** (nuevo): `(piso, techo)` en fracción a partir de los
  umbrales en %.

## [0.14.0] — Un año sin meta sostiene el nivel anterior y un decreciente puede llegar a cero

### Cambiado

- **`metricas.py::metricas_corte`** — si el plan no programa meta para el año del
  corte, un indicador CONSTANTE, CRECIENTE o DECRECIENTE sostiene la meta del
  último año **anterior** que sí la tiene. Antes se tomaba la meta más reciente de
  toda la historia, que podía ser de un año posterior al corte:

  | Indicador (corte Q4) | Metas del plan | v0.13 (MV / TID) | v0.14 (MV / TID) |
  |---|---|---|---|
  | Mujer 10.1.9, DECRECIENTE, 2022 | 2021: 0,25 · 2024: 0,15 (MF 0,15) | 0,15 / 100 % | 0,25 / 23,27 % |
  | Cultura Ciudadana 2.2.5, CRECIENTE, 2024 | 2023: 25 · 2025: 40 (MF 90) | 40 / 44,44 % | 25 / 27,78 % |

  Antes de su primera meta programada (inicia en 2024 y su primera meta es la
  de 2025) el plan aún no le exige avance: el nivel exigido es el punto de
  partida (LB en CRECIENTE/DECRECIENTE, 0 en CONSTANTE) y la trayectoria ideal es
  0 %. Un indicador sin ninguna meta anual en el plan sigue sin trayectoria.

- **`metricas.py::avance_acumulado_suma`** (nuevo, lo usa `metricas_corte`) — el
  avance acumulado de un SUMA:
  - no toma el «acumulado» de las filas sintéticas, que en años sin reporte de
    Q4 guardaban solo lo del año (AFRO 1.3.10 a 2025 Q4: 0,111 → 0,191);
  - en un corte intermedio de un año que el archivo ya trae completo, suma lo
    del cierre del año anterior más lo reportado hasta el corte, en vez del
    «Acumulado {año}» completo (DDHH 1.2.1 a 2022 Q1: 6.804 → 3.704);
  - sin acumulado del año, el del cierre anterior más los reportes del año; sin
    ningún acumulado, la suma de los reportes.

- **`metricas.py::calc_paf` / `calc_tid`** — en CRECIENTE y DECRECIENTE el único
  denominador imposible es `meta_final = LB`. Un DECRECIENTE con meta final 0
  (LB 20 → 0) ya no queda con PAF y TID vacíos. En SUMA y CONSTANTE una meta
  final 0 sigue sin poder leerse.

- **`metricas.py::hay_meta`** (nuevo) — una meta anual 0 no cuenta como meta
  programada (los planes escriben 0 en los años sin programar), salvo en un
  DECRECIENTE cuya meta final es 0. `metricas_corte` la usa para MV y MV₋₁.

- **`metricas.py::calc_trayectoria_ideal`** — es `calc_tid` (misma cantidad en
  todos los tipos; antes solo se separaban con meta final 0). Se conserva la
  firma.

## [0.13.0] — La trayectoria ideal respeta cuándo le toca reportar a cada indicador

### Cambiado

- **`metricas.py::calc_mes`** — la meta del año del corte se prorratea hasta
  `trimestre_efectivo`: el más reciente entre el último trimestre **reportado** en
  el año y el último que **exige** la periodicidad de medición. Es la regla del
  formato oficial de seguimiento (columnas «Acumulada» de `Metas_Productos`), con
  la exigencia por periodicidad añadida:

  | Caso (corte S1) | v0.12 | v0.13 |
  |---|---|---|
  | Anual sin reporte a junio | meta × 6/12 | meta acumulada al año anterior |
  | Anual que reportó en Q2 | meta × 6/12 | meta × 6/12 |
  | Trimestral que reportó Q1 y no Q2 | meta × 6/12 | meta × 6/12 (le tocaba Q2) |
  | Semestral sin reporte | meta × 6/12 | meta × 6/12 (le tocaba Q2) |

  En la PP DDHH S1-2026 esta regla explicaba 1,26 puntos de la diferencia de
  trayectoria contra el Excel oficial: el 1.2.1 (Suma anual, 2.000/año, meta final
  32.000) pedía 15.000 a junio en vez de 14.000. Sin periodicidad, `calc_mes(t)`
  devuelve el mes del corte, como en v0.12.

- **`metricas.py::metricas_corte`** — usa la regla nueva con los trimestres que el
  indicador reportó (las filas `sintetico` no cuentan como reporte). Devuelve
  además `trimestre_efectivo` y, si se pasa `fecha_inicio`, `sin_iniciar`.

- **`validacion_seg.py` · `ADVERTENCIA_META_SIN_REP`** — solo se señala cuando la
  periodicidad exigía reportar, y dice en qué trimestres falta
  (`val_nuevo="Sin reporte en Q2"`, `periodo="2026 Q2"`). Antes marcaba a todo
  indicador anual en S1, y no marcaba a un trimestral que reportó Q1 pero no Q2.
  Respeta las fechas de inicio y fin del indicador.

- **`validacion_seg.py` · `ADVERTENCIA_CAMBIO_META`** — además de los cambios de
  valor, registra la meta **retirada** (tenía valor y el archivo nuevo, que cubre
  ese año, la deja vacía) y la meta **agregada** en una vigencia que el archivo
  anterior ya cubría. Una meta corregida de año (PP DDHH 5.6.5: de 2019 a 2020)
  produce las dos. La cobertura sale de `metadatos.anios_detectados`, con respaldo
  en los años con meta.

- **`validacion_seg.py` · `ADVERTENCIA_DISCREPANCIA_PCT`** — prorratea con la
  misma regla.

### Añadido

- `trimestre_exigible`, `trimestre_efectivo`, `trimestres_reportados`,
  `sin_iniciar_al_corte` (un indicador no entra en los cálculos hasta su primer
  reporte exigible, salvo que ya haya reportado) y `periodo_de_fecha` (serial de
  Excel, ISO o `date`; un año suelto como `"2021"` ya no se lee como serial de 1905).
- `MESES_POR_PERIODICIDAD` con las periodicidades de la hoja «Listas» del formato.

### Pruebas

- 13 casos en `test_seguimiento_capa2.py` para la regla, `sin_iniciar_al_corte`,
  las fechas y las alertas. `test_periodicidad_no_altera_el_mes` se reemplaza: fijaba
  la regla de v0.12.

> **Cambia resultados** para los indicadores de periodicidad semestral o mayor en
> cortes intermedios. `comparar_alertas.py` no da byte-idéntico: es esperado.

## [0.12.2] — Un número donde va el nombre del indicador tumbaba la validación

### Corregido

- **`utilidades.py::limpiar_texto`** (nueva) — `limpiar` preserva a propósito los
  tipos numéricos y de fecha, para que el parser de escala o de fecha decida
  después. Eso está bien en Ponderación o Línea Base, pero el extractor la usaba
  también en columnas que el modelo declara `Optional[str]` — Nombre, Sector,
  Entidad, Estado, Tipo de anualización, Periodicidad, Corte e Indicador
  esperado — y todos los consumidores hacen `(x or "").lower()`.

  En el seguimiento de la PP de Educación S1-2026 el nombre del indicador 3.1.1
  llega como el float `0.0057`, y `validar_archivo` moría con
  `TypeError: 'float' object is not subscriptable` en `crear_hallazgo`. En
  Alertas-Seguimientos eso tumba el cargue completo del archivo.

- **`hallazgos.py::crear_hallazgo`** — `str()` defensivo sobre `nombre`, `campo`,
  `periodo` y `detalle`. Para un texto es la identidad, así que la paridad byte a
  byte con `make_finding` se conserva; los campos identitarios
  (`codigo`/`politica`/`sector`/`entidad`) se siguen pasando crudos.

- **`tablero.py::clave_politica`** — sacaba el nombre del archivo con
  `os.path.basename`, que solo reconoce el separador del sistema. En Linux —el
  runner del CI, y Render— una ruta con barras invertidas de Windows se tomaba
  como un nombre de archivo entero y la clave de la política salía mal. Por eso
  `test_emparejar_une_plan_y_seguimiento` pasaba en Windows y fallaba en el CI,
  y por esa sola prueba `main` estaba en rojo desde v0.11.0.
  Ahora usa `ntpath`, que reconoce los dos separadores en cualquier sistema.

### Pruebas

- 5 casos en `test_seguimiento_capa2.py`: `limpiar_texto` coerciona y respeta los
  nulos, `limpiar` sigue devolviendo números donde sí importan, `crear_hallazgo`
  no revienta con nombre numérico y mantiene la identidad con textos, y
  `validar_archivo` sobrevive a un indicador con varios campos de texto
  numéricos.

> **No cambia ningún resultado**: 276 pruebas verdes y el gate de paridad
> `comparar_alertas.py` produce una salida byte-idéntica a la de 0.12.1.

## [0.12.1] — El «rango usado» de Excel no dice dónde acaban los datos

### Corregido

- **`lector_filas.py::leer_filas`** — la lectura iteraba hasta `ws.max_row`, que en
  Excel incluye toda fila que alguna vez tuvo formato, no solo las que tienen datos.
  El PA de Mujer (v6-26) declara **1.048.520 filas** en su hoja principal para 207
  reales: extraerlo tardaba **667 s y consumía ~15 GB**. Ahora la lectura se detiene
  tras `FILAS_VACIAS_FIN` (200) filas vacías consecutivas — el bloque de datos del PA
  es contiguo, así que un hueco de ese tamaño significa el final. El mismo archivo
  pasa a **51 s y 50 MiB**, con los mismos 222 indicadores.

  En producción esto mataba el contenedor de la API por memoria (OOM) y la carga del
  plan fallaba con «Error de conexión con el servidor».

> **No cambia ningún resultado**: el corpus dorado pasa sin modificaciones. Es la
> diferencia con 0.12.0, que sí altera cálculos.

### Descartado durante el arreglo

- Un tope de 130 columnas, añadido «por si acaso» junto al de filas: el formato
  antiguo usa **183 columnas** de verdad (plan CTI v4-25) y el tope truncaba el bloque
  financiero, 342 → 290 filas. Lo detectó el corpus dorado. El ancho lo manda el
  archivo; solo las filas necesitaban acotarse, que es donde había evidencia.

## [0.12.0] — Correcciones de fórmulas A, B y C

> **Cambia resultados de cálculo.** No es un parche menor: 45 de 3.323
> indicadores cambian de color de semáforo. Para volver atrás, ver
> `docs/REVERSA_v0.12.0.md`.

Las tres correcciones van **juntas y en este orden**. Aplicar **A** sin **C**
marcaría 135 indicadores como sobre-ejecutados de forma espuria, porque su meta
se prorratearía desde cero. Y **B** depende de **A**: sin el mes corregido, la
meta del período es igual a la meta anual y el prorrateo nunca ocurre.

### Corregido

- **C · `metricas.py::metricas_corte`** — la meta del período ya no se
  interpola desde cero. Cuando el año contiguo no tiene meta cargada,
  `meta_prev` quedaba en `None` → `0.0` y un indicador que solo sostiene su
  nivel aparecía sobre-ejecutado. Ahora se busca la última meta conocida; si el
  indicador no tiene historia (primer reporte de su vida), el piso depende del
  tipo: `CONSTANTE` toma su propia meta (la meta *es* el nivel, no hay
  prorrateo) y `CRECIENTE`/`DECRECIENTE` parten de la línea base. `SUMA` no usa
  `meta_prev`.

  La línea base no sirve como piso en `CONSTANTE`: en `Trabajo Decente 4.1.4`
  la línea base son 12 talleres históricos y la meta son 2 talleres al año — no
  son magnitudes comparables, y usarla daría `MP = 7` a junio cuando la meta de
  todo el año es 2.

- **A · `metricas.py::calc_mes`** — el mes de corte lo define el reporte, no la
  periodicidad de medición: `Q1→3`, `Q2/S1→6`, `Q3→9`, `Q4/S2→12`. Un archivo
  S1 se guarda en los trimestres `[1, 2]`; para un indicador semestral o anual
  la función devolvía 12 en el trimestre 2 y evaluaba un reporte de junio como
  si el corte fuera diciembre. El parámetro `periodicidad` se conserva en la
  firma por compatibilidad, aunque ya no se use.

  | Periodicidad | Antes (T1–T4) | Después |
  |---|---|---|
  | Trimestral | 3, 6, 9, 12 | 3, 6, 9, 12 |
  | Semestral | 6, **12**, **12**, 12 | 3, **6**, **9**, 12 |
  | Anual | **12**, **12**, **12**, 12 | **3**, **6**, **9**, 12 |

- **B · `validacion_seg.py::_validar_discrepancia_pct`** — el validador ahora
  usa las mismas fórmulas que la aplicación. Su código no mencionaba
  `tipo_anualizacion` en ninguna línea: aplicaba `acumulado_multianual /
  meta_anual` a todos los tipos, dividiendo el acumulado de varias vigencias
  entre la meta de una sola. El denominador pasa a ser la **meta del período**
  (MP), que ya prorratea en `SUMA`, deja el nivel intacto en `CONSTANTE` e
  interpola la rampa en `CRECIENTE`/`DECRECIENTE`.

  En Trabajo Decente 2026 S1 las alertas de discrepancia bajan de **20 a 3**, y
  las tres que sobreviven son diferencias reales que vale la pena revisar con
  la entidad.

- **Formato de cifras** — `:.4g` → `:g` en `validacion_seg.py`. El `.4g`
  recortaba a cuatro cifras significativas y `50899` se emitía como `5.09e+04`.

- **`__version__`** quedaba en `0.9.13` mientras `pyproject.toml` ya iba en
  `0.11.1`. Ahora ambos se declaran en `0.12.0`.

### Impacto medido

Sobre la base de Alertas-Seguimientos, corte 2026 S1, 3.323 indicadores
vigentes con dato. 45 cambian de color (1,4 %), y el sentido dominante es la
corrección de falsos positivos:

| Movimiento | Indicadores |
|---|---|
| naranja → verde | 38 |
| amarillo → verde | 4 |
| rojo → naranja | 1 |
| verde → naranja | 1 |
| rojo → amarillo | 1 |

### Tests

`test_calc_mes_por_periodicidad` se reemplaza por `test_calc_mes_lo_define_el_corte`
y `test_periodicidad_no_altera_el_mes`. `test_metricas_corte_creciente_con_lb` y
`test_discrepancia_pct` codificaban el comportamiento anterior y se actualizan
con la explicación del cambio. Nuevo `test_discrepancia_pct_no_usa_notacion_cientifica`.

### Pendiente de contraste

El denominador `MP` reproduce lo que reportan las entidades en 16 de 19 casos
`SUMA` revisados. Conviene contrastarlo con la Guía de seguimiento de políticas
públicas de la SDP, que fija la metodología oficial.

## [0.10.1] — Corrección de paridad detectada por el gate de MS-32b
### Corregido
- `crear_hallazgo`: los campos identitarios (codigo/politica/sector/entidad)
  se pasan CRUDOS como hace `make_finding` de producción — un `None` (p. ej.
  entidad vacía en Resultados BTI) se conserva como `None`, no se coerciona a
  `""`. Detectado por `comparar_alertas.py` (132 findings con `entidad: None`
  en el corpus real). Test nuevo de identitarios crudos.

## [0.10.0] — MS-32a: capa 2 de la convergencia SISPP ↔ Alertas (validaciones + fórmulas)
### Añadido
- **`extractor_pa/seguimiento/metricas.py`**: port PURO de las fórmulas en
  producción de `alertas-seguimientos/db.py` — `calc_mes`, `calc_meta_periodo`
  (§10.1), `calc_meta_acum` (§10.2), `calc_sum_metas_prev`,
  `calc_pct_hasta_vig` (PHV §10.4), `calc_trayectoria_ideal`, `calc_paf`,
  `calc_tid`, `calc_brecha` (§10.5), `calc_lb_ficticia_decreciente` +
  `lb_de_indicador` (RN-CUA-009 de SISPP), `metricas_corte` (núcleo al corte,
  ex `_calc_metricas_indicador`, ahora sin BD) y `anio_de_serial_excel`.
  **CONVENCIÓN DE ESCALA:** la librería calcula y retorna FRACCIONES 0–1;
  cada app convierte en su borde (SISPP ×100; Alertas usa la fracción).
- **`extractor_pa/seguimiento/hallazgos.py`**: catálogo `TIPOS_HALLAZGO` /
  `SEVERIDAD` (copia fiel de `validation/catalog.py` de Alertas) + dataclass
  `HallazgoSeguimiento` con `as_finding()` que reproduce EXACTAMENTE el shape
  de `make_finding` (truncados [:120]/[:200] incluidos) — contrato del gate de
  paridad de MS-32b. Propiedades de compatibilidad con la `Alerta` v1
  (`nivel`, `valor`, `codigo_ip`, `codigo_ir`).
### Cambiado (BREAKING para consumidores del retorno de `validar_*`)
- **`validacion_seg` v2**: `validar_archivo(res, *, anio_min=2018)` y
  `validar_consistencia(base, nuevo, *, anio_min=2018)` retornan ahora
  `list[HallazgoSeguimiento]` (antes `Alerta` genérica). Se ADOPTA LA
  SEMÁNTICA DE PRODUCCIÓN de `validation/core.py` corrigiendo las
  divergencias del port v1: (a) `avance_meta` con meta None/0 omite TODO el
  chequeo (incluido pct_vigencia); (b) retroactividad salta valores base
  vacíos; (c) año de inicio del acumulado desde `fecha_inicio` con fallback a
  `anio_min` (no `min(metas)`); (d) comparaciones con `normalise` de
  producción (conserva tildes; estabilidad compara en upper()); (e) numéricos
  con `safe_float` estricto (no `a_float` tolerante); (f) etiquetas de campo
  de producción; (g) textos de INFO_IND_NUEVO/FALTANTE de producción.
- Nuevo adaptador `indicador_desde_dict(d)` (dicts de la BD de Alertas →
  `IndicadorSeguimiento`; mapea `ind_esperado`, `tipo_anual`,
  `metas['final']`). `a_porcentaje` ahora es público (alias `_a_porcentaje`
  se conserva).
### Validado
- Tests nuevos `tests/test_seguimiento_capa2.py` (fórmulas contra los casos de
  FORMULAS.md/§10.6 + semántica de producción de las validaciones + shape del
  finding). Las apps siguen pineadas a v0.9.11 — este release no las toca
  (MS-32b subirá el pin de Alertas con gate de paridad byte-idéntico).

## [0.9.13] — F2: decisiones humanas de entidad/sector (reaplicar correcciones)
### Añadido
- **`extractor_pa/decisiones.py`**: persistencia de las decisiones humanas de
  normalización de entidad/sector y su **reaplicación** determinista (destilado
  de `sispp-gobierno`, `app/storage/decisiones.py`). Completa el flujo de B1.
  - **`RegistroDecisiones(ruta, ruta_audit=, autor=)`**: store JSON atómico +
    bitácora JSONL. `guardar(valor, accion, nombre_final=)` con acciones
    `aprobar | nombre_nuevo | ignorar | eliminar`; `eliminar`, `obtener`,
    `contar`, `como_mapa()` (→ nombre | None=ignorar | ""=vaciar).
  - **`aplicar_decisiones(resultado, registro, campos=)`**: reescribe in-place
    `sector_responsable`/`entidad_responsable` de los IR/IP según las decisiones
    aprobadas (coincidencia exacta tolerante a espacios; sin fuzzy ni catálogo).
  - **`RegistroDecisiones.aprobar_sugerencias(sugerencias)`**: puente B1→F2
    (registra como `aprobar` las sugerencias de `sugerencias_normalizacion`).
- Tests `tests/test_decisiones.py` (9). Suite: **133** pruebas.
### Validado
- Demo BTI real: B1 generó 81 sugerencias → 8 decisiones aprobadas → reaplicadas
  determinista a 81 campos en la corrida siguiente (sin fuzzy).

## [0.9.12] — B3: gobernanza / triage persistente de alertas
### Añadido
- **`extractor_pa/gobernanza.py`**: triage persistente de alertas, agnóstico de
  almacenamiento (destilado de `sispp-gobierno`, `app/storage/alertas.py`).
  - `clave_alerta(alerta)`: hash estable (12 hex) de los campos identitarios
    (`archivo_fuente`, `tipo`, `codigo_objetivo`/`ir`/`ip`, `campo`, `valor`),
    **insensible** a descripción y nombre de política. Acepta `Alerta`, dict
    canónico o dict con los nombres del CSV legado → **clave byte-idéntica** a
    la de sispp-gobierno (interoperan).
  - **`RegistroGobernanza(ruta_estado, ruta_audit=, autor=)`**: store JSON
    atómico + bitácora JSONL. Estados `nueva → en_gestion → resuelta |
    descartada` (volver a `nueva` elimina la entrada). `set_estado` en bloque.
  - **`reconciliar(alertas)`** → `Reconciliacion` (items con clave+estado,
    `por_estado()`, `pendientes()`, y `desaparecidas`: claves abiertas ausentes
    de la corrida = candidatas a **autocierre** porque el dato se corrigió).
- Tests `tests/test_gobernanza.py` (11). Suite: **124** pruebas.
### Validado
- Demo sobre BTI real: 16 alertas, estados persisten entre corridas, autocierre
  de la alerta desaparecida, y clave byte-idéntica al algoritmo de sispp-gobierno.

## [0.9.11] — B2: objetivo como entidad (jerarquía objetivo→resultado→producto)
### Añadido
- **`Objetivo`** como entidad de primera clase del plan (`extractor_pa/modelo.py`):
  `codigo`/`descripcion`/`peso_pct`. `ResultadoExtraccion.objetivos` la expone;
  la estrategia la captura aunque la fila **no** tenga IR (objetivo declarado sin
  resultados). El contrato `EstrategiaExtraccion.extraer` ahora devuelve 5-tupla
  `(irs, ips, financiero, alertas, objetivos)`.
- Regla **`objetivo_sin_resultados`** (ADVERTENCIA): un objetivo sin ningún IR debajo.
- Regla **`jerarquia_ip`** (ERROR): un IP `N.N.N` cuyo resultado padre `N.N` no
  existe entre los IR (jerarquía rota).
- Tests `tests/test_b2_jerarquia.py` (disparo y no-disparo). Suite: **113 + 3** pruebas.
### Validado
- Barrido sobre **74 planes reales**: 0 disparos espurios (las jerarquías reales
  son consistentes); golden/paridad intactos. Catálogo: 71 tipos, **56 implementados**.

## [0.9.10] — B1: V4 sector/entidad + normalización difusa (OPCIONAL)
### Añadido
- `extractor_pa/catalogo_oficial.py`: `CatalogoOficial` con sectores/entidades
  oficiales del Distrito (heredados de los aplicativos), membresía tolerante a
  acentos/caso y **sugerencia difusa** (RapidFuzz, opcional).
- Regla **V4** (`sector_no_oficial` / `entidad_no_oficial`) en `validar_reglas`,
  **opt-in**: solo se ejecuta si se pasa `catalogo_oficial=`. Por defecto NO se
  ejecuta (sin cambio de comportamiento). `extraer_plan_accion(..., catalogo_oficial=)`.
- `sugerencias_normalizacion(res, cat)` / `aplicar_normalizacion(res, cat)` (opt-in).
- Tests `tests/test_catalogo_oficial.py`. Catálogo: 71 tipos, **54 implementados**.

## [0.9.9] — Seguimiento: metas acumuladas (migración etapa 04 sispp-gobierno)
### Añadido
- `IndicadorSeguimiento.metas_acumuladas` (`'2024' -> meta acumulada hasta la
  vigencia`); el resolutor detecta el bloque (col_pct_vig − n + i) y el extractor
  lo llena. Habilita la migración de la etapa 04 de seguimiento de `sispp-gobierno`
  (formato largo) con datos cuantitativos byte-idénticos. Suite: 106 pruebas.

## [0.9.8] — Hito 5: Tablero de cumplimiento por política
### Añadido
- `extractor_pa/tablero.py`: ensambla por política PLAN + SEGUIMIENTO (empareja por
  sigla normalizada), cruza indicadores, calcula **semáforo de avance** (% vigencia)
  y conteo de hallazgos V0–V18, y **renderiza un HTML navegable** autocontenido
  (KPIs, leyenda, tabla ordenable + filtro). `construir_tablero` / `render_html`.
- `scripts/gen_tablero.py` → `../_codigo_extraido_pp/TABLERO_CUMPLIMIENTO.html` + csv.
- `tests/test_tablero.py` (emparejamiento + render).

## [0.9.7] — C4: conservar metas no numéricas (auditoría de migración)
### Añadido / Cambiado
- **C4**: `estrategias/nuevo.py` ahora **conserva el texto crudo de las metas no
  numéricas** (`metas_de` / `meta_final_de`): p. ej. `'más 0.01 punto'`,
  `'Publicación (Línea base)'`, `'Levantamiento línea base'`. Antes se descartaban.
  Hace que `meta_no_numerica` (V6/V7) pueda dispararse y que el maestro sea un
  **superconjunto fiel** del legado en metas.
- Efecto: `anios_detectados` puede incluir un año que solo tenía metas de texto
  (columna real del plan). Golden regenerado.
### Auditoría de pérdidas (migración, 37 planes nuevos)
- Método: re-ejecutar el legado **sin forward-fill** para distinguir arrastre vs
  dato genuino (`../extractor-planes-accion/auditar_perdidas.py`).
- Resultado: **103** casos = arrastre (forward-fill) del legado → **maestro
  correcto**; **95** = metas de **texto** que el maestro descartaba → **cerrado
  por C4**; **0** pérdidas numéricas; **0** en otros campos. (Los 50 "numéricos" de
  una corrida previa eran falsos positivos del plan **antiguo** CTI mal clasificado
  como nuevo por el detector del aplicativo.)

## [0.9.6] — Hito 8: Migración (1) + cierre de brecha
### Añadido
- **`direccion_responsable` / `direccion_corresponsable`** en el modelo IP y su
  extracción en el formato nuevo (`estrategias/nuevo.py` lee `dir_resp`/`dir_corresp`,
  ya resueltos por el resolutor). Cierra la brecha detectada al migrar
  `extractor-planes-accion` (campos `dir_responsable`/`dir_corresponsable`).
### Migración (en `../extractor-planes-accion/`)
- Adaptador `extractor_maestro.py` (contrato del legado, vía `extractor_pa`),
  gate de paridad `comparar_maestro.py` y bitácora `MIGRACION_EXTRACTOR_PLANES.md`.
- **Activado**: el orquestador usa el maestro para el formato nuevo. Verificado
  end-to-end (3 planes → CSV+Excel; nombres de política corregidos). Legado intacto.

## [0.9.5] — Hito 3: Exactitud del extractor
### Mejorado
- **C1 — Nombre de política robusto** (`pipeline._es_nombre_politica` /
  `_buscar_nombre_politica`): si la celda fija trae el Decreto/CONPES, "No aplica"
  o está vacía, se busca en la cabecera la celda que **empieza por "Política
  Pública"** (descarta título, objetivo e instrucciones). Corrige 5 planes
  (Acción Climática, LEO, Transparencia, Servicios Públicos, CTI) → **0 nombres
  sospechosos** en los 38, sin romper los 33 ya correctos.
- **D2 — Metadatos de seguimiento desde columnas**: cuando el nombre del `.xlsb`
  no trae período/año (p. ej. `BTI.xlsb`), se derivan del `corte` ("Q4") y de la
  columna de año de reporte (BTI → período Q4, año 2025). `tipo_archivo` se deja
  `None` en archivos combinados (correcto).
### Diferido (documentado, no afecta la huella)
- **C3** (leer metas/meta_final desde la fila vigente promovida) y **C4**
  (conservar `meta_no_numerica` cruda): requieren verdad de campo para validar;
  quedan como refinamiento en `docs/MEJORAS_Y_LIMITACIONES.md`.
### Verificado
- Unit tests de `_es_nombre_politica`; golden regenerado; suite verde.

## [0.9.4] — Hito 2: Endurecer la regresión
### Añadido
- **Golden completo**: 97 huellas (38 planes + 51 seguimientos, + curados),
  descubrimiento automático de todas las políticas (`tests/corpus.py:
  descubrir_planes/descubrir_seguimientos`). `gen_golden.py` genera curado+completo.
- `tests/test_golden_full.py`: regresión exhaustiva por política, marcada `slow`
  (no corre por defecto; `pytest -m slow`). Marcador registrado en `pyproject`
  con `addopts = -m 'not slow'`.
- **Unit tests por etapa** `tests/test_unidades.py` (37): `a_float` (europeo),
  `extraer_codigo`, `es_vigente`/`peso_positivo`, `calcular_vigencia`,
  `codigo_de_hoja_ficha` (5 convenciones).
### Verificado
- Suite: **90 por defecto** (rápida) + **89 `slow`** (golden completo) = 179.

## [0.9.3] — Hito 1: Empaquetado + CLI
### Añadido
- **CLI** `extractor-pa` (`extractor_pa/__main__.py`) con subcomandos `plan`,
  `seguimiento`, `validar`; salidas `--json`/`--csv`/`--excel`; `--version`.
  También `python -m extractor_pa`. Reconfigura stdout a UTF-8 en Windows.
- `pyproject.toml`: `version=0.9.3`, **entry point** `extractor-pa`, keywords;
  extras `xlsb`/`pandas`/`dev` documentados. `pip install -e .` verificado.
- **CI** `.github/workflows/ci.yml` (pytest en Python 3.10–3.12 + verificación CLI).
- Pruebas `tests/test_cli.py`. Suite: **53 pruebas**.

## [0.9.2] — Sprint 0: quick wins (plan de desarrollo)
### Añadido
- **Parser de fechas** robusto (C2): año de 2 dígitos (`31/12/38`), serial de
  Excel (`48944`), formato US `MM/DD/YYYY` (`12/31/2024`). Las fechas inválidas
  reales (`31/06`, `31/02`, basura) siguen marcándose como `fecha_invalida`.
- Alerta **`escala_mezclada`** (C5): confusión de unidades ×100 (proporción 0-1
  vs porcentaje 0-100); conservadora (ratio ≥50) para no marcar conteos pequeños.
- **Métricas de extracción** en `Metadatos` (E4): `n_ir`, `n_ip`, `n_alertas`,
  `pct_ir_con_linea_base`.
- Pruebas `tests/test_fechas.py` (parser + escala). Suite: **48 pruebas**.
- Catálogo: **71 tipos** (52 implementados).
### Verificado
- E2: todos los scripts de lote del repo ignoran `~$`.
- Golden sin regresión (parser/escala solo afectan reglas de negocio).

## [0.8.3] — Seguimiento · Fase S4 (adaptadores de salida)
### Añadido (`extractor_pa/seguimiento/exportadores_seg.py`)
- `tablas_seguimiento(res)`: tablas en **formato largo** (dim + fact): metadatos,
  indicadores, avances_trimestrales, anual, cualitativo, alertas.
- `tabla_consolidado(res, año, periodo)`: la consolidación por período como tabla.
- `tablas_seguimiento_consolidadas([...])`: multi-archivo apilado.
- Export a JSON / CSV / Excel (por archivo y consolidado), reutilizando los
  escritores genéricos de `exportadores.py`.
- `scripts/gen_consolidado_seguimiento.py`.
### Verificado
- Test de tablas + JSON/CSV/Excel sobre `.xlsb` real. Consolidado de los 55
  archivos `.xlsb`. 22 pruebas.

## [0.8.2] — Seguimiento · Fase S3 (alertas de consistencia + semáforo)
### Añadido (`extractor_pa/seguimiento/validacion_seg.py`)
- **15 alertas de consistencia** portadas de `alertas-seguimientos`:
  - Base vs nuevo: `ERROR_ESTABILIDAD`, `ERROR_RETROACTIVO`, `INFO_IND_NUEVO`,
    `INFO_IND_FALTANTE`.
  - Un solo archivo: `ERROR_NO_NUMERICO`, `ADVERTENCIA_ESCALA`,
    `ADVERTENCIA_AVANCE`, `ADVERTENCIA_LIMITE_VIG`, `ADVERTENCIA_ACUM_META_VIG`,
    `ADVERTENCIA_ACUM_META_FIN`, `ADVERTENCIA_META_SIN_REP`,
    `ADVERTENCIA_REP_SIN_META`, `ADVERTENCIA_PCT_HASTA_VIG`,
    `ADVERTENCIA_DISCREPANCIA_PCT`, `ADVERTENCIA_CUAL`.
  - `validar_consistencia(base, nuevo)` y `validar_archivo(nuevo)`.
- **Semáforo/PHV** (de sispp-sdis): `semaforo_de(pct)` / `semaforo_indicador(ind, año)`
  con umbrales rojo≤50 / amarillo≤75 / naranja>125 (acepta fracción o 0-100).
- Las 15 alertas quedan marcadas como **implementadas** en el catálogo (51/70).
### Verificado
- Unitario controlado: estabilidad/retroactividad/nuevo/faltante disparan.
- Real (par BTI base S1-25 vs nuevo S2-25): se ejecuta y aflora avance/% etc.
- Semáforo clasifica ROJO/AMARILLO/VERDE/NARANJA. 21 pruebas.

## [0.8.1] — Seguimiento · Fase S2 (cruce con plan + consolidación por período)
### Añadido (`extractor_pa/seguimiento/`)
- `cruce.py`:
  - `cruzar_con_plan(res_seg, res_plan)`: empareja cada indicador de seguimiento
    con su IR/IP del plan por código numérico (N.N→IR, N.N.N→IP); enriquece
    `en_plan / tipo_plan / nombre_plan` y reporta los códigos sin plan.
  - `consolidar_periodo(ind, anio, periodo)` y `consolidar(res, anio, periodo)`:
    consolidan los avances por período (Q1–Q4 / S1 / S2 / Anual); SUMA suma los
    trimestres, el resto toma el último valor reportado.
- Captura de columnas fijas del `.xlsb` (mejora S1): estado, ponderación, línea
  base, **tipo de anualización**, periodicidad, fechas (seriales → ISO), corte,
  año de reporte.
- Tipo de alerta `codigo_seguimiento_sin_plan` en el catálogo.
### Verificado
- Real: BTI seguimiento × plan → **38/38 emparejados**; consolidación 2024-Anual
  con 33 indicadores (respeta SUMA/Creciente/Constante). 18 pruebas.

## [0.9.1] — Reportes accionables por política
### Añadido (`scripts/` + salidas en `../_codigo_extraido_pp/`)
- `reporte_hallazgos.py` → `REPORTE_HALLAZGOS_POR_POLITICA.md` +
  `hallazgos_por_politica.csv`: hallazgos del plan (V0–V18 + consistencia +
  extracción) por política, con resumen por nivel, por tipo de regla y detalle.
- `reporte_hallazgos_seguimiento.py` → `REPORTE_HALLAZGOS_SEGUIMIENTO_POR_POLITICA.md`
  + csv: consistencia del seguimiento por archivo `.xlsb` (+ pares base→nuevo).
### Resultados (corpus real)
- Plan: **2.771 hallazgos** (278 ERROR, 1.273 ADVERTENCIA, 1.220 INFO).
  Top reglas-error: V17 metas_vs_meta_final (134), V2 ponderacion_ip (40),
  V14 meta_vs_linea_base (37), V3 tipo_anualizacion (29).
- Seguimiento: **6.925 hallazgos** (7 ERROR, 6.918 ADVERTENCIA) en 53 archivos.

## [0.9.0] — Fase 7: Regresión (golden files) + paridad con legados
### Añadido
- `extractor_pa/regresion.py`: huellas estables (`huella_plan`, `huella_seguimiento`,
  `diferencias`) — resumen determinista para regresión/paridad.
- `tests/corpus.py` (corpus representativo) + `scripts/gen_golden.py` (genera
  `tests/golden/*.json`) + `tests/test_golden.py` (8 casos de regresión).
- `scripts/paridad_legados.py`: compara códigos del maestro vs los legados.
- `docs/REGRESION_Y_PARIDAD.md`.
### Verificado
- **Golden**: 5 planes + 3 seguimientos; 30 pruebas en total.
- **Paridad plan** vs `extractor-planes-accion`: 8/8 mismo conteo, 7/8 códigos
  idénticos; la 1 diferencia (Bicicleta `5.1` vs `5`) es el **maestro corrigiendo**
  un código con espacio ("5. 1") → paridad efectiva 8/8.
- **Paridad seguimiento** vs `alertas-seguimientos`: 6/6 códigos idénticos.

## [0.8.0] — Capa de SEGUIMIENTO · Fase S1 (núcleo de extracción .xlsb)
### Revisión + comparativo
- Revisión de los 3 extractores de seguimiento (alertas-seguimientos,
  generador-seguimiento, sispp-gobierno) → `PLAN_EXTRACTOR_SEGUIMIENTO.md`.
### Añadido (sub-paquete `extractor_pa/seguimiento/`)
- `modelo.py`: `IndicadorSeguimiento` (histórico indicador×año×trimestre),
  `MetadatosSeguimiento`, `ResultadoSeguimiento`.
- `loader.py`: lectura `.xlsb` (pyxlsb) + localización flexible de hojas.
- `resolutor.py`: **detección por anclas** (fila de bloques + años) — la técnica
  robusta de generador-seguimiento/sispp-gobierno; mapas por año de trimestres,
  acumulados, metas y % (vigencia/acumulado/total).
- `metadatos.py`: tipo/política/período/año desde el **nombre del archivo**
  (de alertas-seguimientos).
- `extractor.py`: `extraer_seguimiento(ruta)` → histórico cuantitativo + cualitativo.
- Tipos de alerta de extracción de seguimiento en el catálogo (5 nuevos).
### Verificado
- Test de integración con `.xlsb` real. **55 archivos `.xlsb` reales** extraídos
  con **0 problemas** (3.644 indicadores). 16 pruebas en total.

## [0.7.0] — Fase 6: Adaptadores de salida
### Añadido
- **`exportadores.py`**: convierte el modelo canónico a múltiples formatos:
  - `exportar_json` / `exportar_json_consolidado` (stdlib).
  - `exportar_csv` / `exportar_csv_consolidado` (stdlib; una tabla por archivo).
  - `exportar_excel` / `exportar_excel_consolidado` (openpyxl; una hoja por tabla).
  - `a_dataframes` / `a_dataframes_consolidado` (pandas, dependencia opcional).
  - `tablas` / `tablas_consolidadas`: aplanado en **formato ancho** (metas →
    columnas `meta_<año>`) con columnas `politica`/`archivo`.
- **Consolidado multi-plan**: apila IR/IP/alertas/financiero de varias políticas
  en tablas únicas para analizar todo el corpus junto.
- `scripts/gen_consolidado.py`: genera el consolidado de todos los planes
  (ignora archivos temporales `~$` de Excel).
### Verificado
- Tests de exportación (un plan: JSON/CSV/Excel/tablas; consolidado multi-plan).
- Consolidado real de los 38 planes a Excel + CSV + JSON.

## [0.6.0] — Catálogo consolidado + motor de reglas de negocio (V0–V18)
### Revisión
- Inventario de TODOS los chequeos de los 9 aplicativos (alertas, errores,
  reglas). Hallazgos: `generador-seguimiento` usa V0–V18 explícitos;
  `sispp-gobierno` añade `periodicidad_invalida`/`objetivo_sin_resultados`;
  `sispp-sdis` tiene reglas RN por dominio; `alertas-seguimientos` 15 tipos de
  seguimiento; `sistema-seguimiento-v3` Q001–Q003.
### Añadido
- **`catalogo.py`**: catálogo consolidado (64 tipos) como única fuente de verdad,
  con nivel, familia, capa, regla de origen y bandera `implementado`. Helpers
  `nivel_de`, `por_capa`, `por_familia`.
- **`validacion.py`**: motor de **reglas de negocio V0–V18** sobre el modelo
  canónico (`validar_reglas(resultado)`): ponderación (V0/V1/V2/V18), tipología
  (V3 + periodicidad), fechas (V5), metas (V6/V7/V8/V12/V14/V15/V17), línea base
  (V9/V16), códigos (V11/V13). `_parse_fecha` tolera año suelto, `YYYY-MM-DD`,
  `DD/MM/YYYY` y `datetime`.
- Flag `incluir_reglas_negocio` en `extraer_plan_accion(...)` (opt-in) y export
  `validar_reglas` en la API.
- `docs/CATALOGO_ALERTAS.md` regenerable desde el código (`scripts/gen_catalogo.py`).
### Cambiado
- **`crear_alerta(tipo, descripcion, ...)`**: el **nivel se toma del catálogo**
  (centralizado, una sola nomenclatura ERROR/ADVERTENCIA/INFO). Llamadores
  actualizados.
- `ResultadoExtraccion.exitoso`: solo falla por errores FATALES de extracción
  (apertura/hoja/formato/estructura), no por hallazgos de negocio.
### Verificado
- Tests de plan limpio (sin alertas de negocio) y de violaciones (V0/V14/V18) +
  flag del pipeline. Sobre planes reales el motor aflora hallazgos reales
  (BTI 14, Cultos 21, CTI 9 tras ajustar el parseo de fechas año-suelto).

## [0.5.0] — Fase 5: Consistencia y alertas
### Añadido
- Módulo `consistencia.py`:
  - `chequear_consistencia_ir(...)`: detecta cuando el mismo IR aparece en varias
    filas con un valor NO vacío distinto (nombre, vigencia, peso, fórmula, sector,
    entidad, tipo de anualización, periodicidad, línea base, meta final, fechas y
    metas anuales). Se evalúa sobre los valores **originales** (antes de la
    normalización de celdas combinadas). Tolera número vs texto y mayúsculas/espacios.
  - `chequear_duplicados_ip(...)`: detecta códigos de IP repetidos.
- Alertas nuevas: `inconsistencia_en_ir`, `codigo_ip_duplicado` (ADVERTENCIA).
- **Catálogo de alertas** documentado: `docs/CATALOGO_ALERTAS.md`.
### Cambiado
- El motor toma un snapshot de los valores originales por fila antes de normalizar,
  para poder comparar las filas del IR.
### Verificado
- Tests de inconsistencia y duplicado + regresión (el plan limpio no genera estas
  alertas). Sobre los planes reales afloran inconsistencias de dato existentes.

## [0.4.2] — Detección flexible de nombres de ficha técnica
### Corregido
- La detección de hojas de ficha solo reconocía «Ficha técnica IR#/IP#». Los
  planes reales usan muchas convenciones: `R.1.1`/`P.1.1.1` (Cultos),
  `R 1.1 Desc`/`P 1.1.1 Desc` (Salud Mental), `1.1.1. Desc` (LEO), `1.1.10`
  (Hábitat), `IR_1.1`/`IP_1.1.1` con guion bajo (Pobreza, Talento Humano).
  Nueva función `codigo_de_hoja_ficha(nombre)` que las cubre todas y descarta
  hojas no-ficha (plan, desplegables, instructivo, versiones).
### Impacto (planes antes reportados «sin ficha»)
- LEO 0→87/87, Cultos 0→32/32, Hábitat 0→81/86, Salud Mental 0→32/33,
  Migrantes 0→58/59, Pobreza 0→49/49, Talento Humano 7→36 (con ficha y unidad).
### Verificado
- Test unitario de todas las convenciones de nombre. Sin regresión en los
  planes que ya funcionaban (BTI, LGBTI, Discapacidad).

## [0.4.1] — Fase 4b: Formato antiguo (variante con bloque financiero)
### Añadido
- `MAPEO_ANTIGUO` (config) para la variante con bloque financiero y columnas
  reordenadas (p. ej. `plan_accion_pp_cti_v4-25.xlsx`): IR/IP resueltos POR ANCLA.
- Lectura del **bloque financiero** (Costo Estimado / Recurso disponible / Fuente
  de financiación / Código Proyecto, 4 columnas por año) → `RegistroFinanciero`.
- `ResultadoExtraccion.financiero` (lista de `RegistroFinanciero`).
### Cambiado (generalización del motor)
- El **resolutor de columnas** ahora soporta: IP por ancla (`anclas_ip`), anclas
  repetidas genéricas `{texto: (clave_ir, clave_ip)}`, fallback posicional
  desactivable y detección del bloque financiero. Devuelve un 4º valor
  `financiero_cols`.
- El **detector** clasifica como «antiguo» si hay bloque financiero en los
  encabezados (prioridad sobre las anclas nuevas).
- El **pipeline** elige el mapeo automáticamente según el formato (nuevo/antiguo);
  un mapeo pasado por el usuario siempre se respeta. Motor de extracción único.
### Verificado
- `plan_accion_pp_cti`: detectado «antiguo», 8 IR / 32 IP / 342 registros
  financieros, 0 errores; campos de IP (vigencia, nombre) ahora correctos.
- **Sin regresión**: los planes «nuevo» del baseline extraen conteos idénticos.
### Limitación
- Metadatos del formato antiguo (nombre de política) son best-effort: la celda B4
  no siempre trae el nombre; se descartan valores no textuales.
- La variante clásica con datos desde la fila 27 no se ha visto en los repos; si
  aparece, requerirá su propio mapeo (la arquitectura ya lo permite).

## [0.4.0] — Fase 4a: Fichas técnicas
### Añadido
- Módulo `lector_fichas.py` (portado de `sispp-sdis.leer_fichas`, ajustado al
  layout real de los planes SDP de gobierno): lee las hojas «Ficha técnica IR#/IP#»
  y extrae metodología, descripción, unidad de medida, fuentes, días de rezago y
  observaciones; enlaza cada ficha a su IR/IP por código.
- Campos `descripcion` y `observaciones` en el modelo (IR e IP).
- Parámetro `leer_fichas_tecnicas` en `extraer_plan_accion(...)` (por defecto True).
### Ajustes sobre el formato real
- La **unidad de medida** se resuelve por la opción marcada con «x» o por la
  respuesta a «¿Cuál?» (unidad libre, p. ej. «Puntaje», «Componentes»).
- En este formato, **días de rezago y fuentes** solo aparecen en las fichas de IR
  (las de IP normalmente no los traen): el extractor lo refleja fielmente.
### Verificado
- Prueba sintética de fichas (IR + IP) y `leer_fichas_tecnicas=False`.
- Real: BTI 50/53, LGBTI 191/192, Infancia 103/131 indicadores con unidad; 0 errores.
### Pendiente
- **Fase 4b (formato antiguo)**: no hay archivos en formato antiguo en los repos
  (los 39 planes son «nuevo»), por lo que NO se implementa aún por falta de un
  archivo real para validar. Queda a la espera de una muestra.

## [0.3.0] — Fase 3: Año de vigencia
### Añadido
- Módulo `vigencia.py` con `calcular_vigencia(metas, anio_explicito)` (lógica de
  `generador-seguimiento._año_vigencia_para`): determina el año de corte y el
  anterior con prioridad (año explícito → año actual → año anterior más cercano →
  primer año).
- Campos en el modelo: `anio_vigencia`, `anio_vigencia_anterior`,
  `meta_vigencia_actual`, `meta_vigencia_anterior` (IR e IP).
- Parámetro `anio_vigencia` en `extraer_plan_accion(...)` (runtime, no de mapeo).
### Verificado
- Pruebas de vigencia con año explícito y con fallback al año anterior más cercano.
- Sin regresión en los 38 planes reales.

## [0.2.0] — Fase 2: Normalización avanzada de celdas combinadas
### Añadido
- Módulo `normalizador.py` con la estrategia de 4 capas de `sispp-gobierno`:
  ffill libre de identificadores → `peso_objetivo` por objetivo → campos IR por
  resultado → **ascensión de la fila vigente**.
### Cambiado
- `estrategias/nuevo.py` usa `normalizar_celdas_combinadas` en lugar del
  forward-fill global simple.
### Verificado
- 3 pruebas (base, ascensión, no-contaminación). 38 planes reales con 0 errores.
### Limitación conocida
- Las metas anuales y `meta_final` se leen de la primera fila física (para
  respetar la escala %); la ascensión solo corrige los campos de identidad del IR.

## [0.1.0] — Fase 1: Núcleo del formato nuevo
### Añadido
- Pipeline modular: `loader` → `localizador_hoja` → `detector_formato` →
  `resolutor_columnas` → `lector_filas` → `estrategias/nuevo` → `pipeline`.
- Modelo canónico (`modelo.py`), anclas configurables (`config.py`),
  utilidades (`utilidades.py`: `_norm`, `a_float` europeo, `extraer_codigo`,
  `leer_celda_escala` con escala %).
- Localización flexible de hoja, detección de formato (nuevo/antiguo),
  resolución de columnas por encabezado con celdas combinadas + fallback,
  pre-filtro de filas espurias, deduplicación de IR, alertas de extracción.
### Verificado
- Smoke test sintético end-to-end. 38 planes reales con 0 errores.
