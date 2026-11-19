#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="ca-certificates"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/ssl/certs/02265526.0"
#PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/ssl/certs/XRamp_Global_CA_Root.crt"
PKG_URL_SRC="ca-certificates-mozilla_2018_10_05.tar.bz2"

config_setup

config_package $@

CERTDIR="${MULE_LOCAL_SOFTWARE_ENV_DIR}/ssl/certs"
mkdir -p "${CERTDIR}"

#cd ${CERTDIR}

#CAFILE="cacert.pem"
#echo "Splitting $CAFILE"
#csplit -f cert- $CAFILE '/-----BEGIN CERTIFICATE-----/' '{*}'

for i in *; do
	echo "Processing $i"

	config_exec cp "${i}" "${CERTDIR}"
	HASH=$(openssl x509 -hash -noout -in "${i}")
	config_exec ln -sf ./$i "${CERTDIR}/${HASH}.0"
done
