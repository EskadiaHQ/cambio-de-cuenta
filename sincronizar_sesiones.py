#!/usr/bin/env python3
"""Copia las sesiones del Code tab de la app de Claude de una cuenta a otra en el mismo equipo.

La app guarda la LISTA de sesiones por cuenta en
  <datos de la app>/claude-code-sessions/<cuenta>/<org>/local_*.json
pero las conversaciones en sí (~/.claude/projects) son comunes a todas las cuentas.
Copiar esas fichas hace que la otra cuenta vea y pueda continuar las mismas sesiones.

Uso habitual (antes de cambiar de cuenta, desde la cuenta en la que estás):
  python3 sincronizar_sesiones.py              # últimos 15 días
  python3 sincronizar_sesiones.py --simular    # solo dice qué haría
  python3 sincronizar_sesiones.py --dias 30
  python3 sincronizar_sesiones.py --listar     # muestra las cuentas del equipo
  python3 sincronizar_sesiones.py --destino 1a2b3c4d   # elige destino si hay varias

Origen por defecto = la cuenta abierta ahora en la app (si se ejecuta desde Claude) o,
si no, la de actividad más reciente.
Destino por defecto = la siguiente cuenta con actividad en los últimos 90 días.
Solo copia fichas que faltan en el destino o que en el origen son más recientes,
salta las que se borraron en el destino y guarda respaldo de lo que sobrescribe.
"""
import argparse, glob, json, os, platform, shutil, sys, time


def carpeta_app():
    s = platform.system()
    if s == "Darwin":
        return os.path.expanduser("~/Library/Application Support/Claude")
    if s == "Windows":
        return os.path.join(os.environ.get("APPDATA", ""), "Claude")
    return os.path.expanduser("~/.config/Claude")


BASE = os.path.join(carpeta_app(), "claude-code-sessions")


def actividad(path):
    try:
        d = json.load(open(path, encoding="utf-8"))
        return d.get("lastActivityAt") or d.get("createdAt") or 0
    except Exception:
        return 0


def cuenta_actual():
    """Cuenta abierta ahora: la app de Claude la pasa en estas variables a sus sesiones."""
    acc = os.environ.get("CLAUDE_CODE_ACCOUNT_UUID")
    org = os.environ.get("CLAUDE_CODE_ORGANIZATION_UUID")
    return os.path.join(acc, org) if acc and org else None


def cuentas():
    res = []
    for c in glob.glob(os.path.join(BASE, "*", "*")):
        fs = glob.glob(os.path.join(c, "local_*.json"))
        if fs:
            res.append({"ruta": c, "id": os.path.relpath(c, BASE),
                        "n": len(fs), "ultima": max(os.path.getmtime(f) for f in fs)})
    actual = cuenta_actual()
    # Primero la cuenta abierta ahora (si se sabe); si no, la de actividad más reciente.
    return sorted(res, key=lambda x: (x["id"] == actual, x["ultima"]), reverse=True)


def elegir(lista, prefijo):
    m = [c for c in lista if c["id"].startswith(prefijo)]
    if len(m) != 1:
        sys.exit(f"'{prefijo}' no identifica una sola cuenta. Usa --listar.")
    return m[0]


def main():
    ap = argparse.ArgumentParser(description="Copia sesiones del Code tab entre cuentas.")
    ap.add_argument("--dias", type=int, default=15)
    ap.add_argument("--simular", action="store_true")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--origen", help="inicio del id de la cuenta de origen")
    ap.add_argument("--destino", help="inicio del id de la cuenta de destino")
    a = ap.parse_args()

    if not os.path.isdir(BASE):
        sys.exit(f"No encuentro las sesiones de la app en {BASE}")
    lista = cuentas()
    if not cuenta_actual() and not a.origen and not a.listar:
        print("Aviso: fuera de la app de Claude no sé qué cuenta tienes abierta; "
              "uso la de actividad más reciente. Comprueba el origen o usa --origen.")

    if a.listar:
        for i, c in enumerate(lista):
            marca = "  <- la que usas ahora" if i == 0 else ""
            print(f"{c['id']}  sesiones: {c['n']:4}  última actividad: "
                  f"{time.strftime('%Y-%m-%d %H:%M', time.localtime(c['ultima']))}{marca}")
        return

    origen = elegir(lista, a.origen) if a.origen else lista[0]
    if a.destino:
        destino = elegir(lista, a.destino)
    else:
        candidatas = [c for c in lista if c is not origen and time.time() - c["ultima"] < 90 * 86400]
        if not candidatas:
            sys.exit("Solo hay una cuenta activa en este equipo. Entra una vez con la otra cuenta "
                     "en el Code tab y vuelve a ejecutar esto.")
        if len(candidatas) > 1:
            sys.exit("Hay varias cuentas posibles de destino; elige una con --destino. Usa --listar.")
        destino = candidatas[0]
    if origen is destino:
        sys.exit("Origen y destino son la misma cuenta.")

    print("Origen :", origen["id"])
    print("Destino:", destino["id"])

    borradas = {os.path.basename(f)[len("deleted_"):] for f in glob.glob(os.path.join(destino["ruta"], "deleted_*"))}
    limite = (time.time() - a.dias * 86400) * 1000
    respaldo = os.path.join(carpeta_app(), "claude-code-sessions-respaldo-" + time.strftime("%Y-%m-%d-%H%M%S"))
    nuevas = actualizadas = saltadas = 0

    for f in sorted(glob.glob(os.path.join(origen["ruta"], "local_*.json"))):
        nombre = os.path.basename(f)
        act = actividad(f)
        if act < limite:
            continue
        if nombre[len("local_"):-len(".json")] in borradas:
            saltadas += 1
            continue
        dst = os.path.join(destino["ruta"], nombre)
        if os.path.exists(dst):
            if actividad(dst) >= act:
                continue
            actualizadas += 1
            if not a.simular:
                os.makedirs(respaldo, exist_ok=True)
                shutil.copy2(dst, os.path.join(respaldo, nombre))
        else:
            nuevas += 1
        if not a.simular:
            shutil.copy2(f, dst)

    print(f"{'(simulación) ' if a.simular else ''}Nuevas: {nuevas} · Actualizadas: {actualizadas} · "
          f"Saltadas (borradas en destino): {saltadas}")
    if actualizadas and not a.simular:
        print("Respaldo de las sobrescritas en:", respaldo)


if __name__ == "__main__":
    main()
