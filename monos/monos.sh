#!/bin/sh
# MonOS : menu de demarrage pour iSH (Alpine)

pause() {
    printf '\nEntree pour revenir au menu...'
    read -r _
}

while true; do
    printf '\n=== MonOS ===\n'
    echo "1) Infos systeme"
    echo "2) Python"
    echo "3) Mettre a jour les paquets"
    echo "4) Mes projets"
    echo "5) Jeu : La Tour de Cendre"
    echo "0) Quitter vers le terminal"
    printf 'Choix : '
    read -r choix || break
    case "$choix" in
        1) echo "Alpine $(cat /etc/alpine-release)"; python3 --version; df -h /; pause ;;
        2) echo "(exit() pour revenir)"; python3 ;;
        3) apk update && apk upgrade; pause ;;
        4) mkdir -p "$HOME/monos"; ls -lA "$HOME/monos"; pause ;;
        5) python3 "$HOME/monos/jeu/jeu.py" ;;
        0) break ;;
        *) echo "Choix inconnu" ;;
    esac
done
