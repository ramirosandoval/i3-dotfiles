#!/system/bin/sh
# Corre DENTRO de la tablet (uid shell, via adb). Mata la pantalla de
# "Inscripcion" (Knox Mobile Enrollment) de una Galaxy Tab S6 Lite que
# quedo registrada a nombre de otra empresa.
#
# Se lanza desenganchado con revivir-tablet.sh. Sobrevive a desconectar
# la laptop, pero NO al reinicio de la tablet (ahi hay que relanzarlo).
PKG=com.sec.enterprise.knox.cloudmdm.smdms
INTERVALO=3
while true; do
  am force-stop "$PKG" 2>/dev/null
  sleep "$INTERVALO"
done
