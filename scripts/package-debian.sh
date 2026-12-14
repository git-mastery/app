#!/usr/bin/env bash
set -euo pipefail

root=$(mktemp -d)
install -Dm755 "dist/$PACKAGE-$VERSION-linux-$ARCH" "$root/usr/bin/$PACKAGE"
install -Dm644 LICENSE "$root/usr/share/doc/$PACKAGE/copyright"
mkdir "$root/DEBIAN"
cat > "$root/DEBIAN/control" <<CONTROL
Package: $PACKAGE
Version: ${VERSION/-beta./~beta}-1
Architecture: $ARCH
Maintainer: Jiahao, Woo <woojiahao1234@gmail.com>
Section: misc
Priority: optional
Depends: libc6 (>= 2.35), python3
Description: CLI for practicing Git with Git-Mastery
CONTROL

dpkg-deb --root-owner-group --build "$root" "dist/${PACKAGE}_${VERSION/-beta./.beta}-1_$ARCH.deb"
