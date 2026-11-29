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

![Estado dos tres nodos Cassandra](img/issue1_cap1.png)

## 3. Creación do keyspace

Creouse o keyspace `parque_eolico` mediante o ficheiro `cql/schema.cql`, utilizando:

- Estratexia de replicación: `NetworkTopologyStrategy`.
- Factor de replicación: `3`.
- Centro de datos: `datacenter1`.

A configuración comprobouse mediante `DESCRIBE KEYSPACE parque_eolico`.

![Configuración do keyspace](img/issue1_cap3.png)

## 4. Proba de datos

Mediante o ficheiro `cql/test_persistence.cql` creouse a táboa `test_persistencia` e inseriuse un rexistro de proba.

A consulta `SELECT` confirmou que o dato foi almacenado e recuperado correctamente.

![Resultado da consulta de datos](img/issue1_cap2.png)

## 5. Contedores Docker

Comprobouse que os servizos do proxecto están en execución mediante `docker compose ps`.

![Estado dos contedores Docker](img/issue1_cap4.png)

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

![Resumo da carga](img/issue4_cap1.png)

Comprobouse tamén que o número de rexistros almacenados coincide co esperado: 12.096 en `lecturas_aerogenerador_dia`, 12.096 en `energia_aerogenerador_dia`, 105 en `alarmas_dia` e 12 en `ultima_lectura_aerogenerador`.

![Comprobación dos rexistros](img/issue4_cap2.png)

### Consulta de lecturas dun aeroxerador

A función `consultar_lecturas_aeroxerador()` recupera todas as lecturas dun aeroxerador nun día determinado, ordenadas da máis recente á máis antiga. Comprobouse o seu funcionamento con MB-01 o 16/07/2027, obtendo as 144 lecturas esperadas.

![Consulta de lecturas](img/issue4_cap3.png)

### Comprobación do cálculo da enerxía diaria

Probouse a función `calcular_enerxia_diaria()` con MB-01 o 16/07/2027, obtendo unha produción diaria de **45.816,63 kWh**.

![Cálculo da enerxía diaria](img/issue4_cap4.png)

### Comprobación das alarmas diarias

Verificouse a consulta de alarmas para o 16/07/2027. Recuperáronse 12 rexistros, todos co estado `alarma` e ordenados cronoloxicamente.

![Consulta de alarmas](img/issue4_cap5.png)

### Comprobación das últimas lecturas

Finalmente, comprobouse que a función `consultar_ultimas_lecturas()` devolve unha lectura por cada un dos 12 aeroxeradores. Todas corresponden ao último intervalo rexistrado, o 22/07/2027 ás 23:50.

![Últimas lecturas dos aeroxeradores](img/issue4_cap6.png)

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

![Conexión con Cassandra](img/issue5_cap2.png)

Después modifiqué `src/carga.py` para asignar el nivel QUORUM a las cinco operaciones de escritura.

![Configuración de las escrituras](img/issue5_cap4.png)

También modifiqué `src/consultas.py`, utilizando `SimpleStatement` para asignar QUORUM a las cuatro consultas del proyecto.

![Configuración de las lecturas](img/issue5_cap5.png)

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

![Pruebas con uno y dos nodos detenidos](img/issue5_cap9.png)

Esta vez ejecuté la consulta utilizando ALL.

```bash
docker compose exec python-app python src/pruebas_consistencia.py ALL MB-01 2027-07-16
```

En el primer intento apareció un error `NoHostAvailable` que contenía una excepción `Unavailable`.

No estaba controlando este tipo de error en el script, por lo que modifiqué el código para poder mostrar la causa del fallo y el número de réplicas necesarias y disponibles.

Volví a ejecutar el comando y obtuve el siguiente resultado:

![Resultado de la prueba con ALL](img/issue5_cap11.png)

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

![Recuperación del clúster](img/issue5_cap12.png)

Volví a ejecutar la consulta con QUORUM y recuperé nuevamente las 144 lecturas.

![Consulta después de recuperar los nodos](img/issue5_cap13.png)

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

![Consulta de lecturas](img/issue5_cap14.1.png)

![Energía, alarmas y últimas lecturas](img/issue5_cap14.2.png)

También comprobé el número de registros almacenados en las cuatro tablas mediante consultas `COUNT(*)` con QUORUM.

| Tabla                        | Registros esperados | Registros obtenidos |
| ---------------------------- | ------------------: | ------------------: |
| lecturas_aerogenerador_dia   |              12.096 |              12.096 |
| energia_aerogenerador_dia    |              12.096 |              12.096 |
| alarmas_dia                  |                 105 |                 105 |
| ultima_lectura_aerogenerador |                  12 |                  12 |

![Recuento de registros](img/issue5_cap15.png)

Cassandra mostró una advertencia por realizar consultas de recuento sin utilizar la clave de partición. Aun así, pude obtener los resultados correctamente.

Por último, comprobé que el número de alarmas del CSV coincidía con el almacenado en Cassandra.

![Recuento de alarmas del CSV](img/issue5_cap16.png)
