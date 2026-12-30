#!/bin/bash
# Mette il pannello web di gestione (ADR-0033) nel sistema da installare. Si accende al primo avvio.
# Uso (dalla costruzione della ISO): install.sh <radice del sistema>
set -euo pipefail
QUI=$(cd "$(dirname "$0")" && pwd)
R=$1
chroot "$R" getent passwd eduwisp-management >/dev/null || \
  chroot "$R" useradd --system --home-dir /nonexistent --no-create-home --shell /usr/sbin/nologin eduwisp-management
install -d -m 0755 "$R/usr/lib/eduwisp-management"
install -m 0755 "$QUI/eduwisp_management.py" "$R/usr/lib/eduwisp-management/eduwisp_management.py"
install -m 0755 "$QUI/cert-worker.py" "$R/usr/lib/eduwisp-management/cert-worker.py"
install -m 0755 "$QUI/proxy-worker.py" "$R/usr/lib/eduwisp-management/proxy-worker.py"
install -m 0644 "$QUI/style.css" "$QUI/logo.svg" "$R/usr/lib/eduwisp-management/"
# Traduzioni del pannello (ADR-0049), dal catalogo eduwisp-iso che build.sh mette in EDUWISP_MO.
for mo in "${EDUWISP_MO:-/nonexistent}"/*/LC_MESSAGES/eduwisp-iso.mo; do
  [ -e "$mo" ] || continue
  d="$R/usr/lib/eduwisp-management/locale/$(basename "$(dirname "$(dirname "$mo")")")/LC_MESSAGES"
  install -d -m 0755 "$d"; install -m 0644 "$mo" "$d/"
done
ln -sf /usr/lib/eduwisp-management/eduwisp_management.py "$R/usr/local/sbin/eduwisp-management"
install -m 0644 "$QUI/eduwisp-management.service" "$R/etc/systemd/system/eduwisp-management.service"
install -m 0644 "$QUI/eduwisp-cert.path" "$QUI/eduwisp-cert.service" "$R/etc/systemd/system/"
install -m 0644 "$QUI/eduwisp-proxy.path" "$QUI/eduwisp-proxy.service" "$R/etc/systemd/system/"
install -d -m 0700 "$R/etc/eduwisp-management"
chroot "$R" chown eduwisp-management:eduwisp-management /etc/eduwisp-management
chroot "$R" systemctl enable eduwisp-cert.path
chroot "$R" systemctl enable eduwisp-proxy.path
