#!/usr/bin/env bash
# Deja en src/ (no versionado, como ../boutique/src) el manifiesto de Online Boutique v0.10.7
# descargado del tag y comprobado por SHA-256 (las mismas constantes que diagnostico_boutique.py),
# y el kustomization que lo envuelve. Se ejecuta una vez antes de aplicar ob-x, ob-a u ob-b.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
URL="https://raw.githubusercontent.com/GoogleCloudPlatform/microservices-demo/v0.10.7/release/kubernetes-manifests.yaml"
SHA256="ae3c20181c051048e6a5cae51fa530681affa4043ba60ae95d4f39e1262f2744"
mkdir -p "$AQUI/src"
local_copy="$AQUI/../boutique/src/kubernetes-manifests.yaml"
if [[ -f "$local_copy" ]] && echo "$SHA256  $local_copy" | sha256sum -c --quiet - 2>/dev/null; then
  cp "$local_copy" "$AQUI/src/kubernetes-manifests.yaml"
else
  curl -sSLo "$AQUI/src/kubernetes-manifests.yaml" "$URL"
fi
echo "$SHA256  $AQUI/src/kubernetes-manifests.yaml" | sha256sum -c --quiet -
cat > "$AQUI/src/kustomization.yaml" <<'K'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
- kubernetes-manifests.yaml
K
echo "manifiesto v0.10.7 verificado en $AQUI/src"
