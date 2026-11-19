#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="curl"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/bin/curl"
PKG_URL_SRC="curl-7.61.1.tar.xz"

config_setup

config_package $@

CONFIG_PARAMS=""
CONFIG_PARAMS+=" --enable-http"
CONFIG_PARAMS+=" --enable-file"
CONFIG_PARAMS+=" --enable-proxy"
CONFIG_PARAMS+=" --enable-tftp"
CONFIG_PARAMS+=" --enable-ipv6"

CONFIG_PARAMS+=" --enable-versioned-symbols"

CONFIG_PARAMS+=" --with-nghttp2"
#CONFIG_PARAMS+=" --with-libssh2"

# SSL/TLS config
CONFIG_PARAMS+=" --with-ssl=$MULE_LOCAL_SOFTWARE_ENV_DIR"
CONFIG_PARAMS+=" --with-ca-path=$MULE_LOCAL_SOFTWARE_ENV_DIR/ssl/certs"
CONFIG_PARAMS+=" --with-ca-bundle=$MULE_LOCAL_SOFTWARE_ENV_DIR/ssl/ca-bundle.crt"

config_configure $CONFIG_PARAMS

config_make_default

if [ "${HOSTNAME:0:10}" != "mpp2-login" ]; then
	# Just save some time :-)
	config_exec make test
fi
config_make_install

echo_info "Installing certificates"
echo_warning "We enforce getting certificates even over an unsecure connection!"
config_exec ./lib/mk-ca-bundle.pl -k

echo_info "Installing bundle"
config_exec cp "ca-bundle.crt" "$MULE_LOCAL_SOFTWARE_ENV_DIR/ssl/ca-bundle.crt" || echo_error_exit "Failed to install ca-bundle.crt"

config_success

