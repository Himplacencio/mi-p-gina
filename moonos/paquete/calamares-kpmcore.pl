# Calamares con kpmcore 26.12 o más nuevo (se usa con «perl -pi» al compilar Calamares).
# kpmcore 26.12 dejó sin efecto la lista de idiomas { "C" } en typeForName() y nameForType(): ahora
# siempre usan el nombre traducido («Btrfs»). Con eso Calamares ya no reconocía «btrfs» en
# partition.conf (instalaba en ext4) y les pasaría «Btrfs» a los módulos de montaje y fstab.
# Se cambian por las funciones de nombres sin traducir, que kpmcore tiene desde 4.2.
s/FileSystem::typeForName\(\s*([^,()]+?)\s*,\s*(?:fsLanguage|\{[^{}]*"C"[^{}]*\})\s*\)/FileSystem::typeForUntranslatedName( $1 )/g;
s/FileSystem::nameForType\(\s*([^,()]+?)\s*,\s*(?:fsLanguage|\{[^{}]*"C"[^{}]*\})\s*\)/FileSystem::untranslatedNameForType( $1 )/g;
