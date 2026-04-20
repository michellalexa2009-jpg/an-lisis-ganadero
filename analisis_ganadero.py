# ============================================================
# ANALISIS GANADERO - VERSION PEDAGOGICA
# ============================================================
# Este programa lee un archivo CSV con datos ganaderos,
# analiza información importante y genera archivos de salida.
#
# La idea es que el estudiante entienda:
# 1. cómo se abre un archivo CSV
# 2. cómo se validan columnas
# 3. cómo se convierten datos a número y fecha
# 4. cómo se calculan estadísticas
# 5. cómo se guardan resultados automáticamente
# ============================================================


# ------------------------------------------------------------
# IMPORTACIONES
# ------------------------------------------------------------

import sys
# 'sys' permite leer argumentos escritos al ejecutar el programa.
# Ejemplo:
# python analisis_ganadero.py mi_archivo.csv
# En ese caso, 'sys.argv' guarda lo que el usuario escribió.

from pathlib import Path
# 'Path' sirve para trabajar rutas de archivos y carpetas.
# Es mejor que usar texto plano porque hace más fácil:
# - revisar si un archivo existe
# - crear carpetas
# - construir rutas correctamente

import pandas as pd
# 'pandas' es la librería principal del análisis.
# Nos permite trabajar el CSV como una tabla llamada DataFrame.


# ------------------------------------------------------------
# CONFIGURACION GENERAL
# ------------------------------------------------------------

CSV_POR_DEFECTO = "datos_ganaderos_realistas_analisis_59172.csv"
# Este es el nombre del archivo CSV que el programa buscará
# automáticamente si el usuario no escribe otro nombre al ejecutar.


COLUMNAS_OBLIGATORIAS = [
    "fecha_control",
    "animal_id",
    "finca_id",
    "departamento",
    "municipio",
    "raza",
    "edad_meses",
    "peso_kg",
    "estado_salud",
    "produccion_leche_l_dia",
    "costo_alimentacion_cop_dia",
    "alerta_principal",
]
# Esta lista contiene las columnas mínimas necesarias.
# Si alguna de estas columnas no existe en el CSV,
# el programa no podrá hacer bien el análisis.
# Por eso luego se validan una por una.


# ------------------------------------------------------------
# FUNCION 1: OBTENER LA RUTA DEL CSV
# ------------------------------------------------------------

def obtener_ruta_csv():
    # Esta función decide qué archivo CSV se va a analizar.

    if len(sys.argv) > 1:
        # 'len(sys.argv) > 1' significa que el usuario sí escribió
        # algo adicional en la terminal.
        #
        # Ejemplo:
        # python analisis_ganadero.py datos.csv
        #
        # En ese caso:
        # sys.argv[0] = analisis_ganadero.py
        # sys.argv[1] = datos.csv
        return Path(sys.argv[1])

    # Si el usuario no escribió un archivo manualmente,
    # entonces usamos el archivo por defecto.
    return Path(__file__).with_name(CSV_POR_DEFECTO)
    # '__file__' representa la ruta del script actual.
    # 'with_name(...)' cambia el nombre del archivo,
    # pero conserva la misma carpeta.
    #
    # En palabras simples:
    # "Busca el CSV por defecto en la misma carpeta donde está este .py".


# ------------------------------------------------------------
# FUNCION 2: CARGAR Y VALIDAR LOS DATOS
# ------------------------------------------------------------

def cargar_datos(ruta_csv):
    # Esta función hace varias cosas:
    # 1. verifica que el archivo exista
    # 2. abre el CSV
    # 3. revisa que tenga columnas importantes
    # 4. convierte algunos datos a tipos correctos

    if not ruta_csv.exists():
        # 'exists()' revisa si el archivo realmente existe.
        # Si no existe, el programa lanza un error claro.
        raise FileNotFoundError(f"No se encontró el archivo: {ruta_csv}")

    df = pd.read_csv(ruta_csv)
    # 'pd.read_csv(...)' abre el archivo CSV
    # y lo convierte en una tabla de pandas.
    #
    # Esa tabla se guarda en la variable 'df'.
    # 'df' significa DataFrame.

    faltantes = [col for col in COLUMNAS_OBLIGATORIAS if col not in df.columns]
    # Aquí usamos una lista por comprensión.
    #
    # Recorremos cada columna obligatoria y preguntamos:
    # "¿Esta columna NO está dentro de df.columns?"
    #
    # Si no está, la guardamos en la lista 'faltantes'.

    if faltantes:
        # Si la lista 'faltantes' tiene elementos,
        # significa que sí faltan columnas importantes.
        raise ValueError("Faltan columnas obligatorias: " + ", ".join(faltantes))

    df["fecha_control"] = pd.to_datetime(df["fecha_control"], errors="coerce")
    # Convertimos la columna 'fecha_control' a tipo fecha.
    # 'errors="coerce"' significa:
    # si algún valor viene mal escrito o inválido,
    # pandas lo convierte en NaT en vez de dañar el programa.

    df["edad_meses"] = pd.to_numeric(df["edad_meses"], errors="coerce")
    # Convertimos 'edad_meses' a número.
    # Si encuentra texto raro, lo vuelve NaN.

    df["peso_kg"] = pd.to_numeric(df["peso_kg"], errors="coerce")
    # Convertimos 'peso_kg' a número porque después
    # vamos a sacar promedio, máximo y mínimo.

    df["produccion_leche_l_dia"] = pd.to_numeric(
        df["produccion_leche_l_dia"], errors="coerce"
    )
    # También convertimos la producción de leche a número
    # para poder calcular su promedio.

    df["costo_alimentacion_cop_dia"] = pd.to_numeric(
        df["costo_alimentacion_cop_dia"], errors="coerce"
    )
    # Convertimos el costo de alimentación a número
    # para calcular luego un promedio diario.

    return df
    # Al final devolvemos el DataFrame ya limpio y listo para analizar.


# ------------------------------------------------------------
# FUNCION 3: DETECTAR ALERTAS
# ------------------------------------------------------------

def detectar_alertas(df):
    # Esta función revisa el DataFrame y construye
    # un pequeño resumen de alertas importantes.

    return {
        "peso_bajo_menor_200kg": int((df["peso_kg"] < 200).sum()),
        # 'df["peso_kg"] < 200' crea una comparación fila por fila.
        # Da como resultado True o False.
        #
        # '.sum()' cuenta cuántos True hubo.
        # 'int(...)' convierte el resultado a número entero.

        "animales_en_observacion": int((df["estado_salud"] == "En observación").sum()),
        # Aquí contamos cuántos registros tienen exactamente
        # el estado de salud "En observación".

        "alertas_distintas_de_sin_novedad": int(
            df["alerta_principal"]
            .fillna("Sin dato")
            .astype(str)
            .str.strip()
            .ne("Sin novedad")
            .sum()
        ),
        # Este bloque parece largo, pero hace algo simple:
        #
        # 1. fillna("Sin dato")
        #    Si hay valores vacíos, los reemplaza por "Sin dato".
        #
        # 2. astype(str)
        #    Convierte todo a texto.
        #
        # 3. str.strip()
        #    Quita espacios al inicio y al final.
        #
        # 4. ne("Sin novedad")
        #    'ne' significa "not equal" = "no es igual a".
        #    Entonces marca True cuando la alerta NO es "Sin novedad".
        #
        # 5. sum()
        #    Cuenta cuántas veces ocurrió eso.

        "registros_sin_peso": int(df["peso_kg"].isna().sum()),
        # 'isna()' marca True donde el dato está vacío.
        # 'sum()' cuenta cuántos vacíos hay.
    }


# ------------------------------------------------------------
# FUNCION 4: GUARDAR SALIDAS
# ------------------------------------------------------------

def guardar_salidas(df, carpeta_base):
    # Esta función crea la carpeta 'salidas'
    # y guarda tres archivos:
    # 1. resumen_numerico.csv
    # 2. resumen_alertas.csv
    # 3. reporte_analisis_ganadero.txt

    carpeta_salidas = carpeta_base / "salidas"
    # Aquí construimos la ruta de la carpeta 'salidas'.

    carpeta_salidas.mkdir(exist_ok=True)
    # 'mkdir' crea la carpeta.
    # 'exist_ok=True' evita error si ya existe.

    # --------------------------------------------------------
    # 1. RESUMEN NUMERICO
    # --------------------------------------------------------

    resumen_numerico = df[
        ["edad_meses", "peso_kg", "produccion_leche_l_dia", "costo_alimentacion_cop_dia"]
    ].describe().round(2)
    # Aquí seleccionamos solo 4 columnas numéricas.
    #
    # '.describe()' calcula estadísticas como:
    # - cantidad
    # - promedio
    # - desviación estándar
    # - mínimo
    # - cuartiles
    # - máximo
    #
    # '.round(2)' redondea todo a 2 decimales.

    resumen_numerico.to_csv(
        carpeta_salidas / "resumen_numerico.csv",
        encoding="utf-8-sig"
    )
    # Guardamos esa tabla en un archivo CSV.
    #
    # 'utf-8-sig' ayuda a que Excel abra bien tildes y caracteres especiales.

    # --------------------------------------------------------
    # 2. RESUMEN DE ALERTAS
    # --------------------------------------------------------

    alertas = detectar_alertas(df)
    # Llamamos la función anterior para obtener el diccionario de alertas.

    pd.DataFrame(
        [{"alerta": clave, "cantidad": valor} for clave, valor in alertas.items()]
    ).to_csv(
        carpeta_salidas / "resumen_alertas.csv",
        index=False,
        encoding="utf-8-sig"
    )
    # Aquí convertimos el diccionario en una tabla.
    #
    # 'alertas.items()' devuelve pares como:
    # ("peso_bajo_menor_200kg", 123)
    #
    # Luego con la lista por comprensión construimos
    # una fila por cada alerta.
    #
    # 'index=False' evita guardar la columna de índices.

    # --------------------------------------------------------
    # 3. REPORTE GENERAL EN TEXTO
    # --------------------------------------------------------

    reporte = f"""
REPORTE DE ANALISIS GANADERO
==================================================

Total de registros: {len(df):,}
Total de animales únicos: {df["animal_id"].nunique():,}
Total de fincas: {df["finca_id"].nunique():,}
Departamentos: {df["departamento"].nunique():,}
Municipios: {df["municipio"].nunique():,}

Rango de fechas:
- Desde: {df["fecha_control"].min().date()}
- Hasta: {df["fecha_control"].max().date()}

Indicadores principales:
- Peso promedio: {df["peso_kg"].mean():.2f} kg
- Peso máximo: {df["peso_kg"].max():.2f} kg
- Peso mínimo: {df["peso_kg"].min():.2f} kg
- Producción promedio de leche: {df["produccion_leche_l_dia"].mean():.2f} L/día
- Costo promedio de alimentación: {df["costo_alimentacion_cop_dia"].mean():.2f} COP/día

Alertas:
- Peso bajo menor a 200 kg: {alertas["peso_bajo_menor_200kg"]}
- Animales en observación: {alertas["animales_en_observacion"]}
- Alertas distintas de 'Sin novedad': {alertas["alertas_distintas_de_sin_novedad"]}
- Registros sin peso: {alertas["registros_sin_peso"]}
""".strip()
    # Aquí construimos un texto largo usando f-string.
    #
    # La 'f' al inicio permite incrustar variables dentro de llaves {}.
    #
    # Ejemplo:
    # {len(df):,} significa:
    # - toma la cantidad de filas
    # - y muéstrala con separador de miles
    #
    # .strip() quita espacios o saltos extra al inicio y al final.

    (carpeta_salidas / "reporte_analisis_ganadero.txt").write_text(
        reporte,
        encoding="utf-8"
    )
    # Guardamos el texto del reporte en un archivo .txt.


# ------------------------------------------------------------
# FUNCION 5: FUNCION PRINCIPAL
# ------------------------------------------------------------

def main():
    # Esta es la función principal del programa.
    # Aquí se organiza el flujo completo.

    ruta_csv = obtener_ruta_csv()
    # Primero obtenemos la ruta del archivo CSV.

    print(f"[INFO] Archivo de entrada: {ruta_csv}")
    # Mostramos qué archivo se va a analizar.

    df = cargar_datos(ruta_csv)
    # Abrimos el archivo, lo validamos y lo limpiamos.

    print(f"[INFO] Registros cargados: {len(df):,}")
    # Mostramos cuántos registros se cargaron.

    guardar_salidas(df, ruta_csv.parent)
    # 'ruta_csv.parent' significa:
    # toma la carpeta donde está el CSV.
    #
    # Ahí mismo se creará la carpeta 'salidas'.

    print("[OK] Análisis finalizado correctamente.")
    # Mensaje final para indicar que todo salió bien.

    print(f"[OK] Revisa la carpeta: {ruta_csv.parent / 'salidas'}")
    # Mostramos la ruta de la carpeta donde quedaron los archivos generados.


# ------------------------------------------------------------
# EJECUCION DEL PROGRAMA
# ------------------------------------------------------------

if __name__ == "__main__":
    # Esta condición significa:
    # "Ejecuta este bloque solo si el archivo fue corrido directamente".
    #
    # Si este archivo se importa desde otro programa,
    # entonces este bloque no se ejecuta automáticamente.

    try:
        main()
        # Intentamos ejecutar la función principal.

    except Exception as e:
        # Si ocurre cualquier error, lo capturamos aquí
        # para mostrar un mensaje más ordenado.
        print(f"[ERROR] {e}")