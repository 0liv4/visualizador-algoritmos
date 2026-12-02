"""Algoritmos de ordenación escritos como generadores.

Cada algoritmo ordena la lista `a` en el sitio y hace un `yield` con los
índices que está tocando en ese momento. Así la interfaz puede pedir un paso
por fotograma sin que el algoritmo sepa nada de pygame.
"""


def burbuja(a):
    n = len(a)
    for i in range(n - 1):
        hubo_cambio = False
        for j in range(n - 1 - i):
            yield (j, j + 1)
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                hubo_cambio = True
        if not hubo_cambio:
            break


def insercion(a):
    for i in range(1, len(a)):
        j = i
        while j > 0:
            yield (j - 1, j)
            if a[j - 1] > a[j]:
                a[j - 1], a[j] = a[j], a[j - 1]
                j -= 1
            else:
                break


def merge(a):
    yield from _merge_rec(a, 0, len(a))


def _merge_rec(a, lo, hi):
    if hi - lo < 2:
        return
    mid = (lo + hi) // 2
    yield from _merge_rec(a, lo, mid)
    yield from _merge_rec(a, mid, hi)

    izq, der = a[lo:mid], a[mid:hi]
    i = j = 0
    k = lo
    while i < len(izq) and j < len(der):
        if izq[i] <= der[j]:
            a[k] = izq[i]
            i += 1
        else:
            a[k] = der[j]
            j += 1
        yield (k,)
        k += 1
    # lo que sobre de un lado ya está ordenado, solo hay que copiarlo
    for resto in (izq[i:], der[j:]):
        for valor in resto:
            a[k] = valor
            yield (k,)
            k += 1


def rapido(a):
    yield from _rapido_rec(a, 0, len(a) - 1)


def _rapido_rec(a, lo, hi):
    if lo >= hi:
        return
    pivote = a[hi]
    i = lo
    for j in range(lo, hi):
        yield (j, hi)
        if a[j] < pivote:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]
    yield (i, hi)
    yield from _rapido_rec(a, lo, i - 1)
    yield from _rapido_rec(a, i + 1, hi)


# el orden de este diccionario es el de las teclas 1, 2, 3, 4
ALGORITMOS = {
    "Burbuja": burbuja,
    "Inserción": insercion,
    "Merge sort": merge,
    "Quicksort": rapido,
}
