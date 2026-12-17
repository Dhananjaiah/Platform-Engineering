#!/usr/bin/env bash
# Installs the pinned course tools (see DevEx-Course/VERSIONS.md). Safe to re-run.
# INSTALL_DIR can be overridden to test without root: INSTALL_DIR=/tmp/bin bash post-create.sh
set -euo pipefail

KUBECTL_VERSION="v1.37.3"
KIND_VERSION="v0.33.0"
HELM_VERSION="v4.3.2"
INSTALL_DIR="${INSTALL_DIR:-/usr/local/bin}"
SUDO=""; [ -w "$INSTALL_DIR" ] || SUDO="sudo"

case "$(uname -m)" in
  x86_64|amd64) ARCH=amd64 ;;
  aarch64|arm64) ARCH=arm64 ;;
  *) echo "Unsupported CPU: $(uname -m)" >&2; exit 1 ;;
esac

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
mkdir -p "$INSTALL_DIR" 2>/dev/null || $SUDO mkdir -p "$INSTALL_DIR"

fetch() { curl -fsSL --retry 3 -o "$2" "$1"; }
verify() { # verify <file> <expected sha256>
  echo "$2  $1" | sha256sum -c - >/dev/null
}

echo "==> kubectl $KUBECTL_VERSION"
fetch "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/${ARCH}/kubectl" "$tmp/kubectl"
verify "$tmp/kubectl" "$(curl -fsSL "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/${ARCH}/kubectl.sha256")"
$SUDO install -m 0755 "$tmp/kubectl" "$INSTALL_DIR/kubectl"

echo "==> kind $KIND_VERSION"
fetch "https://github.com/kubernetes-sigs/kind/releases/download/${KIND_VERSION}/kind-linux-${ARCH}" "$tmp/kind"
if curl -fsSL -o "$tmp/kind.sha256" "https://github.com/kubernetes-sigs/kind/releases/download/${KIND_VERSION}/kind-linux-${ARCH}.sha256sum"; then
  verify "$tmp/kind" "$(cut -d' ' -f1 "$tmp/kind.sha256")"
else
  echo "   (no checksum file published for kind; skipping verification)"
fi
$SUDO install -m 0755 "$tmp/kind" "$INSTALL_DIR/kind"

echo "==> helm $HELM_VERSION"
fetch "https://get.helm.sh/helm-${HELM_VERSION}-linux-${ARCH}.tar.gz" "$tmp/helm.tgz"
verify "$tmp/helm.tgz" "$(cut -d' ' -f1 < <(curl -fsSL "https://get.helm.sh/helm-${HELM_VERSION}-linux-${ARCH}.tar.gz.sha256sum"))"
tar -xzf "$tmp/helm.tgz" -C "$tmp"
$SUDO install -m 0755 "$tmp/linux-${ARCH}/helm" "$INSTALL_DIR/helm"

echo "==> envsubst, jq"
if ! command -v envsubst >/dev/null || ! command -v jq >/dev/null; then
  $SUDO apt-get update -qq && $SUDO apt-get install -y -qq gettext-base jq >/dev/null
fi

echo "==> installed:"
"$INSTALL_DIR/kubectl" version --client | head -1
"$INSTALL_DIR/kind" version
"$INSTALL_DIR/helm" version --short
