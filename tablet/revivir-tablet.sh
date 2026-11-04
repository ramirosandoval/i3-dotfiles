#!/usr/bin/env bash
# Relanza el loop anti-popup en la tablet (Galaxy Tab S6 Lite).
# Uso:
#   ./revivir-tablet.sh            # IP por defecto
#   ./revivir-tablet.sh 192.168.1.42   # otra IP si cambio
#
# Casos:
#  - Tablet ya en modo adb-wifi (no se reinicio): conecta y relanza, sin cable.
#  - Tablet reiniciada: enchufala por USB; el script reactiva el modo wifi y relanza.

set -u
IP="${1:-192.168.100.5}"
PORT=5555
DEV="$IP:$PORT"
SERIAL="R52R30938FD"
REMOTE=/data/local/tmp/antipopup.sh
LOCAL="$(dirname "$0")/antipopup.sh"
PKG=com.sec.enterprise.knox.cloudmdm.smdms

echo "[*] Intentando por WiFi ($DEV)..."
adb connect "$DEV" >/dev/null 2>&1
sleep 1

if ! adb devices | grep -q "$DEV"; then
  echo "[*] No respondio por WiFi (probablemente se reinicio)."
  echo "    Enchufa la tablet por USB y acepta la depuracion si pregunta."
  if adb devices | grep -qw "$SERIAL"; then
    echo "[*] Tablet por USB detectada. Reactivando adb-wifi..."
    adb -s "$SERIAL" tcpip "$PORT" >/dev/null 2>&1
    sleep 2
    adb connect "$DEV" >/dev/null 2>&1
    sleep 1
  else
    echo "[!] No veo la tablet por USB. Conectala y volve a correr esto."
    exit 1
  fi
fi

# elegir el target que este disponible (wifi preferido, si no USB)
TARGET="$DEV"
adb devices | grep -q "$DEV" || TARGET="$SERIAL"
echo "[*] Usando target: $TARGET"

# asegurar que el script este en la tablet
if ! adb -s "$TARGET" shell "test -f $REMOTE" 2>/dev/null; then
  echo "[*] Copiando script a la tablet..."
  adb -s "$TARGET" push "$LOCAL" "$REMOTE" >/dev/null
  adb -s "$TARGET" shell "chmod 755 $REMOTE"
fi

# si ya hay un loop vivo, no duplicar
if adb -s "$TARGET" shell "ps -A -o ARGS 2>/dev/null | grep -q '[a]ntipopup.sh'" 2>/dev/null; then
  echo "[OK] El loop ya estaba corriendo. Nada que hacer."
  exit 0
fi

echo "[*] Lanzando loop desenganchado..."
adb -s "$TARGET" shell "setsid nohup /system/bin/sh $REMOTE >/dev/null 2>&1 </dev/null &"
sleep 3

if adb -s "$TARGET" shell "ps -A -o ARGS 2>/dev/null | grep -q '[a]ntipopup.sh'" 2>/dev/null; then
  echo "[OK] Loop corriendo en la tablet. Ya podes desconectar."
else
  echo "[!] No se confirmo el proceso. Reintenta o revisa la conexion."
  exit 1
fi
