#!/bin/sh
set -eu
bar="$HOME/.config/polybar"
if [ -f "$bar/local.env" ]; then
    . "$bar/local.env"
fi
export BRIGHTNESS_OUTPUT="${BRIGHTNESS_OUTPUT:-}"
if [ "${1:-}" = brightness ]; then
    exec python3 "$bar/brightness.py" "$2"
fi

brightness_menu() {
    row=0
    while :; do
        level=$(python3 "$bar/brightness.py") || exit 1
        option=$(printf '%s\n' 'Bajar brillo' 'Subir brillo' 'Volver al 100 %' | rofi -dmenu -i -no-custom -selected-row "$row" -p "Brillo: ${level% SW}") || exit 0
        case "$option" in
            'Bajar brillo') row=0; python3 "$bar/brightness.py" down ;;
            'Subir brillo') row=1; python3 "$bar/brightness.py" up ;;
            'Volver al 100 %') row=2; python3 "$bar/brightness.py" reset ;;
            *) exit 0 ;;
        esac
    done
}

choice=$(printf '%s\n' \
    'Iniciar o pausar Pomodoro' \
    'Elegir etapa del Pomodoro' \
    'Conectarse a una red' \
    'Bluetooth' \
    'Brillo' \
    'Audio y micrófono' \
    'Mostrar u ocultar iconos de aplicaciones' \
    'Captura de pantalla' \
    'Explorar archivos' \
    'Resolución de pantalla' \
    'Editar conexiones de red' \
    'Elegir fondo de pantalla' \
    'Ventanas sin separación' \
    'Ventanas con separación' \
    'Editar configuración de Polybar' \
    'Recargar barra' \
    'Buscar actualizaciones' \
    'Bloquear pantalla' \
    'Cerrar sesión, reiniciar o apagar' \
    | rofi -dmenu -i -no-custom -l 12 -p 'Menú') || exit 0
case "$choice" in
    'Iniciar o pausar Pomodoro') exec python3 "$bar/pomodoro.py" toggle ;;
    'Elegir etapa del Pomodoro') exec python3 "$bar/pomodoro.py" menu ;;
    'Conectarse a una red') exec x-terminal-emulator -e nmtui connect ;;
    'Bluetooth') exec python3 "$bar/bluetooth.py" ;;
    'Brillo') brightness_menu ;;
    'Audio y micrófono') exec pavucontrol ;;
    'Mostrar u ocultar iconos de aplicaciones') exec polybar-msg action tray module_toggle ;;
    'Captura de pantalla') exec flameshot gui ;;
    'Explorar archivos') exec nautilus --new-window ;;
    'Resolución de pantalla') exec python3 "$bar/display.py" ;;
    'Editar conexiones de red') exec nm-connection-editor ;;
    'Elegir fondo de pantalla')
        image=$(zenity --file-selection --title='Elegir fondo de pantalla' --file-filter='Imágenes | *.png *.jpg *.jpeg *.webp') || exit 0
        [ -f "$image" ] && exec feh --bg-fill -- "$image"
        ;;
    'Ventanas sin separación') exec i3-msg 'gaps inner current set 0; gaps outer current set 0' ;;
    'Ventanas con separación') exec i3-msg 'gaps inner current set 10; gaps outer current set 4' ;;
    'Editar configuración de Polybar') exec xdg-open "$bar/config.ini" ;;
    'Recargar barra') exec "$bar/launch.sh" ;;
    'Buscar actualizaciones') exec python3 "$bar/update.py" ;;
    'Bloquear pantalla') exec loginctl lock-session ;;
    'Cerrar sesión, reiniciar o apagar') exec python3 "$bar/power.py" ;;
esac
