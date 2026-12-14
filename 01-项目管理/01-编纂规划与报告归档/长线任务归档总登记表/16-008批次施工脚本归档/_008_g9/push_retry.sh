#!/usr/bin/env bash
# 008-9 网络抖动下的提交推送重试器：fetch→临时索引→commit-tree→push→update-ref
set -u
cd /d/librebsd || exit 2
MSG="$1"; shift
PATHS=("$@")
for i in $(seq 1 12); do
  if git fetch -q origin 2>/dev/null; then
    export GIT_INDEX_FILE=/tmp/g9_retry.idx
    rm -f "$GIT_INDEX_FILE"
    if git read-tree origin/main \
       && git add -- "${PATHS[@]}" \
       && TREE=$(git write-tree) \
       && C=$(git commit-tree "$TREE" -p origin/main -m "$MSG") \
       && git push -q origin "$C:main" 2>/dev/null; then
      git update-ref refs/heads/main "$C"
      echo "PUSHED $C on try $i"
      exit 0
    fi
    echo "try $i: build/push failed"
  else
    echo "try $i: fetch failed"
  fi
  sleep 10
done
echo "GAVE UP after 12 tries"
exit 1
