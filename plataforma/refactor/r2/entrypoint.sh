#!/bin/sh
/user -port=8084 &
exec /checkout-proxy
