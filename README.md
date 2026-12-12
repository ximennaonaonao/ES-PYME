# Atlas · Selección de mercados para pymes españolas

**¿Dónde merece la pena empezar a buscar clientes?** Atlas compara 65 mercados para empresas de robótica, tecnología asistiva y dispositivos inteligentes. Abre [el panel estático](docs/index.html) en un navegador tras descomprimir el proyecto. Funciona sin servidor, sin claves y sin conexión. Solo la actualización de datos y la consulta de enlaces externos requieren acceso a Internet.

[Mercados y fuentes](docs/markets.csv) · [Escenarios de sensibilidad](docs/sensitivity.csv) · [Pesos y códigos HS](config/model.yaml) · [Lista de mercados](config/markets.csv)

## Qué muestra la edición del 12 de diciembre de 2026

El año común de importaciones es **2024**. En la consulta de diciembre, 60 mercados cubrían la cesta de ese año frente a 57 en 2025. Para WDI y la OCDE se tomó la observación más reciente de cada mercado y cada serie dentro de 2020–2025. Las fechas de consulta y de observación se conservan por separado. Estas conclusiones corresponden a la configuración incluida y pueden cambiar al actualizarla.

| Perfil | Destinos con puesto | Primeros tres, por orden | Escenarios |
|---|---:|---|---:|
| General | 56 | Alemania, Países Bajos, Francia | 18 |
| Robótica | 57 | Alemania, Singapur, Corea del Sur | 8 |
| Tecnología asistiva | 56 | Alemania, Francia, Países Bajos | 12 |
| Dispositivos inteligentes | 57 | Singapur, Alemania, Países Bajos | 8 |

**Alemania obtiene 94,43 sobre 100** en el perfil general y conserva el primer puesto en los 18 escenarios. Países Bajos y Francia mantienen los puestos 2 y 3, separados por 0,73 puntos. En tecnología asistiva, Francia adelanta a Países Bajos. En dispositivos inteligentes, el primer puesto de Singapur requiere validar qué parte de sus compras corresponde al producto de la pyme y qué parte se reexporta.

![Diez mercados con mayor índice general](docs/charts/general/ranking.svg)

### Cómo leer el panel

1. En **Explorador**, elige un sector y una región. La región filtra los resultados y conserva las posiciones globales. La búsqueda por nombre o ISO3 filtra la tabla. España aparece como referencia nacional.
2. En el gráfico, la altura expresa el índice y el eje horizontal representa el PIB por habitante en escala logarítmica. El radio de cada burbuja crece con la raíz cuadrada del valor importado, con un mínimo visible. El tamaño se ajusta al máximo de la vista. Compara los importes en la tabla para cuantificar las diferencias.
3. Pulsa una burbuja, una fila o un líder para abrir su ficha. Verás el año, el peso, la aportación al índice y la consulta original de cada indicador. La tabla también contiene los mercados que carecen de índice.
4. En **Sensibilidad**, elige un indicador y el signo del cambio. La tabla compara puestos y puntuaciones. El rango resume todos los escenarios del perfil, incluido el caso base. Al ordenar por rango se usa su amplitud.
5. **Descargar CSV** entrega todos los mercados y perfiles. En Sensibilidad entrega todos los escenarios. Los gráficos SVG del pie corresponden al perfil seleccionado y a todos los destinos, con independencia del filtro regional.

## Del cribado macro al análisis de clientes

La secuencia *macro screening → micro screening* ayuda a decidir dónde invertir tiempo comercial. [Kumar, Stam y Joachimsthaler (1994)](https://doi.org/10.1177/1069031X9400200103) distinguen el cribado, la identificación y la selección. [Zhou, Gomes y Vendrell-Herrero (2025), apartado 2.2](https://onlinelibrary.wiley.com/doi/10.1002/tie.70007) explican cómo incorporar la información del sector y de la empresa después del filtro macroeconómico. Estas referencias orientan el proceso. Los pesos que se proponen aquí son hipótesis editables de negocio.

| Etapa | Pregunta para la pyme | Trabajo que aporta Atlas o que queda por hacer |
|---|---|---|
| Cribado macro | ¿Hay capacidad de compra, necesidad potencial y facilidad logística? | Atlas compara renta, envejecimiento, gasto en salud, aduanas y logística. |
| Cribado sectorial | ¿El mercado compra productos de esta familia a proveedores del exterior? | Las importaciones por partida permiten ordenar destinos y comprobar si la selección depende del peso comercial. |
| Validación micro | ¿Quién compraría nuestra referencia, por qué canal y con qué margen? | La pyme debe contrastar clasificación arancelaria, clientes, precios de competidores, requisitos técnicos, costes de entrada y servicio posventa. |

Para **robótica**, contrasta la demanda con integradores y fabricantes que puedan instalar y mantener el equipo. Para **tecnología asistiva**, identifica prescriptores, distribuidores y mecanismos de compra o reembolso. Para **dispositivos**, comprueba el uso real del aparato, la compatibilidad técnica y los costes de soporte. En cada mercado finalista, solicita una oferta logística desde España y calcula el margen por unidad tras adaptación, comisiones, transporte, garantía y devoluciones. El índice sirve para priorizar esas comprobaciones.

## Cobertura y fuentes oficiales gratuitas

El universo de [config/markets.csv](config/markets.csv) comprende los **27 miembros de la UE**, **20 países latinoamericanos**, los **6 miembros del Consejo de Cooperación del Golfo (CCG)** y **12 economías asiáticas**. Estas últimas son China, Corea del Sur, Filipinas, Hong Kong, India, Indonesia, Japón, Malasia, Pakistán, Singapur, Tailandia y Vietnam. Se usa una sola región por mercado. De los 65 mercados, 64 son posibles destinos desde España.

| Campo en mercados | Serie y unidad | Mercados con dato |
|---|---|---:|
| `gdp` | [WDI NY.GDP.PCAP.CD](https://api.worldbank.org/v2/country/all/indicator/NY.GDP.PCAP.CD?date=2020:2025&format=json&per_page=2000) · PIB por habitante, USD corrientes | 65 |
| `age65` | [WDI SP.POP.65UP.TO.ZS](https://api.worldbank.org/v2/country/all/indicator/SP.POP.65UP.TO.ZS?date=2020:2025&format=json&per_page=2000) · población de 65 años o más, % del total | 65 |
| `health` | [WDI SH.XPD.CHEX.GD.ZS](https://api.worldbank.org/v2/country/all/indicator/SH.XPD.CHEX.GD.ZS?date=2020:2025&format=json&per_page=2000) · gasto sanitario corriente, % del PIB | 64 |
| `customs` | [WDI LP.LPI.CUST.XQ](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/LP.LPI.CUST.XQ) · eficiencia del despacho aduanero, de 1 a 5 | 63 |
| `logistics` | [WDI LP.LPI.OVRL.XQ](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/LP.LPI.OVRL.XQ) · desempeño logístico global, de 1 a 5 | 63 |
| `hs_847950` | [UN Comtrade 8479.50](https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2024&cmdCode=847950&flowCode=M&partnerCode=0&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true) · robots industriales de esta subpartida, USD | 60 |
| `hs_9021` | [UN Comtrade 9021](https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2024&cmdCode=9021&flowCode=M&partnerCode=0&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true) · ortopedia, prótesis, audífonos y otras ayudas, USD | 60 |
| `hs_8543` | [UN Comtrade 8543](https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2024&cmdCode=8543&flowCode=M&partnerCode=0&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true) · aparatos eléctricos con función propia sin otra clasificación en el capítulo, USD | 60 |
| `oecd` | [OCDE SHA HC52](https://sdmx.oecd.org/public/rest/data/OECD.ELS.HD,DSD_SHA@DF_SHA,1.1/.A.EXP_HEALTH.USD_PPP_PS._T._Z.HC52._T._T._Z._Z.V?startPeriod=2020&endPeriod=2025&format=csvfile) · gasto en aparatos terapéuticos y otros bienes médicos duraderos, USD PPA por habitante a precios corrientes | 35 |

**Banco Mundial.** El adaptador consulta la [API de indicadores](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581-api-basic-call-structures) y verifica la fuente WDI, el indicador y la integridad de la respuesta. El PIB es de 2025 salvo en Cuba (2020) y Emiratos Árabes Unidos (2024). La población es de 2025. El gasto sanitario corresponde a 2023 o 2024. El año de ambas series LPI es 2022 en la API, año del trabajo de campo de la edición 2023. El LPI global ya incorpora aduanas. Ponderar ambos destaca deliberadamente el despacho fronterizo y genera solapamiento.

**UN Comtrade.** La [vista previa pública](https://comtrade.un.org/es/api-docs) permite consultar sin clave hasta 500 registros. El adaptador solicita un año y un código por consulta, para todos los declarantes. Usa bienes anuales, clasificación HS, importación `M`, socio mundo `0`, segundo socio `0`, aduanas totales `C00`, transporte total `0` y `primaryValue` en USD corrientes. Rechaza respuestas posiblemente truncadas, mezcladas o duplicadas. Identifica países por `reporterISO`, ya que algunos códigos numéricos de Comtrade difieren de los territoriales. Los 180 importes de esta edición usan H6. Algunos importes son agregaciones de subpartidas realizadas por la ONU. La valoración puede variar entre CIF y FOB.

**OCDE.** El adaptador usa la [API SDMX](https://www.oecd.org/en/data/insights/data-explainers/2024/09/api.html), cuentas de salud, función HC52, todos los esquemas de financiación y proveedores. Hay 6 valores de 2025, 28 de 2024 y uno de 2023. Se conserva el dato como contexto sin darle peso, dada su cobertura. La marca P indica provisionalidad, B ruptura de serie y D diferencia de definición. Los indicadores en paridad de poder adquisitivo no se suman a los importes de comercio.

### Datos ausentes

La consulta produjo **535 valores de 585 posibles**, con 50 ausencias y ningún fallo de descarga. En 2024 faltan las tres partidas para Cuba, Emiratos Árabes Unidos, Haití, Venezuela y Vietnam. Ecuador y Pakistán carecen de ambos LPI. Hong Kong carece de gasto sanitario como porcentaje del PIB. La OCDE no aporta HC52 para otros 30 registros de la matriz.

- Un **cero comunicado** es válido. Un valor ausente figura como **«no consta»** en la tabla y en los CSV. Internamente se representa con `None` o `null`.
- Si falta un criterio con peso positivo, el mercado queda sin puntuación y sin puesto en ese perfil. El programa no rellena ausencias ni redistribuye su peso entre las demás variables. Hong Kong puede clasificarse en robótica y dispositivos porque esos perfiles dan peso cero al gasto sanitario.
- La suma de importaciones de un perfil exige todas sus partidas. Si falta alguna, también figura «no consta». No se mezclan años de comercio ni se sustituyen compras por exportaciones espejo.

## Construcción del índice

### Pesos de partida

Cada fila de la tabla expresa porcentajes. El valor cero excluye el criterio del perfil.

| Perfil | PIB/hab. | 65+ | Salud | Aduanas | LPI global | 847950 | 9021 | 8543 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| General | 20 | 10 | 10 | 10 | 5 | 18 | 17 | 10 |
| Robótica | 25 | 0 | 0 | 12 | 8 | 55 | 0 | 0 |
| Tecnología asistiva | 15 | 20 | 15 | 6 | 4 | 0 | 40 | 0 |
| Dispositivos inteligentes | 30 | 0 | 0 | 15 | 10 | 0 | 0 | 45 |

En el perfil general, las compras internacionales reciben un 45 % y la capacidad de compra un 20 %. La partida 8543 recibe menos peso que las otras dos por su escasa especificidad. Robótica prima las importaciones de maquinaria. Tecnología asistiva reserva un 35 % conjunto al envejecimiento y al esfuerzo sanitario. Dispositivos concede más importancia a la renta y la distribución. Son hipótesis de priorización que la empresa debe adaptar a su cartera.

### Cálculo reproducible

1. Para cada indicador se ordenan de menor a mayor todas las observaciones válidas del universo, incluida España, aunque a un mercado le falte otra variable. El sentido favorable siempre es ascendente. Se usan **percentiles** para limitar la influencia de magnitudes extremas y comparar escalas distintas.
2. Si hay `n` observaciones válidas y el rango ascendente medio en caso de empate es `r`, el percentil es `100 × (r − 1) / (n − 1)`. Si hay menos de dos observaciones no se calcula. Si todos empatan y hay al menos dos, todos reciben 50.
3. Para cada perfil, el peso de importaciones se divide entre sus códigos en proporción a `share`. Se normalizan los pesos activos para que sumen 1. El **índice** es `Σ(peso normalizado × percentil)`, entre 0 y 100. Cada partida entra por separado. La suma de importaciones que se muestra en el gráfico sirve para medir el volumen.
4. Se ordenan los destinos por índice descendente redondeado a ocho decimales. El puesto es uno más el número de destinos con puntuación superior. Los empates comparten puesto y se muestran por ISO3. España tiene puntuación de referencia y queda fuera de esta ordenación.

### Sensibilidad de ±20 %

Se modifica un solo peso efectivo cada vez, multiplicándolo por 0,8 o 1,2. Se vuelven a dividir **todos** los pesos por la nueva suma. Un peso base del 20 % que aumenta un 20 % relativo pasa a `24 / 104 = 23,08 %`. La muestra, los percentiles y las condiciones de cobertura permanecen fijos. Cuando hay varias partidas, se añaden dos escenarios sobre el bloque `imports` completo que conservan las proporciones internas.

En el perfil general se prueban ocho pesos individuales en dos sentidos y dos cambios de bloque. Al reducir el bloque comercial, su peso final es 39,56 % y la India baja del puesto 31 al 34. Al aumentarlo, llega a 49,54 % y la India sube al 26. Las diferencias de puesto ayudan a identificar decisiones que dependen de las prioridades de la empresa.

![Variación de las posiciones globales](docs/charts/general/sensibilidad.svg)

### Límites de interpretación

- Los percentiles miden posición relativa y pierden información sobre la distancia económica entre países. Cambiar el universo puede cambiar el índice de los demás mercados.
- La renta media, el envejecimiento y el gasto agregado son aproximaciones. El porcentaje de mayores no informa por sí solo del número de pacientes. La logística refleja percepciones y no mide la ruta concreta desde España ni sus costes.
- Las partidas no delimitan exactamente el mercado de la empresa. En particular, 8543 incluye aparatos ajenos a los dispositivos inteligentes, y algunos dispositivos se clasifican en otras partidas. El código 847950 tampoco abarca todos los tipos de robot.
- Las compras desde el mundo pueden incluir reexportaciones. Faltan producción local, márgenes, competencia, crecimiento, aranceles específicos, tipos de cambio y condiciones de acceso del producto. Un alto índice no garantiza ventas.
- Los años difieren entre series y las API pueden revisar cifras. La exclusión de casos incompletos puede favorecer mercados con más capacidad estadística. Los escenarios no constituyen intervalos de confianza ni exploran todas las combinaciones simultáneas de pesos.

## Reproducir y actualizar

Se recomienda Python 3.12. También se ha probado con Python 3.9.6. PyYAML es la única dependencia externa de Python. El navegador usa HTML, CSS, JavaScript y SVG locales.

Desde la carpeta que contiene este README, en macOS o Linux, ejecuta lo siguiente.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m mercados
python -m unittest discover -s tests -v
```

En PowerShell crea el entorno con `py -m venv .venv` y actívalo con `.\.venv\Scripts\Activate.ps1`. Los comandos con `python` son iguales una vez activo el entorno.

- **Recalcular sin red** con `python -m mercados`. El comando usa las observaciones guardadas en `data/`, conserva las fechas originales y vuelve a generar los CSV, los SVG y `docs/data.js`.
- **Consultar de nuevo las API** con `python -m mercados --refresh`. El año de comercio y la ventana permanecen como se indique en el YAML. Se aplican pausas y reintentos. Si una petición falla, se conserva la edición anterior y el proceso devuelve un error. Las respuestas válidas con datos ausentes se aceptan.
- **Aceptar una actualización incompleta** con `python -m mercados --refresh --allow-partial`. Esta opción sustituye también los datos previos de las consultas fallidas por «no consta» y deja un aviso en el panel. Comprueba los recuentos antes de publicar.
- **Compartir el panel como un solo archivo** con `python -m mercados.portable Atlas.html` después de generar los datos. El archivo incluye CSS, JavaScript, CSV y gráficos descargables de esa edición.
- **Servir una copia local** con `python -m http.server 8000 --bind 127.0.0.1 --directory docs`. Abre [el servidor local](http://127.0.0.1:8000/). También puedes abrir directamente `docs/index.html`.

### Cambiar mercados, pesos o partidas

Edita [config/model.yaml](config/model.yaml). Cada perfil admite los seis campos de `weights`. Los pesos relativos se normalizan automáticamente y deben ser finitos y no negativos, con al menos uno positivo. La clave `general` incluye todos los códigos. Los demás perfiles incluyen los de su sector.

```yaml
# Entrada dentro de hs
"8479.50":
  label: Robots industriales
  sector: robotica
  share: 18
```

Usa comillas, dos, cuatro o seis cifras y un `share` positivo. El programa elimina los puntos y rechaza códigos repetidos o solapados, como 8479 junto con 847950. Al añadir otra partida a un sector, su `share` reparte el bloque de importaciones con las demás. Si quitas el último código de un sector, retira también su perfil. Al cambiar una partida, revisa su definición y la revisión HS de los declarantes.

Para cambiar el universo modifica [config/markets.csv](config/markets.csv) con ISO3, ISO2, nombre y región. Los cambios de pesos, etiquetas y subconjuntos de la instantánea pueden recalcularse sin red. Añadir un nuevo mercado o código, o cambiar los años, requiere `--refresh`. Guarda los JSON, la configuración y las salidas juntos para mantener la trazabilidad.

## Archivos y auditoría

| Ruta | Contenido |
|---|---|
| [docs/markets.csv](docs/markets.csv) | Una fila por mercado. Variables originales con año, URL, fecha de consulta UTC, estado y, si procede, percentil, revisión HS, código del declarante o marca OCDE. |
| [docs/sensitivity.csv](docs/sensitivity.csv) | Una fila por perfil, mercado y escenario. En esta edición son 2.990 filas de datos. Incluye pesos como fracciones, índices, puestos y `places_gained = rank_base − rank_new`. Un signo positivo indica mejora. |
| [docs/charts/](docs/charts/) | Dos SVG por perfil. Los diez primeros por índice y los diez con mayor amplitud de puestos. |
| [docs/index.html](docs/index.html) | Panel para GitHub Pages con estilos, código y datos locales. No consulta API desde el navegador. |
| [data/](data/) | Observaciones extraídas y normalizadas por proveedor, incluida la URL original. Permiten reproducir el corte aunque el proveedor revise la serie. |
| [mercados/](mercados/) y [tests/](tests/) | Adaptadores, cálculo, exportación y pruebas sin acceso a red. |

Los CSV usan UTF-8 con marca de orden de bytes, coma como separador y punto decimal. Para auditar un dato como `hs_9021`, abre `hs_9021_source_url` y busca el país por ISO3. Comprueba `hs_9021_year` y `hs_9021_retrieved`. La URL puede ser común a varios mercados porque se consulta la serie completa. `ok` identifica una observación, `missing` una consulta correcta sin dato y `error` una consulta fallida sin fecha de recuperación. En el panel y los CSV, tanto los valores ausentes como los puestos que no corresponden figuran como «no consta».

Los campos derivados `<perfil>_score`, `_rank`, `_best`, `_worst`, `_imports` y los percentiles se reconstruyen con las columnas originales, sus enlaces y el YAML. No existe una serie externa para estos cálculos propios. El panel redondea únicamente para presentación.

## Publicación y actualización en GitHub Pages

El [flujo de GitHub Actions](.github/workflows/pages.yml) permite publicar la carpeta `docs/` y conservar las distintas ediciones en el historial de la rama `main`. El origen de Pages debe ser **GitHub Actions** en *Settings → Pages → Build and deployment*. [Guía de GitHub Pages](https://docs.github.com/es/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

| Inicio del flujo | Comportamiento |
|---|---|
| Cambio en `main` | Reconstruye y valida los ficheros con la instantánea del repositorio. |
| Día 1 de cada mes a las 05:17 UTC | Consulta las tres API públicas, actualiza el índice, comprueba los resultados, conserva los cambios en Git y publica la nueva edición. |
| *Actions → Atlas · Actualizar y publicar → Run workflow* | Permite volver a publicar la instantánea guardada o marcar la opción de consulta de las API para adelantar la actualización mensual. |

Para reproducir el ciclo mensual localmente, ejecuta `python -m mercados.monthly`, `python -m mercados`, `python -m unittest discover -s tests -v` y `python -m mercados.verify` desde la raíz. Este ciclo mueve el año final de WDI y OCDE hasta el último año natural cerrado. Para el comercio busca un único año más reciente con al menos tantos mercados que tengan la cesta HS completa como en la edición anterior. Si ninguno alcanza ese umbral, vuelve a consultar el año anterior de referencia. Los pesos se conservan. Para mantener los años fijos en una reproducción puntual, utiliza `python -m mercados --refresh`.

La actualización conserva las ausencias legítimas. Si falla una API, se vacía una serie ponderada, un perfil queda sin destinos clasificables, los archivos no coinciden con la instantánea o falla una prueba, la ejecución se detiene antes de publicar. Los cambios validados se guardan mediante el token automático del repositorio. En el historial de `main` se pueden comparar las versiones de `config/model.yaml`, `data/` y `docs/` o recuperar una edición completa. Las tablas de resultados escritas en este README describen el corte inicial del 12 de diciembre de 2026. El panel y sus descargas reflejan la última ejecución publicada.

El calendario se ejecuta en GitHub aunque el ordenador esté apagado. Puede haber retrasos por carga del servicio. GitHub puede desactivar los flujos programados de repositorios públicos tras 60 días sin actividad. Consulta el [funcionamiento de los eventos programados](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
