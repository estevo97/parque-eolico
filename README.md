# Issue 1 – Configuración do clúster Cassandra

## 1. Obxectivo

Configurar un clúster Cassandra 4.1 con tres nodos e un servizo Python, utilizando Docker Compose.

## 2. Configuración do clúster

O clúster está formado por tres nodos:

- `cassandra1`
- `cassandra2`
- `cassandra3`

Os tres pertencen ao clúster `ParqueEolicoCluster` e ao centro de datos `datacenter1`.

A comprobación con `nodetool status` permite verificar que os tres nodos están activos (`UN`).

![Estado dos tres nodos Cassandra](docs/img/issue1_cap1.png)

## 3. Creación do keyspace

Creouse o keyspace `parque_eolico` mediante o ficheiro `cql/schema.cql`, utilizando:

- Estratexia de replicación: `NetworkTopologyStrategy`.
- Factor de replicación: `3`.
- Centro de datos: `datacenter1`.

A configuración comprobouse mediante `DESCRIBE KEYSPACE parque_eolico`.

![Configuración do keyspace](docs/img/issue1_cap3.png)

## 4. Proba de datos

Mediante o ficheiro `cql/test_persistence.cql` creouse a táboa `test_persistencia` e inseriuse un rexistro de proba.

A consulta `SELECT` confirmou que o dato foi almacenado e recuperado correctamente.

![Resultado da consulta de datos](docs/img/issue1_cap2.png)

## 5. Contedores Docker

Comprobouse que os servizos do proxecto están en execución mediante `docker compose ps`.

![Estado dos contedores Docker](docs/img/issue1_cap4.png)

## 6. Conclusión

A configuración permite executar un clúster Cassandra de tres nodos, cun keyspace replicado nos tres nodos e unha táboa na que se poden inserir e consultar datos.

# 2. Deseño do modelo de datos

Deseñáronse catro táboas en Cassandra, cada unha orientada a unha consulta:

- `lecturas_aerogenerador_dia`: almacena as lecturas completas de cada aeroxerador por día.
- `energia_aerogenerador_dia`: almacena os datos de potencia necesarios para calcular a enerxía diaria.
- `alarmas_dia`: almacena unicamente as lecturas en estado de alarma.
- `ultima_lectura_aerogenerador`: conserva a última lectura de cada aeroxerador.

As táboas de lecturas e enerxía comparten parte da información. Esta duplicación é intencionada e responde ao modelo de deseño de Cassandra, no que as táboas se adaptan ás consultas que deben resolver. Así evítase recuperar información innecesaria e mellórase a eficiencia das lecturas.

# 3. Carga de datos e consultas

Implementáronse scripts Python para cargar en Cassandra as lecturas xeradas no ficheiro CSV e executar as consultas necesarias para a monitorización do parque.

A carga inclúe a conversión dos tipos de datos e a inserción dos rexistros nas táboas correspondentes, actualizando tamén a última lectura de cada aeroxerador.

As consultas permiten recuperar as lecturas por día, calcular a enerxía producida, consultar as alarmas e obter a última lectura de cada aeroxerador.

A enerxía diaria calcúlase sumando a potencia de cada intervalo de dez minutos multiplicada por \(10/60\), obtendo o resultado en kWh.

# 4. Probas e conclusión

Realizáronse comprobacións para verificar a correcta carga dos datos, o funcionamento das consultas, o cálculo da enerxía e o almacenamento das alarmas e das últimas lecturas.

O sistema permite almacenar e consultar de forma distribuída a información dos aeroxeradores mediante un clúster Cassandra de tres nodos.

## Consultas a Cassandra

O ficheiro `src/consultas.py` contén as funcións necesarias para conectarse ao clúster Cassandra e realizar consultas sobre os datos almacenados no keyspace `parque_eolico`.

A función `conectar()` establece a conexión co clúster a través do porto 9042 e selecciona o keyspace do proxecto. Devolve o obxecto do clúster e a sesión, que se empregará para executar as consultas CQL.

O ficheiro tamén incluirá as funcións correspondentes ás catro consultas principais do proxecto:

- **Lecturas por aeroxerador e día:** recuperar as medicións dun aeroxerador nunha data determinada.
- **Enerxía diaria:** calcular a enerxía producida por un aeroxerador ao longo dun día a partir das lecturas de potencia.
- **Alarmas por día:** consultar os rexistros que presentan estado de alarma nunha data determinada.
- **Última lectura:** recuperar a medición máis recente de cada aeroxerador.

### Cálculo da enerxía diaria

A función `calcular_enerxia_diaria()` calcula a enerxía total producida por un aeroxerador nun día. Para iso, consulta as lecturas de potencia almacenadas en Cassandra e suma a enerxía correspondente a cada intervalo de 10 minutos.

Cada lectura de potencia (kW) multiplícase por \(10/60\) horas, obtendo a enerxía en kWh. Finalmente, acumúlanse os resultados para obter a produción enerxética diaria.

### Consulta de alarmas diarias

A función `consultar_alarmas_diarias()` permite recuperar todas as alarmas rexistradas nun día concreto. Consulta a táboa `alarmas_dia` e devolve os rexistros ordenados cronoloxicamente.

### Consulta das últimas lecturas

A función `consultar_ultimas_lecturas()` recupera a última lectura almacenada de cada aeroxerador. Para iso, consulta a táboa `ultima_lectura_aerogenerador`, que mantén un rexistro actualizado por cada máquina.

### Carga de datos en Cassandra

Executouse o script `carga.py` para importar as lecturas do ficheiro CSV nas catro táboas de Cassandra. A carga completouse correctamente, procesando 12.096 lecturas, inserindo 105 alarmas e actualizando os rexistros dos 12 aeroxeradores.

![Resumo da carga](docs/img/issue4_cap1.png)

Comprobouse tamén que o número de rexistros almacenados coincide co esperado: 12.096 en `lecturas_aerogenerador_dia`, 12.096 en `energia_aerogenerador_dia`, 105 en `alarmas_dia` e 12 en `ultima_lectura_aerogenerador`.

![Comprobación dos rexistros](docs/img/issue4_cap2.png)

### Consulta de lecturas dun aeroxerador

A función `consultar_lecturas_aeroxerador()` recupera todas as lecturas dun aeroxerador nun día determinado, ordenadas da máis recente á máis antiga. Comprobouse o seu funcionamento con MB-01 o 16/07/2027, obtendo as 144 lecturas esperadas.

![Consulta de lecturas](docs/img/issue4_cap3.png)

### Comprobación do cálculo da enerxía diaria

Probouse a función `calcular_enerxia_diaria()` con MB-01 o 16/07/2027, obtendo unha produción diaria de **45.816,63 kWh**.

![Cálculo da enerxía diaria](docs/img/issue4_cap4.png)

### Comprobación das alarmas diarias

Verificouse a consulta de alarmas para o 16/07/2027. Recuperáronse 12 rexistros, todos co estado `alarma` e ordenados cronoloxicamente.

![Consulta de alarmas](docs/img/issue4_cap5.png)

### Comprobación das últimas lecturas

Finalmente, comprobouse que a función `consultar_ultimas_lecturas()` devolve unha lectura por cada un dos 12 aeroxeradores. Todas corresponden ao último intervalo rexistrado, o 22/07/2027 ás 23:50.

![Últimas lecturas dos aeroxeradores](docs/img/issue4_cap6.png)

# Issue 5 – Niveles de consistencia y pruebas de tolerancia a fallos

## Niveles de consistencia

Antes de modificar el código, estudié los niveles de consistencia ONE, QUORUM y ALL para entender las diferencias entre ellos.

Como nuestro clúster tiene tres nodos y un factor de replicación de 3, tenemos la siguiente situación:

| Nivel  | Réplicas necesarias | Fallos de nodos que tolera |
| ------ | ------------------: | -------------------------: |
| ONE    |                   1 |                          2 |
| QUORUM |                   2 |                          1 |
| ALL    |                   3 |                          0 |

Decidí utilizar QUORUM tanto para escribir como para leer las lecturas y las alarmas. También utilicé este nivel para las operaciones relacionadas con la energía y las últimas lecturas.

Elegí QUORUM porque uno de los requisitos del proyecto es que el sistema siga funcionando si falla un servidor. Con este nivel necesito que respondan dos de las tres réplicas, por lo que puedo continuar trabajando aunque un nodo esté caído.

Además, al utilizar QUORUM tanto en la escritura como en la lectura, al menos una de las réplicas que responde a la consulta coincide con alguna de las que confirmó la escritura.

## Modificaciones en el código

Primero comprobé que podía conectarme a Cassandra desde el contenedor de Python.

![Conexión con Cassandra](docs/img/issue5_cap2.png)

Después modifiqué `src/carga.py` para asignar el nivel QUORUM a las cinco operaciones de escritura.

![Configuración de las escrituras](docs/img/issue5_cap4.png)

También modifiqué `src/consultas.py`, utilizando `SimpleStatement` para asignar QUORUM a las cuatro consultas del proyecto.

![Configuración de las lecturas](docs/img/issue5_cap5.png)

Por último, creé el fichero `src/pruebas_consistencia.py` para poder realizar pruebas desde Python utilizando diferentes niveles de consistencia.

El script recibe tres parámetros:

- Nivel de consistencia: ONE, QUORUM o ALL.
- Identificador del aerogenerador.
- Fecha de las lecturas.

Por ejemplo:

```bash
docker compose exec python-app python src/pruebas_consistencia.py QUORUM MB-01 2027-07-16
```

De esta forma puedo realizar diferentes pruebas sin tener que modificar el código.

## Pruebas de tolerancia a fallos

Antes de detener ningún nodo, ejecuté el script con QUORUM y comprobé que recuperaba correctamente las 144 lecturas diarias del aerogenerador MB-01.

### Primera prueba: un nodo detenido

Detuve el nodo `cassandra3`.

```bash
docker compose stop cassandra3
```

Comprobé el estado del clúster:

```bash
docker compose exec cassandra1 nodetool status parque_eolico
```

Con los otros dos nodos operativos, ejecuté la consulta utilizando QUORUM.

```bash
docker compose exec python-app python src/pruebas_consistencia.py QUORUM MB-01 2027-07-16
```

La consulta funcionó correctamente y recuperé las 144 lecturas.

Esto ocurrió porque QUORUM necesita dos réplicas y todavía tenía dos disponibles.

### Segunda prueba: dos nodos detenidos

Sin volver a arrancar `cassandra3`, detuve también `cassandra2`.

```bash
docker compose stop cassandra2
```

Comprobé que únicamente quedaba operativo `cassandra1`.

En la siguiente captura se puede ver el resultado de la primera prueba y cómo quedó el clúster después de detener el segundo nodo.

![Pruebas con uno y dos nodos detenidos](docs/img/issue5_cap9.png)

Esta vez ejecuté la consulta utilizando ALL.

```bash
docker compose exec python-app python src/pruebas_consistencia.py ALL MB-01 2027-07-16
```

En el primer intento apareció un error `NoHostAvailable` que contenía una excepción `Unavailable`.

No estaba controlando este tipo de error en el script, por lo que modifiqué el código para poder mostrar la causa del fallo y el número de réplicas necesarias y disponibles.

Volví a ejecutar el comando y obtuve el siguiente resultado:

![Resultado de la prueba con ALL](docs/img/issue5_cap11.png)

La consulta falló, tal y como esperaba, porque ALL necesita tres réplicas y solamente tenía una disponible.

### Comparación de los resultados

| Nodos detenidos | Nivel  | Réplicas necesarias | Réplicas disponibles | Resultado                   |
| --------------: | ------ | ------------------: | -------------------: | --------------------------- |
|               1 | QUORUM |                   2 |                    2 | Correcto: 144 lecturas      |
|               2 | ALL    |                   3 |                    1 | Fallo por falta de réplicas |

## Recuperación del clúster

Una vez terminadas las pruebas, volví a arrancar los nodos.

```bash
docker compose start cassandra2
```

Esperé a que estuviera operativo y después arranqué el tercero.

```bash
docker compose start cassandra3
```

Comprobé mediante `nodetool status` que los tres nodos volvían a estar en estado UN.

![Recuperación del clúster](docs/img/issue5_cap12.png)

Volví a ejecutar la consulta con QUORUM y recuperé nuevamente las 144 lecturas.

![Consulta después de recuperar los nodos](docs/img/issue5_cap13.png)

## 6. Comprobaciones finales

Para asegurarme de que las modificaciones no afectaban al funcionamiento de las consultas, ejecuté:

```bash
docker compose exec -e CASSANDRA_HOST=cassandra1 python-app python src/consultas.py
```

Los resultados fueron los siguientes:

| Consulta                  | Resultado          |
| ------------------------- | ------------------ |
| Lecturas diarias de MB-01 | 144 lecturas       |
| Energía diaria de MB-01   | 45.816,63 kWh      |
| Alarmas del 16/07/2027    | 12 alarmas         |
| Últimas lecturas          | 12 aerogeneradores |

![Consulta de lecturas](docs/img/issue5_cap14.1.png)

![Energía, alarmas y últimas lecturas](docs/img/issue5_cap14.2.png)

También comprobé el número de registros almacenados en las cuatro tablas mediante consultas `COUNT(*)` con QUORUM.

| Tabla                        | Registros esperados | Registros obtenidos |
| ---------------------------- | ------------------: | ------------------: |
| lecturas_aerogenerador_dia   |              12.096 |              12.096 |
| energia_aerogenerador_dia    |              12.096 |              12.096 |
| alarmas_dia                  |                 105 |                 105 |
| ultima_lectura_aerogenerador |                  12 |                  12 |

![Recuento de registros](docs/img/issue5_cap15.png)

Cassandra mostró una advertencia por realizar consultas de recuento sin utilizar la clave de partición. Aun así, pude obtener los resultados correctamente.

Por último, comprobé que el número de alarmas del CSV coincidía con el almacenado en Cassandra.

![Recuento de alarmas del CSV](docs/img/issue5_cap16.png)
# Issue 3 – Modelos de Cassandra

## Diseño del modelo de datos en Cassandra

### 1. Justificación de las claves de partición y las columnas de agrupación

El modelo de datos se ha diseñado teniendo en cuenta las consultas que se necesitan realizar sobre la información del parque eólico. En Cassandra, la clave de partición determina cómo se distribuyen los datos entre los nodos, mientras que las columnas de agrupación permiten ordenar e identificar las filas dentro de cada partición.

Se ha buscado que las particiones tengan un tamaño limitado, evitando que crezcan indefinidamente a medida que se generan nuevas lecturas.


#### Tabla `lecturas_aerogenerador_dia`

Esta tabla almacena todas las lecturas de cada aerogenerador, organizadas por día.

- **Clave de partición:** `(aerogenerador_id, dia)`.
- **Columna de agrupación:** `data_hora`, ordenada de forma descendente (`DESC`).

La clave de partición combina el identificador del aerogenerador con el día de la lectura. De esta manera, cada aerogenerador tiene una partición diferente para cada día.

La columna `data_hora` permite ordenar cronológicamente las lecturas dentro de esa partición, mostrando primero las más recientes.

Según el contrato, cada aerogenerador genera una lectura cada 10 minutos, por lo que se almacenan 144 lecturas diarias por aerogenerador.

**Crecimiento de las particiones:** al cabo de un año, cada partición seguirá teniendo como máximo 144 filas, ya que cada día genera una partición nueva. Para los 12 aerogeneradores se crearán 4.380 particiones al año (12 × 365).

#### Tabla `energia_aerogenerador_dia`

Esta tabla almacena las lecturas de potencia necesarias para realizar consultas y calcular la energía generada por cada aerogenerador.

- **Clave de partición:** `(aerogenerador_id, dia)`.
- **Columna de agrupación:** `data_hora`.

Se utiliza la misma estrategia que en la tabla de lecturas: cada partición corresponde a un aerogenerador y a un día concreto.

Esta decisión permite consultar de forma independiente las potencias registradas por cada aerogenerador durante un día, sin tener que recorrer todas las lecturas del parque.

**Crecimiento de las particiones:** cada partición contiene 144 filas como máximo, una por cada intervalo de 10 minutos. En un año se generan también 4.380 particiones para el conjunto de los 12 aerogeneradores.

#### Tabla `alarmas_por_dia`

Esta tabla almacena únicamente las lecturas cuyo estado es de alarma.

- **Clave de partición:** `dia`.
- **Columnas de agrupación:** `data_hora` y `aerogenerador_id`.

La clave de partición es el día, de modo que todas las alarmas registradas durante una misma jornada quedan agrupadas en una partición.

Se utilizan dos columnas de agrupación porque varios aerogeneradores pueden generar una alarma en el mismo instante. `data_hora` identifica el momento de la lectura y `aerogenerador_id` permite distinguir qué aerogenerador ha generado la alarma.

Las filas se ordenan por fecha y hora de forma ascendente (`ASC`).

Según el generador, aproximadamente el 1 % de las lecturas tienen una temperatura de alarma. Como el parque genera 1.728 lecturas diarias, se esperan aproximadamente 17,28 lecturas con temperatura de alarma al día. El número de estados `alarma` puede ser algo inferior porque un aerogenerador parado no recibe ese estado, aunque tenga una temperatura elevada.

**Crecimiento de las particiones:** se espera almacenar aproximadamente 17 lecturas de alarma por partición y día. En un año se crearán 365 particiones. Como límite teórico, una partición podría llegar a contener las 1.728 lecturas del parque de un día si todas fueran alarmas. En cualquier caso, la partición queda limitada a un único día y no acumula las alarmas de todo el año.

#### Tabla `ultima_lectura_aerogenerador`

Esta tabla almacena la última lectura conocida de cada aerogenerador.

- **Clave de partición:** `aerogenerador_id`.
- **Columnas de agrupación:** no tiene.

Cada aerogenerador dispone de una única fila, que se actualiza cuando llega una nueva lectura. De esta forma, se puede consultar rápidamente el último estado conocido de cualquier aerogenerador.

**Crecimiento de las particiones:** cada partición contiene una única fila por aerogenerador, independientemente del tiempo que lleve funcionando el parque. Por tanto, se mantienen 12 particiones con una fila cada una.


### 3. Conversión de los campos del contrato a tipos CQL

Los campos del contrato de datos se han convertido a tipos compatibles con Cassandra (CQL), teniendo en cuenta el tipo de información que almacena cada uno.

| Campo del contrato | Tipo CQL | Justificación |
|---|---|---|
| `aerogenerador_id` | `TEXT` | Almacena identificadores alfanuméricos como MB-01. |
| `data_hora` | `TIMESTAMP` | Representa la fecha y hora de cada lectura. |
| `vento_ms` | `DECIMAL` | Permite almacenar velocidades con decimales. |
| `direccion_graos` | `INT` | Almacena grados enteros entre 0 y 359. |
| `potencia_kw` | `DECIMAL` | Permite almacenar potencias con decimales. |
| `rotor_rpm` | `DECIMAL` | Permite almacenar revoluciones por minuto con decimales. |
| `temp_xerador_c` | `DECIMAL` | Permite almacenar temperaturas con decimales. |
| `estado` | `TEXT` | Almacena valores como `ok`, `alarma` y `parado`. |

Además, se incorpora el campo `dia`, de tipo `DATE`, que se obtiene a partir de `data_hora`. Este campo no forma parte del contrato original, sino que se deriva de la fecha de la lectura y se utiliza para organizar las particiones diarias.

No todas las tablas almacenan todos los campos del contrato. Cada una conserva únicamente los datos necesarios para responder a las consultas previstas. Por ejemplo, `energia_aerogenerador_dia` almacena la potencia y el momento de cada lectura, mientras que `ultima_lectura_aerogenerador` conserva los datos de la última lectura recibida.


## Issue #6 — Recuperación dun nodo e verificación dos datos

### Obxectivo

Comprobar que o clúster Cassandra pode continuar recibindo escrituras cando un dos seus nodos está apagado e que, unha vez reincorporado, recupera os datos que non recibiu durante a súa ausencia.

### Procedemento experimental

**1. Comprobación inicial do clúster**

Iniciouse o clúster cos tres nodos activos. Mediante `nodetool status` comprobouse que todos estaban en estado `UN` (*Up/Normal*).

![Estado inicial do clúster](docs/img/issue6_cap2.png)

**2. Apagado dun nodo**

Detívose o nodo `cassandra3` mediante:

```bash
docker compose stop cassandra3
```

Comprobouse que os outros dous nodos permanecían activos e que o terceiro estaba indispoñible.

![Clúster con cassandra3 apagado](docs/img/issue6_cap3.png)

**3. Xeración de novas lecturas**

Xeráronse lecturas sintéticas correspondentes ao día `2027-07-23`, utilizando o xerador do proxecto:

```bash
python src/generador_lecturas.py --dias 1 --data-inicio 2027-07-23 --saida src/lecturas_issue6.csv
```

Obtivéronse un total de **1.728 lecturas**, distribuídas entre os 12 aeroxeradores, con 144 lecturas por aeroxerador.

![Xeración das novas lecturas](docs/img/issue6_cap1.png)

**4. Carga dos datos co terceiro nodo apagado**

Cargáronse as novas lecturas mediante:

```bash
python src/carga.py src/lecturas_issue6.csv
```

A carga completouse correctamente utilizando nivel de consistencia `QUORUM` nas operacións de escritura.

Dado que o factor de replicación do keyspace é 3, eran necesarias dúas respostas para confirmar cada escritura. Polo tanto, os dous nodos dispoñibles puideron aceptar as operacións mentres `cassandra3` permanecía apagado.

![Carga correcta das lecturas](docs/img/issue6_cap4.png)

**5. Recuperación do terceiro nodo**

Reiniciouse `cassandra3`:

```bash
docker compose start cassandra3
```

Mediante `nodetool status` comprobouse que os tres nodos volvían estar en estado `UN`.

![Estado final dos tres nodos e comprobación das operacións de rede](docs/img/issue6_cap5.png)

**6. Sincronización das réplicas**

Executouse unha reparación sobre a táboa de lecturas desde `cassandra3`:

```bash
docker compose exec cassandra3 nodetool repair parque_eolico lecturas_aerogenerador_dia
```

A operación finalizou correctamente (`Repair completed successfully`). Tratouse dunha reparación incremental, segundo indicou a saída do comando.

### Verificación dos datos recuperados

Para comprobar a integridade dos datos consultouse a táboa `lecturas_aerogenerador_dia` mediante `cqlsh`.

Estableceuse o nivel de consistencia `ALL`:

```sql
CONSISTENCY ALL;
```

A continuación, consultouse o número de lecturas de cada aeroxerador para o día `2027-07-23`, utilizando a súa clave de partición (`aerogenerador_id`, `dia`).

Os resultados foron os seguintes:

| Aeroxerador | Lecturas |
|---|---:|
| MB-01 | 144 |
| MB-02 | 144 |
| MB-03 | 144 |
| MB-04 | 144 |
| MB-05 | 144 |
| MB-06 | 144 |
| MB-07 | 144 |
| MB-08 | 144 |
| MB-09 | 144 |
| MB-10 | 144 |
| MB-11 | 144 |
| MB-12 | 144 |
| **Total** | **1.728** |

As consultas completáronse correctamente con consistencia `ALL`, polo que foi necesaria a resposta das tres réplicas para cada partición consultada.

![Verificación das lecturas de MB-01](docs/img/issue6_cap7.png)

![Verificación das lecturas de MB-11 e MB-12](docs/img/issue6_cap8.png)

### Mecanismos de recuperación: Hinted Handoff e Repair

Cassandra dispón de mecanismos para afrontar a indispoñibilidade temporal dos nodos:

- **Hinted Handoff:** mecanismo automático mediante o cal un nodo pode gardar temporalmente información sobre escrituras que non puido entregar a unha réplica indispoñible. Cando esa réplica volve estar dispoñible, Cassandra pode reproducir esas escrituras pendentes. Neste experimento non se comprobou directamente a reprodución de hints, polo que non se pode afirmar que fose o mecanismo que recuperou efectivamente os datos.
- **Repair:** mecanismo que compara e sincroniza as réplicas para detectar e corrixir diferenzas nos datos. Neste experimento executouse expresamente mediante `nodetool repair` sobre a táboa `lecturas_aerogenerador_dia`, e a operación finalizou correctamente.

### Conclusión

O experimento demostrou que o clúster Cassandra puido continuar aceptando escrituras con dous nodos dispoñibles, utilizando consistencia `QUORUM`.

Tras reincorporar `cassandra3` e executar a reparación, verificouse que as tres réplicas podían responder ás consultas con consistencia `ALL`. As 12 particións do día `2027-07-23` devolveron 144 lecturas cada unha, acadando un total de 1.728 lecturas.

Polo tanto, comprobouse que o clúster mantivo a capacidade de escritura durante a indispoñibilidade dun nodo e que, tras a súa reincorporación e sincronización, os datos estaban dispoñibles nas tres réplicas.

## Crecemento do clúster Cassandra (3 a 4 nodos)

### Obxectivo

Ampliar o clúster Cassandra de tres a catro nodos sen deter os nodos existentes, comprobar a incorporación do novo nodo e a redistribución dos datos, e verificar que as consultas da aplicación seguen funcionando correctamente.

### Procedemento realizado

**1. Estado inicial**

Iniciouse o clúster orixinal de tres nodos e comprobouse o seu estado mediante:

```bash
docker compose exec cassandra1 nodetool status
```
![Estado dos tres nodos Cassandra](docs/img/issue7_cap1.png)

Os tres nodos atopábanse en estado `UN` (*Up/Normal*).

**2. Incorporación do cuarto nodo**

Modificouse `compose.yaml` para engadir o servizo `cassandra4`, mantendo a configuración do clúster:

- Imaxe Cassandra 4.1.
- Nome do clúster: `ParqueEolicoCluster`.
- Nodo semente: `cassandra1`.
- Centro de datos: `datacenter1`.
- Rack: `rack1`.
- Volume persistente independente: `cassandra4_data`.

Validouse a configuración e iniciouse unicamente o novo servizo:

```bash
docker compose config -q
docker compose up -d cassandra4
```

Deste xeito, os tres nodos existentes permaneceron en funcionamento mentres o cuarto se incorporaba ao clúster.

**3. Comprobación da redistribución**

Consultouse o estado do clúster mediante `nodetool status`. Inicialmente, o cuarto nodo apareceu en estado `UJ` (*Up/Joining*) e, unha vez completada a incorporación, os catro nodos apareceron en estado `UN`.

Co factor de replicación 3, a propiedade efectiva dos datos quedou distribuída entre os catro nodos, con valores aproximados do 75 % por nodo.

**4. Execución de cleanup**

Unha vez completada a incorporación do cuarto nodo, executouse `nodetool cleanup` secuencialmente nos tres nodos orixinais:

```bash
docker compose exec cassandra1 nodetool cleanup
docker compose exec cassandra2 nodetool cleanup
docker compose exec cassandra3 nodetool cleanup
```

Comprobouse posteriormente o estado das tarefas de compactación en cada nodo:

```bash
docker compose exec cassandra1 nodetool compactionstats
docker compose exec cassandra2 nodetool compactionstats
docker compose exec cassandra3 nodetool compactionstats
```

![Estado dos tres nodos Cassandra](docs/img/issue7_cap3.png)

Nos tres casos obtívose:

```text
pending tasks: 0
```

Finalmente, volveuse consultar o estado do clúster e verificouse que os catro nodos continuaban en estado `UN`.

### Verificación das consultas da aplicación

Executouse o módulo `src.consultas` despois da ampliación do clúster:

```bash
python -m src.consultas
```

As catro consultas executáronse correctamente:

| Consulta | Resultado |
|---|---|
| Lecturas dun aeroxerador nun día | 144 lecturas de MB-01 o 16/07/2027 |
| Enerxía diaria producida | 45.816,63 kWh para MB-01 o 16/07/2027 |
| Alarmas diarias | 12 alarmas rexistradas o 16/07/2027 |
| Últimas lecturas | 12 rexistros, un por cada aeroxerador |

Os resultados quedaron gardados en `docs/consultas_despois.txt`.

#### Comparación dos resultados antes e despois da ampliación

Para verificar que o crecemento do clúster non alterou os datos nin o comportamento das consultas, comparáronse os resultados obtidos nesta tarefa coas evidencias recollidas durante a Issue 5, cando o clúster aínda estaba formado por tres nodos.

As capturas `issue5_cap14.1` e `issue5_cap14.2` documentan os resultados anteriores á ampliación.

![Estado dos tres nodos Cassandra](docs/img/issue7_cap5.png)

![Estado dos tres nodos Cassandra](docs/img/issue7_cap6.png)

Comprobouse que os resultados coinciden:

- As 144 lecturas de MB-01 para o 16/07/2027 presentan as mesmas marcas temporais, potencias e estados.
- A enerxía diaria mantense en 45.816,63 kWh.
- As 12 alarmas diarias son idénticas.
- As últimas lecturas dos 12 aeroxeradores coinciden.

Polo tanto, a ampliación do clúster non alterou os resultados das consultas nin a información almacenada.

### Evidencias

As capturas de pantalla e os resultados das comprobacións están almacenados no repositorio.

**Capturas desta tarefa en `docs/img/`:**

- `issue7_cap1.png`: estado inicial do clúster.
- `issue7_cap2.png`: incorporación do cuarto nodo e redistribución.
- `issue7_cap3.png`: execución de `cleanup` nos tres nodos orixinais e comprobacións posteriores.
- `issue7_cap5.png` e `issue7_cap6.png`: resultados das catro consultas da aplicación despois da ampliación.

**Evidencias anteriores da Issue 5:**

- `issue5_cap14.1` e `issue5_cap14.2`: resultados das catro consultas antes da ampliación, utilizados como referencia para a comparación. Estas capturas consérvanse na documentación da Issue 5 e non se duplican nesta sección.

**Ficheiros de resultados en `docs/`:**

- `nodetool_antes.txt`: estado inicial do clúster.
- `nodetool_despues.txt`: estado tras incorporar o cuarto nodo.
- `nodetool_final.txt`: estado final tras executar `cleanup`.
- `consultas_despois.txt`: resultados das consultas tras a ampliación.

### Conclusión

A ampliación do clúster de tres a catro nodos realizouse sen deter os nodos existentes. O novo nodo incorporouse correctamente, completouse a redistribución dos datos e executouse `cleanup` nos tres nodos orixinais sen deixar tarefas pendentes.

A comparación coas evidencias da Issue 5 confirmou que os resultados das catro consultas permanecen idénticos despois da ampliación. Así, verificouse que o crecemento do clúster mantivo a integridade dos datos e o correcto funcionamento da aplicación.
