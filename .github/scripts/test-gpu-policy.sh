#!/usr/bin/env bash
# Use fabricated PCI records; never access the host GPU or modify packages.
set -euo pipefail
source "${1:?Provide the GPU policy script}"
intel='0000:00:02.0 VGA compatible controller [0300]: Intel Corporation HD Graphics [8086:1906]'
amd='0000:01:00.0 Display controller [0380]: Advanced Micro Devices Radeon R5 [1002:6660]'
old='0000:01:00.0 3D controller [0302]: NVIDIA Corporation GM108M [10de:1347]'
new='0000:02:00.0 VGA compatible controller [0300]: NVIDIA Corporation TU117 [GeForce GTX 1650] [10de:1f82]'
unknown='0000:02:00.0 VGA compatible controller [0300]: Device [10de:abcd]'
other='0000:00:1f.3 Audio device [0403]: Intel Corporation [8086:1234]'
virt='0000:00:01.0 VGA compatible controller [0300]: Red Hat Virtio GPU [1af4:1050]'
count=0
check() {
    local name="$1" input="$2" expected="$3" actual
    moonos_gpu_scan "$input"
    actual="$GPU_INTEL,$GPU_AMD,$GPU_NVIDIA,$GPU_HYBRID,$GPU_NVIDIA_POLICY,$GPU_NVIDIA_MODERN"
    if [[ "$actual" != "$expected" ]]; then printf 'FAIL %s: %s != %s\n' "$name" "$actual" "$expected"; exit 1; fi
    printf 'PASS %s\n' "$name"; ((count+=1))
}
check 'Intel only' "$intel" '1,0,0,0,none,0'
check 'AMD only' "$amd" '0,1,0,0,none,0'
check 'Intel + AMD' "$intel"$'\n'"$amd" '1,1,0,1,none,0'
check 'Intel + old NVIDIA' "$intel"$'\n'"$old" '1,0,1,1,legacy,0'
check 'Intel + new NVIDIA' "$intel"$'\n'"$new" '1,0,1,1,keep,1'
check 'AMD + NVIDIA' "$amd"$'\n'"$new" '0,1,1,1,keep,1'
check 'unknown NVIDIA' "$unknown" '0,0,1,0,keep,0'
check 'old + new NVIDIA' "$old"$'\n'"$new" '0,0,1,1,keep,0'
check 'old + unknown NVIDIA' "$old"$'\n'"$unknown" '0,0,1,1,keep,0'
check 'non-display device' "$other" '0,0,0,0,unknown,0'
check 'empty scan' '' '0,0,0,0,unknown,0'
check 'virtual GPU' "$virt" '0,0,0,0,none,0'
printf '%s cases passed\n' "$count"
