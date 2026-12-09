# Cambio de cuenta en la app de Claude

Si usas dos cuentas de Claude en el mismo ordenador (por ejemplo, cuando una se queda sin uso),
al cambiar de cuenta no ves las sesiones del Code tab de la otra. Este proyecto lo arregla:
copia la lista de sesiones de los últimos 15 días a la otra cuenta, para seguir donde lo dejaste.

## Uso con Claude (lo más cómodo)

1. Abre este proyecto en el Code tab de la app de Claude, con la cuenta que **estás usando ahora**.
2. Escribe: **"hazlo"** (o "cambio de cuenta").
3. Cuando termine, cierra sesión y entra con la otra cuenta. Verás las mismas sesiones.

Al volver a la primera cuenta, repite lo mismo desde la otra.

## Uso a mano

```bash
python3 sincronizar_sesiones.py --simular   # qué haría, sin cambiar nada
python3 sincronizar_sesiones.py             # lo hace (últimos 15 días)
python3 sincronizar_sesiones.py --dias 30   # otro plazo
python3 sincronizar_sesiones.py --listar    # ver las cuentas del equipo
```

## Requisitos

- La app de escritorio de Claude y Python 3 (viene en macOS).
- Haber entrado al menos una vez con cada cuenta en el Code tab de este equipo.

## Qué no pasa de una cuenta a otra

- Las conversaciones del chat normal de claude.ai (pestaña Chat).
- Los conectores (Drive, Outlook…) y los artifacts.

## Seguridad

- Solo copia fichas de sesión; nunca borra nada.
- Si sobrescribe una ficha, guarda antes una copia en
  `~/Library/Application Support/Claude/claude-code-sessions-respaldo-<fecha>`.
- No sigas la misma sesión en las dos cuentas a la vez.

Probado en macOS. En Windows y Linux debería funcionar, pero no se ha probado.
