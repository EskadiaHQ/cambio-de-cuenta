# Cambio de cuenta en la app de Claude

Este proyecto sirve para una sola cosa: que, al cambiar de cuenta en la app de Claude (Code tab),
la otra cuenta vea las mismas sesiones de los últimos días.

## Cómo funciona

- La app guarda la **lista** de sesiones por cuenta en
  `~/Library/Application Support/Claude/claude-code-sessions/<cuenta>/<org>/local_*.json`
  (Windows: `%APPDATA%\Claude\...`).
- Las conversaciones en sí están en `~/.claude/projects` y son comunes a todas las cuentas.
- `sincronizar_sesiones.py` copia esas fichas de la cuenta actual a la otra. No toca las conversaciones.

## Cuando el usuario diga "hazlo", "cambio de cuenta", "migra" o similar

1. Ejecuta `python3 sincronizar_sesiones.py --listar` y di en una línea qué cuenta es el origen
   (la que se usa ahora) y cuál será el destino. Los ids no son correos: identifícalas por
   número de sesiones y fecha de última actividad.
2. Ejecuta `python3 sincronizar_sesiones.py --simular` (añade `--dias N` si el usuario pidió otro plazo;
   por defecto 15 días).
3. Si el script dice que hay varias cuentas de destino posibles, pregunta cuál y usa `--destino <id>`.
   Si dice que solo hay una cuenta activa, explica que hay que entrar una vez con la otra cuenta
   en el Code tab para que exista su carpeta, y para.
4. Si la simulación es razonable, ejecuta `python3 sincronizar_sesiones.py` (mismos parámetros) sin pedir
   confirmación: es reversible y deja respaldo de lo que sobrescribe.
5. Responde breve: cuántas nuevas, cuántas actualizadas, dónde está el respaldo, y que ya puede
   cambiar de cuenta (menú de la cuenta, abajo a la izquierda, cerrar sesión y entrar con la otra).

## Avisos que hay que dar si vienen al caso

- Las conversaciones del chat normal de claude.ai (pestaña Chat), los conectores y los artifacts
  van con cada cuenta y no se pueden pasar.
- No continuar la misma sesión en las dos cuentas a la vez: cada cuenta guardaría su versión.
- Al volver a la cuenta original, ejecutar esto otra vez desde allí para traer lo hecho en la otra.

## Reglas

- No modifiques ni borres nada en `claude-code-sessions` fuera de lo que hace el script.
- No copies hacia la cuenta que está abierta ahora (la app la tiene en memoria y podría pisarlo):
  el origen siempre es la cuenta actual.
