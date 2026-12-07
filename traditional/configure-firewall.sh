#!/bin/bash
set -e

# Traditional HQ firewall policy
# Blocks HTTP traffic from Branch A to Branch B.

iptables -A FORWARD \
    -s 10.2.0.0/24 \
    -d 10.3.0.0/24 \
    -p tcp \
    --dport 80 \
    -j DROP

echo "Traditional firewall policy installed."
