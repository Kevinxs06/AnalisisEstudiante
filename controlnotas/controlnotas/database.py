import mysql.connector
import pandas as pd

def conectar():
    conexion = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="cositoo"
    )
    return conexion


def obtenerusuarios(username):
    #cpnectar a la base de datos
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    #busca4r el usuario el la bd
    query = "SELECT * FROM usuarios WHERE Username = %s"
    cursor.execute(query, (username,))
    usuario = cursor.fetchone()
    conn.close()
    return usuario

# obtener los estudiantes
def obtenerestudiantes():

    conn = conectar()
    query = "SELECT * FROM estudiantes"
    df = pd.read_sql(query, conn)

    conn.close()

    return df