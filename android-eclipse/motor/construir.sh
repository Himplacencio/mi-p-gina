#!/bin/bash
# Compila el motor (llama.cpp, licencia MIT) para Android: ANDROID_NDK=… bash construir.sh carpeta-de-salida [arm64-v8a x86_64]
# El código de llama.cpp se baja con su huella: una versión fija, para que siempre salga lo mismo. LLAMA=carpeta usa uno ya bajado.
set -e
SAL=$(realpath -m "$1"); shift; AQUI=$(cd "$(dirname "$0")" && pwd); O=${OBRA:-$(mktemp -d)}; mkdir -p "$O" "$SAL"
if [ -z "$LLAMA" ]; then
  curl -sSfL --retry 3 -o "$O/l.tgz" https://files.pythonhosted.org/packages/6c/50/e3eba8a25c3927659da15d80bdc3f5ce8692f4f7cda16eeabde5185e1164/llama_cpp_python-0.3.38.tar.gz
  echo "0570c9736b5e2a239b651da18687238eeba7fc2369dcdfd8cbb009dc1321e23f  $O/l.tgz" | sha256sum -c --quiet; mkdir -p "$O/l"; tar xzf "$O/l.tgz" -C "$O/l" --strip-components=1 --wildcards '*/vendor/llama.cpp/*'; LLAMA="$O/l/vendor/llama.cpp"
fi
for a in "${@:-arm64-v8a}"; do
  cmake -S "$AQUI" -B "$O/$a" -DLLAMA="$LLAMA" -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK/build/cmake/android.toolchain.cmake" -DANDROID_ABI="$a" -DANDROID_PLATFORM=android-28 -DANDROID_STL=c++_shared -DANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON -DCMAKE_BUILD_TYPE=Release > "$O/$a.txt" || { tail -30 "$O/$a.txt"; exit 1; }
  cmake --build "$O/$a" -j "${HILOS:-4}" > "$O/$a-obra.txt" 2>&1 || { grep -iE "error" -A4 "$O/$a-obra.txt" | head -40; exit 1; }
  mkdir -p "$SAL/$a"; T="$ANDROID_NDK/toolchains/llvm/prebuilt/linux-x86_64"; case $a in arm64-v8a) L=aarch64-linux-android;; *) L=x86_64-linux-android;; esac
  find "$O/$a" -name '*.so' -exec cp {} "$SAL/$a/" \;; cp "$T/sysroot/usr/lib/$L/libc++_shared.so" "$SAL/$a/"; "$T/bin/llvm-strip" "$SAL/$a"/*.so; echo "$a: $(du -sh "$SAL/$a" | cut -f1)"; ls -la "$SAL/$a" | awk 'NR>3{print "  "$9, $5}'
done
