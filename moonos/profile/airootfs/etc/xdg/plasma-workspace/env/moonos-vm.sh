# MoonOS: ajustes del escritorio para máquinas virtuales (se carga al iniciar Plasma)
# En VirtualBox (VMSVGA) KWin Wayland puede quedar en negro con el «atomic modesetting»
# del driver vmwgfx; sin él funciona. También se usa el cursor por software (si no, a veces
# no se ve). En equipos reales esto no se aplica.
case "$(systemd-detect-virt 2>/dev/null)" in
    oracle|vmware)
        export KWIN_DRM_NO_AMS=1
        export KWIN_FORCE_SW_CURSOR=1
        ;;
esac
