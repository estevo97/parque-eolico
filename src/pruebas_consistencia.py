# importo argparse para elegir el nivel de consistencia desde la terminal
import argparse

# importo date para trabajar con la fecha de las lecturas
from datetime import date

# importo los niveles de consistencia y los posibles errores
from cassandra import ConsistencyLevel, Unavailable, ReadTimeout

# importo Cluster para conectarme a Cassandra y NoHostAvailable
# para controlar los errores devueltos por los nodos
from cassandra.cluster import Cluster, NoHostAvailable

# importo SimpleStatement para asignar un nivel de consistencia a la consulta
from cassandra.query import SimpleStatement


# creo una función para conectarme al clúster de Cassandra
def conectar():

    # indico los nodos del clúster a los que puedo conectarme
    cluster = Cluster(["cassandra1", "cassandra2", "cassandra3"])

    # establezco la conexión con el keyspace del parque eólico
    sesion = cluster.connect("parque_eolico")

    return cluster, sesion


# defino los tres niveles de consistencia que quiero probar
NIVELES_CONSISTENCIA = {
    "ONE": ConsistencyLevel.ONE,
    "QUORUM": ConsistencyLevel.QUORUM,
    "ALL": ConsistencyLevel.ALL
}


# creo una función para consultar las lecturas de un aerogenerador
def consultar_lecturas(sesion, aerogenerador_id, dia, nivel):

    # preparo la consulta para recuperar las lecturas de un día
    consulta = SimpleStatement(
        """
        SELECT *
        FROM lecturas_aerogenerador_dia
        WHERE aerogenerador_id = %s AND dia = %s
        """,
        consistency_level=NIVELES_CONSISTENCIA[nivel]
    )

    # ejecuto la consulta con el nivel de consistencia elegido
    filas = sesion.execute(consulta, (aerogenerador_id, dia))

    return list(filas)


# creo una función para realizar la prueba de consistencia
def realizar_prueba(sesion, aerogenerador_id, dia, nivel):

    print("\n--- PRUEBA DE CONSISTENCIA ---")
    print(f"Aerogenerador: {aerogenerador_id}")
    print(f"Fecha: {dia}")
    print(f"Nivel de consistencia: {nivel}")

    try:

        # intento recuperar las lecturas con el nivel elegido
        lecturas = consultar_lecturas(
            sesion, aerogenerador_id, dia, nivel
        )

        print("\nResultado: operación exitosa")
        print(f"Lecturas recuperadas: {len(lecturas)}")

    except Unavailable as error:

        # muestro cuántas réplicas necesito y cuántas están disponibles
        print("\nResultado: operación fallida")
        print("Error: no hay suficientes réplicas disponibles")
        print(f"Réplicas necesarias: {error.required_replicas}")
        print(f"Réplicas disponibles: {error.alive_replicas}")

    except ReadTimeout as error:

        # controlo si las réplicas no responden a tiempo
        print("\nResultado: operación fallida")
        print("Error: tiempo de espera agotado")
        print(f"Respuestas necesarias: {error.required_responses}")
        print(f"Respuestas recibidas: {error.received_responses}")

    except NoHostAvailable as error:

        # durante las pruebas comprobé que el driver puede devolver
        # el error Unavailable dentro de una excepción NoHostAvailable
        print("\nResultado: operación fallida")

        # recorro los errores de los nodos para conocer el motivo del fallo
        for nodo, causa in error.errors.items():

            # compruebo si el error se debe a la falta de réplicas
            if isinstance(causa, Unavailable):

                print("Error: no hay suficientes réplicas disponibles")
                print(f"Réplicas necesarias: {causa.required_replicas}")
                print(f"Réplicas disponibles: {causa.alive_replicas}")

            else:

                # muestro el error original si el fallo tiene otro motivo
                print(f"Error en el nodo {nodo}: {causa}")


# defino los parámetros que necesito para realizar la prueba
def main():

    parser = argparse.ArgumentParser(
        description="Pruebas de consistencia de Cassandra"
    )

    # permito elegir uno de los tres niveles de consistencia
    parser.add_argument(
        "nivel",
        choices=["ONE", "QUORUM", "ALL"]
    )

    # recibo el identificador del aerogenerador
    parser.add_argument("aerogenerador_id")

    # recibo la fecha y la convierto al tipo date
    parser.add_argument("dia", type=date.fromisoformat)

    args = parser.parse_args()

    # establezco la conexión con Cassandra
    cluster, sesion = conectar()

    try:

        # realizo la prueba con los parámetros recibidos
        realizar_prueba(
            sesion,
            args.aerogenerador_id,
            args.dia,
            args.nivel
        )

    finally:

        # cierro la conexión aunque se produzca un error
        cluster.shutdown()


# ejecuto el programa cuando llamo al script desde la terminal
if __name__ == "__main__":
    main()