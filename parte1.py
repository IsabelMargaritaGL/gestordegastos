import json
from datetime import datetime
from pathlib import Path

DATA_FILE = Path(__file__).with_suffix('.json')


def cargar_datos():
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open('r', encoding='utf-8') as archivo:
            return json.load(archivo)
    except (json.JSONDecodeError, OSError):
        return []


def guardar_datos(gastos):
    with DATA_FILE.open('w', encoding='utf-8') as archivo:
        json.dump(gastos, archivo, indent=2, ensure_ascii=False)


def formato_moneda(valor):
    return f"${valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')


def leer_numero(prompt, minimo=None):
    while True:
        valor = input(prompt).strip().replace(',', '.')
        try:
            numero = float(valor)
            if minimo is not None and numero < minimo:
                print(f"Por favor ingresa un valor mayor o igual a {minimo}.")
                continue
            return numero
        except ValueError:
            print('Entrada inválida. Intenta de nuevo.')


def pedir_categoria():
    categorias = ['Alimentos', 'Transporte', 'Vivienda', 'Salud', 'Entretenimiento', 'Educación', 'Otros']
    print('Categorías disponibles:')
    for indice, categoria in enumerate(categorias, start=1):
        print(f'  {indice}. {categoria}')
    seleccion = input('Selecciona una categoría (número o nombre): ').strip()
    if seleccion.isdigit():
        indice = int(seleccion)
        if 1 <= indice <= len(categorias):
            return categorias[indice - 1]
    if seleccion:
        return seleccion.capitalize()
    return 'Otros'


def añadir_gasto(gastos):
    descripcion = input('Descripción del gasto: ').strip()
    if not descripcion:
        descripcion = 'Sin descripción'
    categoria = pedir_categoria()
    monto = leer_numero('Monto del gasto: ', minimo=0.01)
    fecha_str = input('Fecha (YYYY-MM-DD) [ENTER para hoy]: ').strip()
    if fecha_str:
        try:
            fecha = datetime.fromisoformat(fecha_str).date()
        except ValueError:
            print('Fecha inválida. Se usará la fecha de hoy.')
            fecha = datetime.today().date()
    else:
        fecha = datetime.today().date()

    gasto = {
        'id': datetime.now().strftime('%Y%m%d%H%M%S%f'),
        'fecha': fecha.isoformat(),
        'categoria': categoria,
        'descripcion': descripcion,
        'monto': round(monto, 2),
    }
    gastos.append(gasto)
    guardar_datos(gastos)
    print('Gasto agregado correctamente.')


def mostrar_gastos(gastos):
    if not gastos:
        print('No hay gastos registrados todavía.')
        return
    gastos_ordenados = sorted(gastos, key=lambda x: x['fecha'])
    print('\nListado de gastos:')
    print('-' * 72)
    print(f"{'Fecha':<12} {'Categoría':<18} {'Monto':>12}  Descripción")
    print('-' * 72)
    for gasto in gastos_ordenados:
        print(f"{gasto['fecha']:<12} {gasto['categoria']:<18} {formato_moneda(gasto['monto']):>12}  {gasto['descripcion']}")
    print('-' * 72)


def ver_total(gastos):
    total = sum(gasto['monto'] for gasto in gastos)
    print(f'Total de gastos: {formato_moneda(total)}')


def ver_por_categoria(gastos):
    if not gastos:
        print('No hay gastos para mostrar por categoría.')
        return
    totales = {}
    for gasto in gastos:
        totales[gasto['categoria']] = totales.get(gasto['categoria'], 0) + gasto['monto']
    print('\nGastos por categoría:')
    print('-' * 40)
    for categoria, monto in sorted(totales.items(), key=lambda item: item[1], reverse=True):
        print(f"{categoria:<18} {formato_moneda(monto):>12}")
    print('-' * 40)


def buscar_gastos(gastos):
    if not gastos:
        print('No hay gastos registrados para buscar.')
        return
    termino = input('Buscar por descripción, categoría o fecha: ').strip().lower()
    resultados = [g for g in gastos if termino in g['descripcion'].lower() or termino in g['categoria'].lower() or termino in g['fecha']]
    if not resultados:
        print('No se encontraron gastos que coincidan con la búsqueda.')
        return
    mostrar_gastos(resultados)


def eliminar_gasto(gastos):
    if not gastos:
        print('No hay gastos registrados para eliminar.')
        return
    mostrar_gastos(gastos)
    identificador = input('Ingresa el ID del gasto a eliminar: ').strip()
    for gasto in gastos:
        if gasto['id'] == identificador:
            gastos.remove(gasto)
            guardar_datos(gastos)
            print('Gasto eliminado correctamente.')
            return
    print('ID no encontrado.')


def menu():
    gastos = cargar_datos()
    opciones = {
        '1': ('Agregar gasto', añadir_gasto),
        '2': ('Listar gastos', mostrar_gastos),
        '3': ('Ver total de gastos', ver_total),
        '4': ('Ver gastos por categoría', ver_por_categoria),
        '5': ('Buscar gasto', buscar_gastos),
        '6': ('Eliminar gasto', eliminar_gasto),
        '0': ('Salir', None),
    }

    while True:
        print('\nGestor de Gastos Personales')
        print('-' * 30)
        for clave, (texto, _) in opciones.items():
            print(f'{clave}. {texto}')
        seleccion = input('Selecciona una opción: ').strip()
        if seleccion == '0':
            print('¡Gracias por usar el Gestor de Gastos!')
            break
        funcion = opciones.get(seleccion)
        if funcion:
            _, accion = funcion
            accion(gastos)
        else:
            print('Opción inválida. Intenta de nuevo.')


if __name__ == '__main__':
    menu()
