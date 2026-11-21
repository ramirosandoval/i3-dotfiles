#!/bin/sh
set -eu
choice=$(printf '%s\n' 'Audio y micrófono' 'Conexiones de red' 'Explorar archivos' 'Elegir fondo de pantalla' 'Captura de pantalla' 'Ventanas sin separación' 'Ventanas con separación' 'Editar configuración de Waybar' 'Recargar barra' 'Bloquear pantalla' | rofi -dmenu -i -no-custom -p 'Configuración') || exit 0
case "$choice" in
    'Audio y micrófono') exec pavucontrol ;;
    'Conexiones de red') exec nm-connection-editor ;;
    'Explorar archivos') exec nautilus --new-window ;;
    'Elegir fondo de pantalla')
        image=$(zenity --file-selection --title='Elegir fondo de pantalla' --file-filter='Imágenes | *.png *.jpg *.jpeg *.webp') || exit 0
        if [ -f "$image" ]; then
            mkdir -p "$HOME/.config/sway"
            printf '%s\n' "$image" > "$HOME/.config/sway/wallpaper"
            exec swaymsg output '*' bg "$image" fill
        fi
        ;;
    'Captura de pantalla')
        region=$(slurp) || exit 0
        exec sh -c 'grim -g "$1" - | wl-copy' _ "$region"
        ;;
    'Ventanas sin separación') exec swaymsg 'gaps inner current set 0; gaps outer current set 0' ;;
    'Ventanas con separación') exec swaymsg 'gaps inner current set 10; gaps outer current set 4' ;;
    'Editar configuración de Waybar') exec xdg-open "$HOME/.config/waybar/config.jsonc" ;;
    'Recargar barra') exec "$HOME/.config/waybar/launch.sh" ;;
    'Bloquear pantalla') exec "$HOME/.config/waybar/lock.sh" ;;
esac
