#!/usr/bin/env bash
set -o errexit

apt-get update
apt-get install -y libreoffice-writer

pip install -r requirements.txt