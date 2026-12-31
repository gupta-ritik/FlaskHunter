set -eu
cd /tmp
python --version
python -m pytest --version
case "$1" in
  md)
    victim=tests/test_mdutils.py::TestMdUtils::test_create_md_file
    predecessor=tests/test_fileutils/test_fileutils.py::TestMarkdownFile::test_create_file
    signature=FileNotFoundError
    ;;
  meter)
    victim=tests/test_globals.py::TestSequenceFunctions::test_debug_default_value
    predecessor=tests/test_globals.py::TestSequenceFunctions::test_debug_set_true
    signature="True != False"
    ;;
  *) exit 2 ;;
esac
mkdir project
tar xf "/data/$1.tar.gz" -C project --strip-components=1
cd project
trial() {
    python -B -m pytest -p no:cacheprovider -q -c /dev/null --rootdir=. --disable-warnings "$@"
}
for attempt in 1 2; do
    echo "Control $attempt: $victim"
    trial "$victim"
    echo "Trigger $attempt: $predecessor $victim"
    code=0
    trial "$predecessor" "$victim" > /tmp/result 2>&1 || code=$?
    cat /tmp/result
    test "$code" = 1
    grep -Fq "FAILED $victim" /tmp/result
    grep -Fq "$signature" /tmp/result
    grep -Fq '1 failed, 1 passed' /tmp/result
done
