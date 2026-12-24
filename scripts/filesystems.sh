set -eu
cd "$1"
for part in root data; do
    chmod 755 "$part"
    chown -Rh 0:0 "$part"
    truncate -s 11M "$part.ext4"
    mkfs.ext4 -q -F -b 1024 -L "AKW-$part" -O ^has_journal \
        -E root_owner=0:0 -d "$part" "$part.ext4"
    e2fsck -fn "$part.ext4"
done
