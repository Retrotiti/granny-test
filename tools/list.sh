#!/bin/bash
# names only: never asks for blob sizes (that would download every blob)
cd "$(dirname "$0")/../work/cc0"
s=$1
if [ ! -s ph-$s.names ]; then
  if [ ! -d ph-$s/.git ]; then timeout 50 git -c gc.auto=0 clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/zuujis-cc0/polyhaven-$s.git ph-$s 2>/dev/null; fi
  git -C ph-$s ls-tree -r --name-only HEAD > ph-$s.names
fi
