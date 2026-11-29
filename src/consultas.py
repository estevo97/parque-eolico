import os
from datetime import date
from cassandra.cluster import Cluster
from cassandra import ConsistencyLevel
from cassandra.query import SimpleStatement


# ---------------------------------------------------------------------
# CONEXIÓN
# ---------------------------------------------------------------------

def conectar():

    # Obtengo el host y el puerto de Cassandra desde las variables de entorno.
    host = os.getenv("CASSANDRA_HOST", "127.0.0.1")
    port = int(os.getenv("CASSANDRA_PORT", "9042"))

    # Establezco la conexión con el clúster y el keyspace del parque eólico.
    cluster = Cluster([host], port=port)
    sesion = cluster.connect("parque_eolico")

    return cluster, sesion


# ---------------------------------------------------------------------
# CONSULTA DE LECTURAS DE UN AEROGENERADOR
# ---------------------------------------------------------------------

def consultar_lecturas_aeroxerador(sesion, aeroxerador_id, dia):

    # Consulto las lecturas de un aerogenerador en un día concreto.
    # Utilizo QUORUM para necesitar la respuesta de dos de las tres réplicas.
    consulta = SimpleStatement(
        """
        SELECT *
        FROM lecturas_aerogenerador_dia
        WHERE aerogenerador_id = %s AND dia = %s
        """,
        consistency_level=ConsistencyLevel.QUORUM
    )

    # Ejecuto la consulta con el identificador y la fecha recibidos.
    filas = sesion.execute(consulta, (aeroxerador_id, dia))

    # Devuelvo las lecturas en forma de lista.
    return list(filas)


# ---------------------------------------------------------------------
# CONSULTA DE ENERGÍA DIARIA
# ---------------------------------------------------------------------

def calcular_enerxia_diaria(sesion, aeroxerador_id, dia):

    # Recupero los valores de potencia de un aerogenerador durante un día.
    # Mantengo QUORUM como nivel de consistencia de lectura.
    consulta = SimpleStatement(
        """
        SELECT potencia_kw
        FROM energia_aerogenerador_dia
        WHERE aerogenerador_id = %s AND dia = %s
        """,
        consistency_level=ConsistencyLevel.QUORUM
    )

    filas = sesion.execute(consulta, (aeroxerador_id, dia))

    enerxia_total = 0

    # Calculo la energía teniendo en cuenta que cada lectura
    # representa un intervalo de 10 minutos.
    for fila in filas:
        enerxia_total += float(fila.potencia_kw) * (10 / 60)

    return enerxia_total


# ---------------------------------------------------------------------
# CONSULTA DE ALARMAS DIARIAS
# ---------------------------------------------------------------------

def consultar_alarmas_diarias(sesion, dia):

    # Recupero todas las alarmas registradas en el parque durante un día.
    # Utilizo QUORUM para poder consultar las alarmas aunque falle un nodo.
    consulta = SimpleStatement(
        """
        SELECT *
        FROM alarmas_dia
        WHERE dia = %s
        """,
        consistency_level=ConsistencyLevel.QUORUM
    )

    filas = sesion.execute(consulta, (dia,))

    return list(filas)


# ---------------------------------------------------------------------
# CONSULTA DE LAS ÚLTIMAS LECTURAS
# ---------------------------------------------------------------------

def consultar_ultimas_lecturas(sesion):

    # Recupero la última lectura almacenada de cada aerogenerador.
    # Aplico el mismo nivel de consistencia que en las demás consultas.
    consulta = SimpleStatement(
        """
        SELECT *
        FROM ultima_lectura_aerogenerador
        """,
        consistency_level=ConsistencyLevel.QUORUM
    )

    filas = sesion.execute(consulta)

    return list(filas)


# ---------------------------------------------------------------------
# EJECUCIÓN DE LAS CONSULTAS
# ---------------------------------------------------------------------

def main():

    # Defino el aerogenerador y la fecha que quiero consultar.
    aeroxerador_id = "MB-01"
    dia = date(2027, 7, 16)

    # Establezco la conexión con Cassandra.
    cluster, sesion = conectar()

    try:

        # 1. Consulto y muestro las lecturas del aerogenerador.
        print("\n--- LECTURAS DO AEROXERADOR ---")

        lecturas = consultar_lecturas_aeroxerador(
            sesion, aeroxerador_id, dia
        )

        for lectura in lecturas:
            print(
                lectura.data_hora,
                lectura.potencia_kw,
                lectura.estado
            )

        # 2. Calculo y muestro la energía total producida durante el día.
        print("\n--- ENERXÍA DIARIA ---")

        enerxia = calcular_enerxia_diaria(
            sesion, aeroxerador_id, dia
        )

        print(f"{aeroxerador_id}: {enerxia:.2f} kWh")

        # 3. Consulto y muestro las alarmas registradas durante el día.
        print("\n--- ALARMAS DIARIAS ---")

        alarmas = consultar_alarmas_diarias(sesion, dia)

        for alarma in alarmas:
            print(
                alarma.data_hora,
                alarma.aerogenerador_id,
                alarma.estado
            )

        # 4. Consulto y muestro la última lectura de cada aerogenerador.
        print("\n--- ÚLTIMAS LECTURAS ---")

        ultimas = consultar_ultimas_lecturas(sesion)

        for lectura in ultimas:
            print(
                lectura.aerogenerador_id,
                lectura.data_hora,
                lectura.potencia_kw,
                lectura.estado
            )

    finally:

        # Cierro la conexión con Cassandra aunque se produzca un error.
        cluster.shutdown()


# Ejecuto las consultas cuando llamo al script desde la terminal.
if __name__ == "__main__":
    main()