# i3-dotfiles

Personalización de **i3 (X11) con Polybar** y su equivalente para **Sway (Wayland) con Waybar**, compartiendo Rofi, tema oscuro con acentos azules, lanzador de aplicaciones, controles de audio, red y Bluetooth, brillo, batería, Pomodoro y menú de energía/sesión.

## Requisitos

- Linux con una sesión **i3 sobre X11** (Polybar) o **Sway sobre Wayland** (Waybar).
- Probado en Debian 13 (i3 4.24 / Polybar 3.7.2 y Sway 1.10 / Waybar 0.12).
- Polybar con soporte para i3, PulseAudio y red (para i3).
- PipeWire/WirePlumber y NetworkManager.
- Fuentes JetBrains Mono y FontAwesome.
- Locale `es_AR.UTF-8` para la fecha en español.

## Instalar

### 1. Instalar las dependencias

En Debian 13 (para i3 + Polybar):

```bash
sudo apt update
sudo apt install git python3 i3-wm polybar rofi alacritty pavucontrol \
  feh flameshot zenity nautilus network-manager network-manager-gnome \
  xss-lock i3lock dex x11-xserver-utils util-linux pipewire-audio \
  fonts-jetbrains-mono fonts-font-awesome locales-all libglib2.0-bin \
  pipewire-bin sound-theme-freedesktop bluez libspa-0.2-bluetooth
```

Si también vas a usar **Sway + Waybar**, instalá los paquetes de Wayland:

```bash
sudo apt install sway waybar swaybg swaylock swayidle grim slurp \
  wl-clipboard dunst brightnessctl xdg-desktop-portal-wlr
```

En otras distribuciones, instalá los paquetes equivalentes antes de continuar.
El instalador comprueba los comandos necesarios y avisa si falta alguno.

### 2. Clonar y aplicar la configuración

```bash
git clone https://github.com/ramirosandoval/i3-dotfiles.git ~/i3-dotfiles
cd ~/i3-dotfiles
python3 install.py
```

El instalador enlaza los archivos del repositorio con `~/.config`, conserva
los archivos ajenos a esta configuración y respalda los reemplazados en
`~/.local/state/i3-dotfiles/backup-*`. Si la validación de i3 falla, restaura
los archivos reemplazados.

**Conservá el repositorio en esa ubicación:** los enlaces apuntan a él.
Editar un archivo enlazado también modifica el archivo del repositorio.

### 3. Activar

Si ya estás en i3 o Sway, presioná **Super+Shift+R**. Si no, elegí la sesión
**i3** o **Sway** al iniciar sesión. El instalador no reinicia el escritorio
automáticamente. `Super` es la tecla Windows en la mayoría de los teclados.
Los ajustes propios de cada equipo van en `~/.config/i3/local.conf` (i3) o
`~/.config/sway/local.conf` (Sway).

## Actualizar

El botón **** junto al engranaje consulta `origin/main` únicamente al hacer
clic. No hay sondeo en segundo plano. Si hay commits nuevos, muestra la
cantidad y revisión, y pide confirmación antes de ejecutar el instalador.
Solo acepta el origin HTTPS exacto de este repositorio y una rama `main`
limpia, incluidos archivos sin seguimiento. Rechaza divergencias y commits
locales: nunca hace reset, rebase ni descarta trabajo.

La instalación automática es conservadora: se bloquea si reemplazaría
archivos locales diferentes o si la revisión entrante elimina el botón.
Primero hay que integrar esas personalizaciones manualmente. En una
instalación enlazada al repositorio puede avanzar sin esa divergencia.
Tras aplicar la revisión confirmada y el instalador con respaldos, recarga
solo Polybar; no reinicia i3 ni el audio. Si falla después del avance Git,
informa que requiere revisión manual; no revierte Git automáticamente.
El actualizador espera el clon en `~/i3-dotfiles`.

Para consultar sin diálogos ni instalación:

```bash
python3 ~/.config/polybar/update.py --check
```

También podés actualizar manualmente en cada equipo:

```bash
cd ~/i3-dotfiles
git pull --ff-only
python3 install.py
```

Luego presioná **Super+Shift+R**. Volver a ejecutar el instalador incorpora
los archivos nuevos sin reemplazar los ajustes locales.

## Controles

| Control | Acción |
| --- | --- |
| `Super+Enter` | Abrir Alacritty |
| `Super+D` | Abrir el lanzador de aplicaciones |
| Clic derecho en el lanzador | Seleccionar una ventana |
| `Super+,` o engranaje | Abrir el menú de configuración |
| `Super` + tecla `+` | Silenciar o restaurar el micrófono predeterminado |
| Rueda sobre volumen | Ajustar el volumen |
| Clic sobre volumen | Silenciar o restaurar la salida de audio |
| Clic derecho sobre volumen | Abrir Pavucontrol |
| Clic sobre  | Consultar actualizaciones del repositorio y confirmar su instalación segura |
| Clic sobre  | Abrir el menú de energía y sesión (cerrar sesión, reiniciar o apagar con confirmación) |
| Clic sobre Ethernet o Wi-Fi | Abrir el selector de conexiones |
| Clic sobre Bluetooth | Buscar y vincular dispositivos, conectar, desconectar u olvidarlos, y encender o apagar el adaptador |
| Clic sobre la pantalla | Elegir una resolución disponible; confirmar en 15 segundos o volver a la anterior |
| Rueda sobre el sol | Ajustar la atenuación entre 20 % y 100 %, en pasos de 5 % |
| Clic sobre el sol | Restaurar el 100 % |
| Clic izquierdo sobre Pomodoro | Iniciar, pausar o continuar |
| Clic derecho sobre Pomodoro | Elegir tarea de 25 min, descanso de 5/15 min o reiniciar el ciclo |

El menú permite configurar audio y micrófono, conexiones, fondo de pantalla,
separación de ventanas y capturas, además de editar o recargar la barra y
bloquear la pantalla.

- **Micrófono:** icono verde cuando está habilitado, tachado rojo cuando está
  silenciado y gris con `?` si no hay una entrada real disponible. Se actualiza
  al cambiar el silencio desde el teclado u otra aplicación.
- **Brillo:** el indicador `% SW` controla atenuación por software, no la
  retroiluminación física. No reduce el consumo de la pantalla y se restablece
  al reiniciar X11.
- **Batería:** muestra icono y porcentaje; indica carga o alimentación externa
  y se pone rojo al bajar a 15 %. Queda vacío en equipos sin batería.
- **Pomodoro:** concentración de 25 minutos, descansos de 5 minutos y uno de
  15 cada cuatro sesiones. El menú de clic derecho permite elegir la etapa
  manualmente; se prepara pausada con la duración completa, sin contar una
  sesión terminada. Clic izquierdo para empezar. Cancelar el menú no cambia
  el temporizador. “Reiniciar ciclo” vuelve a 25:00 y borra el contador.
  Notifica al terminar y deja pausada la siguiente etapa. Al completar una
  tarea o un descanso reproduce una sola vez un sonido breve (`complete.oga`) con `pw-play`
  al 50 % del volumen del flujo; no cambia el volumen general, ni suena al
  cambiar de etapa manualmente, pausar o reiniciar.
  Su estado se guarda en `~/.local/state/polybar-pomodoro/` y se conserva
  al recargar la barra. Las notificaciones requieren un servicio de
  notificaciones activo en la sesión; el sonido requiere PipeWire y los
  paquetes `pipewire-bin` y `sound-theme-freedesktop`.
- **Pantalla:** botón con icono sin texto. Lista las resoluciones anunciadas
  por XRandR y marca la actual; con varias pantallas activas permite elegir
  cuál modificar. Cancelar no cambia nada. Si no se confirma en 15 segundos,
  restaura la resolución y frecuencia anteriores. No activa salidas apagadas.
- **Bluetooth:** icono gris con el adaptador apagado, azul encendido y verde
  con el nombre del dispositivo conectado. “Buscar y vincular” escanea 10
  segundos; el dispositivo debe estar en modo vinculación. Al elegirlo se
  vincula, se marca como confiable y se conecta. Usa `bluetoothctl` (paquete
  `bluez`); el audio requiere `libspa-0.2-bluetooth`.
- **Energía y sesión:** botón **** rojo junto al candado. Abre un menú de
  Rofi con “Cerrar sesión” (`i3-msg exit` en i3 o `swaymsg exit` en Sway),
  “Reiniciar” (`systemctl reboot`) y “Apagar” (`systemctl poweroff`). Cada
  opción pide confirmación con “Cancelar” seleccionado por defecto para evitar
  activaciones accidentales.
- **Sway + Waybar:** `config/sway/` y `config/waybar/` replican el mismo tema,
  atajos y módulos que i3 + Polybar. Reutilizan Pomodoro, Bluetooth, micrófono,
  batería, actualizador y menú de energía; reemplazan `xrandr` por `swaymsg`
  (`config/waybar/display.py`), brillo por `brightnessctl` (oculto en PCs de
  escritorio sin backlight), capturas por `grim`/`slurp`/`wl-copy` y bloqueo
  por `swaylock`/`swayidle`.
- **Barra compacta:** márgenes de 4 px, escritorios con padding reducido y
  red indicada mediante iconos (verde conectada, gris desconectada). Fecha
  centrada, sin reducir la fuente. Diseño comprobado visualmente en la
  configuración local a 1280×720, 1368×768, 1600×900 y 1920×1080; la cantidad
  de escritorios e iconos de bandeja puede variar entre equipos.
- **Teclado:** algunos atajos usan `ñ` y suponen una distribución española.
  Los atajos con flechas también están disponibles.

## Ajustes opcionales por equipo

La configuración detecta las interfaces Ethernet/Wi-Fi y la pantalla activa.
Para el brillo, prefiere la pantalla primaria. La selección de red se hace
al iniciar la barra; recargala si cambiás de interfaz.

Para agregar comandos de inicio propios del equipo, editá
`~/.config/i3/local.conf`. El instalador conserva este archivo y no lo sube
al repositorio. Podés usarlo para programas de inicio, ajustes de pantalla
o un agente de autenticación de privilegios.

Para fijar las interfaces o la pantalla, creá `~/.config/polybar/local.env`
con las variables que necesites:

```sh
ETHERNET_INTERFACE=nombre_de_interfaz_ethernet
WIFI_INTERFACE=nombre_de_interfaz_wifi
BRIGHTNESS_OUTPUT=nombre_de_salida_de_pantalla
```

Reemplazá los valores por los nombres que muestran estos comandos:

```bash
nmcli device
xrandr --listmonitors
```

Si la detección automática funciona, no hace falta crear `local.env`.
Este archivo se ejecuta como shell con tu usuario: usá solo contenido que
hayas revisado. Ni este archivo ni `local.conf` se incluyen en Git.
Los fondos de pantalla y `~/.fehbg` también permanecen locales.

## Restaurar la configuración anterior

El instalador imprime la ubicación del respaldo. Para recuperar un archivo:

1. Quitá su enlace de `~/.config`.
2. Copiá el archivo correspondiente del respaldo a esa misma ubicación.
3. Reiniciá i3 con **Super+Shift+R**.

Los respaldos se conservan al actualizar.

## Comprobar la configuración

Dentro del repositorio, en una sesión X11 con i3 y Rofi instalados:

```bash
python3 check.py
python3 -m unittest discover -s config/polybar -p 'test_*.py'
```

Las pruebas usan directorios temporales y no modifican la configuración
activa ni el brillo. Comprueban scripts, configuración y comportamiento del
instalador; no sustituyen una comprobación manual de teclado, audio y pantalla.
