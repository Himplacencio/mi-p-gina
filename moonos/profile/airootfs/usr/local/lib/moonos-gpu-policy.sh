# Shared GPU detection. Input: lspci -Dnn; no package or system modifications.
moonos_gpu_scan() {
    GPU_INTEL=0; GPU_AMD=0; GPU_NVIDIA=0; GPU_HYBRID=0
    GPU_COUNT=0; GPU_NVIDIA_POLICY=none; GPU_NVIDIA_MODERN=0
    local line legacy=0 uncertain=0 modern=0
    while IFS= read -r line; do
        [[ "$line" =~ \[03[[:xdigit:]]{2}\] ]] || continue
        ((GPU_COUNT+=1))
        if [[ "$line" =~ \[8086:[[:xdigit:]]{4}\] ]]; then GPU_INTEL=1; fi
        if [[ "$line" =~ \[1002:[[:xdigit:]]{4}\] ]]; then GPU_AMD=1; fi
        if [[ "$line" =~ \[10de:[[:xdigit:]]{4}\] ]]; then
            GPU_NVIDIA=1
            # Only classify explicitly named pre-Turing chips as legacy.
            # Unknown or mixed generations must preserve the existing driver.
            if [[ "$line" =~ (^|[^[:alnum:]_])(GF|GK|GM|GP)[0-9]{3}M?([^[:alnum:]_]|$) ]]; then
                ((legacy+=1))
            elif [[ "$line" =~ (^|[^[:alnum:]_])(TU|GA|AD|GB|GH)[0-9]{3}M?([^[:alnum:]_]|$) ]]; then
                ((modern+=1))
            else
                ((uncertain+=1))
            fi
        fi
    done <<< "$1"
    if ((GPU_COUNT > 1)); then GPU_HYBRID=1; fi
    if ((GPU_NVIDIA)); then
        if ((legacy > 0 && modern == 0 && uncertain == 0)); then GPU_NVIDIA_POLICY=legacy
        else GPU_NVIDIA_POLICY=keep; fi
        if ((modern > 0 && legacy == 0 && uncertain == 0)); then GPU_NVIDIA_MODERN=1; fi
    elif ((GPU_COUNT == 0)); then
        GPU_NVIDIA_POLICY=unknown
    fi
    return 0
}
