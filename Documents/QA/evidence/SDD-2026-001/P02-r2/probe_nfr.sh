#!/bin/sh
# Chạy với cwd là BẢN SAO repo: 2 lần cùng config, so sánh đầu ra (NFR-03) và đo thời gian (NFR-02).
for i in 1 2; do
  rm -rf results
  /usr/bin/env "$PY" -B "$EV_STOCK" --patch-edit --episodes 3 2>&1 | grep RESULT
done
