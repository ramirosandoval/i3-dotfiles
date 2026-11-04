# tablet — parche anti-popup Knox (Galaxy Tab S6 Lite)

Tablet usada (comprada en MercadoLibre) que quedó registrada a nombre de otra
empresa en **Knox Mobile Enrollment**. Eso hace aparecer una pantalla de
**"Inscripción"** (`com.sec.enterprise.knox.cloudmdm.smdms/.ui.EnrollmentActivity`)
que roba el foco cada pocos minutos e interrumpe el uso.

Sin root no se puede deshabilitar: Knox bloquea `pm disable-user`, `pm uninstall
--user`, `pm suspend`, revocar notificaciones y hasta deshabilitar el componente
(todo da `cmd restricted` / `SecurityException`). El bootloader está bloqueado
(`oem_unlock_allowed = 0`), así que tampoco hay root posible.

**La cura real** es que la empresa dueña saque el serial del portal de Knox
(reclamo al vendedor / Compra Protegida de MercadoLibre). Esto de acá es solo un
**parche de comodidad**.

## Cómo funciona el parche

Lo único que el usuario shell de adb sí puede hacer es `am force-stop`. El script
`antipopup.sh` corre ese comando en loop **dentro de la tablet**, lanzado
desenganchado, así que sobrevive a desconectar la laptop. Corre como uid shell
(2000), que tiene el permiso privilegiado necesario (una app normal no lo tiene,
por eso no sirve Termux).

- **Mientras la tablet esté prendida:** el loop corre solo, sin laptop ni cable.
- **Al reiniciar la tablet:** el proceso muere. Hay que relanzarlo una vez.

No sobrevive al reboot porque, sin root, no hay forma de autoarrancar un proceso
con permisos de shell en Android.

## Uso

Primera vez / después de un reinicio de la tablet:

```bash
./revivir-tablet.sh            # usa la IP por defecto (192.168.100.5)
./revivir-tablet.sh 192.168.1.42   # si el router le dio otra IP
```

Si la tablet se reinició, enchufala por USB antes de correrlo: el script
reactiva el modo adb-wifi solo.

Con el alias (ver abajo) alcanza con escribir `revivir-tablet`.

## Datos del equipo

- Serial adb: `R52R30938FD`
- Paquete del popup: `com.sec.enterprise.knox.cloudmdm.smdms`
- Script en la tablet: `/data/local/tmp/antipopup.sh` (persiste al reboot; lo que
  muere es el proceso)
