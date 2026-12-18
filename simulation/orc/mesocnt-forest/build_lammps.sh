#!/bin/bash
# Build the LAMMPS used by run 9 (stable 30 Sep 2026, update 1) with the MESONT package and run 9's
# three-hunk patch to angle_mesocnt.cpp (simulation/mesoscale/lammps-patch/; the HANDOFF explains it).
# On BYU's supercomputer: run on a compute node (`salloc --ntasks=8 --mem=8G --time=1:00:00`), after
# `module load` of a compiler, CMake >= 3.20 and an MPI library (record the versions in the run record).
# Takes about 15 min on 8 cores. Usage: bash build_lammps.sh [install prefix, default $HOME/opt/lammps-run9]
set -euo pipefail
PREFIX=${1:-$HOME/opt/lammps-run9}
TAG=stable_30Sep2026_update1
HERE=$(cd "$(dirname "$0")" && pwd)
PATCH=$HERE/../../mesoscale/lammps-patch/angle_mesocnt_run9.patch
WORK=${TMPDIR:-/tmp}/lammps-run9-build
mkdir -p "$WORK" && cd "$WORK"
[ -d lammps-$TAG ] || { curl -sSL -o lammps.tar.gz https://github.com/lammps/lammps/archive/refs/tags/$TAG.tar.gz && tar xzf lammps.tar.gz; }
cd lammps-$TAG
patch -p1 --forward < "$PATCH" || grep -q "run-9 patch" src/MESONT/angle_mesocnt.cpp
mkdir -p build && cd build
cmake ../cmake -D CMAKE_BUILD_TYPE=Release -D BUILD_MPI=yes -D BUILD_OMP=yes \
  -D PKG_MESONT=yes -D PKG_MOLECULE=yes -D PKG_EXTRA-FIX=yes -D PKG_EXTRA-COMPUTE=yes -D PKG_MISC=yes \
  -D PKG_OPENMP=yes -D LAMMPS_EXCEPTIONS=yes -D CMAKE_INSTALL_PREFIX="$PREFIX"
cmake --build . -j "${SLURM_NTASKS:-8}" && cmake --install .
"$PREFIX/bin/lmp" -h | grep -A2 "Installed packages"
mkdir -p "$HOME/potentials"
[ -f "$HOME/potentials/C_10_10.mesocnt" ] || curl -sSL -o "$HOME/potentials/C_10_10.mesocnt" https://download.lammps.org/potentials/C_10_10.mesocnt
echo "sha256 of the potential (runner, 2026-12-11: 923f600a081d948eb8b4510f84aa96167b5a6c3e1aba16845d2364ae137dc346):"
sha256sum "$HOME/potentials/C_10_10.mesocnt"
