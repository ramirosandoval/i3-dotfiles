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
  xss-lock i3lock dex xclip x11-xserver-utils util-linux pipewire-audio \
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

La opción “Buscar actualizaciones” del engranaje consulta `origin/main` únicamente al hacer
clic. No hay sondeo en segundo plano. Si hay commits nuevos, muestra la
cantidad y revisión, y pide confirmación antes de ejecutar el instalador.
Solo acepta el origin HTTPS exacto de este repositorio y una rama `main`
limpia, incluidos archivos sin seguimiento. Rechaza divergencias y commits
locales: nunca hace reset, rebase ni descarta trabajo.

La instalación automática es conservadora: se bloquea si reemplazaría
archivos locales diferentes o si la revisión entrante elimina esa opción.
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
| `Super+,` o engranaje | Abrir el menú de configuración |
| `Super+P` | Iniciar o pausar el Pomodoro (i3) |
| `Super+B` / `Super+V` | Subir / bajar el brillo 5 % (i3) |
| `Super+C` / `Super+X` | Subir / bajar el volumen 5 % de la salida que está sonando (i3) |
| `Super+M` | Elegir el dispositivo de salida de audio (i3) |
| `Super+N` | Elegir una red (i3) |
| `Super+Shift+V` | Abrir la próxima ventana debajo (i3) |
| `Super` + tecla `+` | Silenciar o restaurar el micrófono predeterminado |
| Rueda sobre volumen | Ajustar el volumen |
| Clic sobre volumen | Silenciar o restaurar la salida de audio |
| Clic derecho sobre volumen | Abrir Pavucontrol |
| Clic sobre el usuario o una IP | Copiarlo al portapapeles |
| Clic derecho sobre el usuario o las IP | Ocultarlos o volver a mostrarlos |
| Clic sobre la hora | Mostrar u ocultar la fecha |
| Clic derecho sobre el engranaje | Mostrar u ocultar los iconos de aplicaciones |
| Clic izquierdo sobre Pomodoro (en curso) | Pausar |
| Clic derecho sobre Pomodoro (en curso) | Elegir tarea de 25 min, descanso de 5/15 min o reiniciar el ciclo |

El menú del engranaje reúne Pomodoro, red, Bluetooth, brillo, audio y
micrófono, iconos de aplicaciones, capturas, resolución, fondo de pantalla,
separación de ventanas, actualizaciones, bloqueo y energía, además de editar o
recargar la barra.

- **Micrófono:** aparece en la barra, tachado en rojo, solo cuando está
  silenciado. Se actualiza al cambiar el silencio desde el teclado u otra
  aplicación.
- **Brillo:** la opción del menú ajusta entre 20 % y 100 %, en pasos
  de 5 %, o vuelve al 100 %. Controla atenuación por software, no la
  retroiluminación física. No reduce el consumo de la pantalla y se restablece
  al reiniciar X11.
- **Batería:** muestra icono y porcentaje; indica carga o alimentación externa
  y se pone rojo al bajar a 15 %. Queda vacío en equipos sin batería.
- **Pomodoro:** concentración de 25 minutos, descansos de 5 minutos y uno de
  15 cada cuatro sesiones. El menú de clic derecho permite elegir la etapa
  manualmente; se prepara pausada con la duración completa, sin contar una
  sesión terminada. En Polybar se ve solo mientras corre; se inicia o continúa
  desde el engranaje, “Iniciar o pausar Pomodoro”. Cancelar el menú no cambia
  el temporizador. “Reiniciar ciclo” vuelve a 25:00 y borra el contador.
  Notifica al terminar y deja pausada la siguiente etapa. Al completar una
  tarea o un descanso reproduce una sola vez un sonido breve (`complete.oga`) con `pw-play`
  al 50 % del volumen del flujo; no cambia el volumen general, ni suena al
  cambiar de etapa manualmente, pausar o reiniciar.
  Su estado se guarda en `~/.local/state/polybar-pomodoro/` y se conserva
  al recargar la barra. Las notificaciones requieren un servicio de
  notificaciones activo en la sesión; el sonido requiere PipeWire y los
  paquetes `pipewire-bin` y `sound-theme-freedesktop`.
- **Pantalla:** opción del menú de configuración. Lista las resoluciones anunciadas
  por XRandR y marca la actual; con varias pantallas activas permite elegir
  cuál modificar. Cancelar no cambia nada. Si no se confirma en 15 segundos,
  restaura la resolución y frecuencia anteriores. No activa salidas apagadas.
- **Bluetooth:** se abre desde el engranaje. “Buscar y vincular” escanea 10
  segundos; el dispositivo debe estar en modo vinculación. Al elegirlo se
  vincula, se marca como confiable y se conecta. Usa `bluetoothctl` (paquete
  `bluez`); el audio requiere `libspa-0.2-bluetooth`.
- **Energía y sesión:** “Cerrar sesión, reiniciar o apagar”, en el engranaje. Abre un menú de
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
- **Barra minimalista (Polybar):** escritorios a la izquierda, hora al centro y
  CPU, RAM, volumen y engranaje a la derecha. El volumen se
  llama según la salida que suena: `TV` (HDMI), `AUR` (auriculares), `BT`
  (Bluetooth) o `VOL` (parlantes y otras). Batería, micrófono silenciado y Pomodoro
  aparecen solo cuando corresponde.
- **Usuario e IP:** muestra tu usuario, la IP de la red local y la de la VPN si
  está conectada. Se reemplazan por `•••` mientras alguna aplicación usa el
  micrófono o graba. X11 no avisa cuando se comparte pantalla: si compartís sin
  micrófono, ocultalos con clic derecho.
- **Iconos de aplicaciones:** al recargar la barra, algunas aplicaciones (como
  Chrome) dejan su icono suelto en la esquina de la pantalla.
  `tray_keeper.py` lo detecta y lo devuelve a la barra en unos segundos.
- **Teclado:** algunos atajos usan `ñ` y suponen una distribución española.
  Los atajos con flechas también están disponibles.

## Ajustes opcionales por equipo

La configuración detecta la pantalla activa. Para el brillo, prefiere la
pantalla primaria.

Para agregar comandos de inicio propios del equipo, editá
`~/.config/i3/local.conf`. El instalador conserva este archivo y no lo sube
al repositorio. Podés usarlo para programas de inicio, ajustes de pantalla
o un agente de autenticación de privilegios.

Para fijar la pantalla, creá `~/.config/polybar/local.env`
con esta variable:

```sh
BRIGHTNESS_OUTPUT=nombre_de_salida_de_pantalla
```

Reemplazá el valor por el nombre que muestra este comando:

```bash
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
