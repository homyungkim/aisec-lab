#!/bin/sh
# 빌드 환경 전용 설정. 프록시 CA가 있을 때만 쓰고, cleanup에서 모두 지운다(이미지에 남지 않는다).
set -e
CA=/run/secrets/proxyca
case "$1" in
setup)
  if [ -s "$CA" ]; then
    mkdir -p /usr/local/share/ca-certificates
    cp "$CA" /usr/local/share/ca-certificates/zz-build-proxy.crt
    cat "$CA" >> /etc/ssl/certs/ca-certificates.crt
    printf 'Acquire::https::CaInfo "/etc/ssl/certs/ca-certificates.crt";\n' > /etc/apt/apt.conf.d/99build-ca
    printf '[global]\ncert = /etc/ssl/certs/ca-certificates.crt\n' > /etc/pip.conf
  fi ;;
cleanup)
  if [ -f /usr/local/share/ca-certificates/zz-build-proxy.crt ]; then
    rm -f /usr/local/share/ca-certificates/zz-build-proxy.crt /etc/apt/apt.conf.d/99build-ca /etc/pip.conf
    update-ca-certificates --fresh >/dev/null 2>&1 || true
  fi ;;
esac
