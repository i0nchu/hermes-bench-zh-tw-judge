#!/usr/bin/env bash
# 透過 bench.env 的 hermes_cli 執行 Hermes 指令，讓文件中的指令不受 Hermes 部署方式影響。
#   bash scripts/hermes.sh -p bench-base config get memory.memory_enabled
source "$(dirname "$0")/lib.sh"
hermes_cli "$@"
