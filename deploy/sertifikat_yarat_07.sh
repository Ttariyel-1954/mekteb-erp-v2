#!/usr/bin/env bash
# Dərs 07 — daxili CA və server sertifikatı.
# İstifadə (VM-də): sudo bash deploy/sertifikat_yarat_07.sh
set -euo pipefail

cd "$(dirname "$0")/.."
IP4="$(hostname -I | awk '{print $1}')"
if [[ -z "$IP4" ]]; then echo "❌ IPv4 tapılmadı"; exit 1; fi

SSL_DIR=/etc/mekteb-ssl
sudo install -d -m 755 -o root -g root "$SSL_DIR"

if [[ ! -s "$SSL_DIR/mekteb-ca.crt" || ! -s "$SSL_DIR/mekteb-ca.key" ]]; then
  sudo openssl req -x509 -newkey rsa:4096 -nodes -sha256 -days 3650 \
    -keyout "$SSL_DIR/mekteb-ca.key" -out "$SSL_DIR/mekteb-ca.crt" \
    -subj "/C=AZ/O=Mekteb ERP/CN=Mekteb ERP Internal CA"
  echo "✅ Daxili CA yaradıldı"
else
  echo "✅ Mövcud daxili CA istifadə edilir"
fi

sudo openssl req -new -newkey rsa:4096 -nodes -sha256 \
  -keyout "$SSL_DIR/mekteb-erp.key" -out "$SSL_DIR/mekteb-erp.csr" \
  -subj "/C=AZ/O=Mekteb ERP/CN=mekteb-erp.local"

sudo tee "$SSL_DIR/mekteb-erp.ext" >/dev/null <<EXT
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=serverAuth
subjectAltName=@alt_names

[alt_names]
DNS.1=mekteb-erp.local
DNS.2=localhost
IP.1=127.0.0.1
IP.2=${IP4}
EXT

sudo openssl x509 -req -in "$SSL_DIR/mekteb-erp.csr" \
  -CA "$SSL_DIR/mekteb-ca.crt" -CAkey "$SSL_DIR/mekteb-ca.key" \
  -CAcreateserial -days 825 -sha256 \
  -extfile "$SSL_DIR/mekteb-erp.ext" \
  -out "$SSL_DIR/mekteb-erp.crt" >/dev/null

sudo chmod 600 "$SSL_DIR/mekteb-ca.key" "$SSL_DIR/mekteb-erp.key"
sudo chmod 644 "$SSL_DIR/mekteb-ca.crt" "$SSL_DIR/mekteb-erp.crt" \
              "$SSL_DIR/mekteb-erp.ext" "$SSL_DIR/mekteb-erp.csr"
sudo install -m 644 "$SSL_DIR/mekteb-ca.crt" /usr/local/share/ca-certificates/mekteb-erp-ca.crt
# Standart Mozilla kökləri ilə birlikdə işləsin: əgər siyahı boşdursa bərpa et.
if [[ ! -s /etc/ca-certificates.conf ]]; then
  sudo sh -c 'find /usr/share/ca-certificates/mozilla -name "*.crt" -printf "mozilla/%f\n" | sort > /etc/ca-certificates.conf'
fi
sudo update-ca-certificates >/dev/null

openssl verify -CAfile "$SSL_DIR/mekteb-ca.crt" "$SSL_DIR/mekteb-erp.crt"
openssl x509 -in "$SSL_DIR/mekteb-erp.crt" -noout -subject -issuer -dates
openssl x509 -in "$SSL_DIR/mekteb-erp.crt" -noout -ext subjectAltName
echo "✅ Sertifikat hazırdır. SAN-da IP: $IP4"
