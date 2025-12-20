#! /usr/bin/env bash
### Define paths and variables
#package_name=watermark-pipeline_env;
root=$( cd "$(dirname "${BASH_SOURCE[0]}")" ; pwd -P )
build_artifacts="build/ dist/ watermark-pipeline.egg-info/ src/watermark-pipeline.egg-info/"
environment=".venv"

clean() {
    for dir in "$@"; do
        rm -rf $dir;
        if [ -d $dir ]; then
            echo "Failed to clean directory \"$dir\" - exiting.." 
            exit 1
        fi
    done
}

### Prep
echo Moving to directory $root
pushd $root
echo Now in $PWD

### Clean
# Deactivate virtualenv
echo Preparing to clean build environment for watermark-pipeline..
command -v deactivate || deactivate;
# Clean build artifacts and virtualenv 
echo .. cleaning build artifacts..
clean $build_artifacts
echo .. cleaning virtualenv directory..
clean $environment
echo .. directories removed: $build_artifacts $environment
echo Cleaning complete.

### Setup
# Create and activate the environment
echo Creating new virtualenv at \"$(realpath $environment)\"..
python3 -m venv "$environment";
source "$environment/bin/activate";
echo Installing watermark-pipeline Python package..
# Install the watermark-pipeline package in "editable" mode
python3 -m pip install -e .;

### Cleanup
echo Returning from directory $root;
popd;