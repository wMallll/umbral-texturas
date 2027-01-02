# Junta varios paquetes chicos en uno grande, siempre igual byte a byte. El juego guarda solo 20 paquetes: con pocos y grandes se bajan una sola vez.
import hashlib, io, json, os, sys, zipfile


def junta(datos, descripcion):
    c, credito = {}, []
    for d in datos:
        z = zipfile.ZipFile(io.BytesIO(d))
        for n in z.namelist():
            if n.endswith('/'):
                continue
            b = z.read(n)
            if n == 'credits.txt':
                t = b.decode('utf8').strip()
                if t not in credito:
                    credito.append(t)
            elif n.endswith('/sounds.json') and n in c:
                c[n] = json.dumps({**json.loads(c[n]), **json.loads(b)}, separators=(',', ':')).encode()
            elif '/blockstates/' in n and n in c and b'"variants"' in b and b'"variants"' in c[n]:
                x, y = json.loads(c[n]), json.loads(b)
                x['variants'].update(y['variants'])
                c[n] = json.dumps(x, separators=(',', ':')).encode()
            else:
                c[n] = b
    m = json.loads(c['pack.mcmeta'])
    m['pack']['description'] = descripcion
    c['pack.mcmeta'] = json.dumps(m, separators=(',', ':')).encode()
    c['credits.txt'] = ('\n'.join(credito) + '\n').encode()
    s = io.BytesIO()
    with zipfile.ZipFile(s, 'w', zipfile.ZIP_STORED) as w:
        for n in sorted(c):
            i = zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0))
            i.create_system = 3
            i.external_attr = 0
            w.writestr(i, c[n])
    return s.getvalue()


if __name__ == '__main__':
    for l in open('grupos.txt', encoding='utf8'):
        if not l.strip():
            continue
        cabeza, partes = l.strip().split(' = ')
        sha, nombre = cabeza.split(' ', 1)
        if os.path.exists(sha + '.zip'):
            continue
        b = junta([open(p + '.zip', 'rb').read() for p in partes.split()], nombre)
        if hashlib.sha1(b).hexdigest() != sha:
            sys.exit(nombre + ' no dio lo esperado: ' + hashlib.sha1(b).hexdigest())
        open(sha + '.zip', 'wb').write(b)
        print(nombre, len(b))
