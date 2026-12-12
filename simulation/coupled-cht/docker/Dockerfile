# Solver image for the coupled heat, flow, chemistry and stress model (simulation/coupled-cht).
# OpenFOAM v2412 (ESI, chtMultiRegionFoam), preCICE 3.5.0, the official OpenFOAM adapter v1.4.0 and the
# official CalculiX adapter 2.20.2 (ccx_preCICE), all from their makers' release packages for Ubuntu 24.04.
FROM opencfd/openfoam-dev:2412
USER root
ARG PRECICE_VER=3.5.0
ARG CCX_ADAPTER_VER=2.20.2
ARG OF_ADAPTER_VER=1.4.0
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends wget ca-certificates pkg-config \
        python3 python3-numpy calculix-ccx > /dev/null \
 && wget -q https://github.com/precice/precice/releases/download/v${PRECICE_VER}/libprecice3_${PRECICE_VER}_noble.deb \
 && apt-get install -y -qq ./libprecice3_${PRECICE_VER}_noble.deb > /dev/null \
 && wget -q https://github.com/precice/calculix-adapter/releases/download/v${CCX_ADAPTER_VER}/calculix-precice3_${CCX_ADAPTER_VER}-1_amd64_noble.deb \
 && apt-get install -y -qq ./calculix-precice3_${CCX_ADAPTER_VER}-1_amd64_noble.deb > /dev/null \
 && rm -f ./*.deb && rm -rf /var/lib/apt/lists/*
# build the OpenFOAM adapter against OpenFOAM v2412 into the system's user-libbin
RUN wget -q https://github.com/precice/openfoam-adapter/releases/download/v${OF_ADAPTER_VER}/openfoam-adapter-${OF_ADAPTER_VER}-OpenFOAMv1812-v2606-newer.tar.gz \
 && mkdir -p /opt/of-adapter && tar xzf openfoam-adapter-*.tar.gz -C /opt/of-adapter --strip-components=1 && rm -f openfoam-adapter-*.tar.gz \
 && bash -c 'source /usr/lib/openfoam/openfoam2412/etc/bashrc && cd /opt/of-adapter && export FOAM_USER_LIBBIN=$FOAM_SITE_LIBBIN && mkdir -p $FOAM_USER_LIBBIN && ./Allwmake > /opt/of-adapter/build.log 2>&1; ls $FOAM_SITE_LIBBIN; tail -5 /opt/of-adapter/build.log'
# OpenBLAS for CalculiX's dense cavity-radiation solve (the netlib reference BLAS it links by default is several
# times slower); registered through the Debian alternatives for libblas.so.3 and liblapack.so.3.
# Built locally as cnt-cht:2412-ob (cht/case.py's default image).
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libopenblas0-pthread > /dev/null \
 && rm -rf /var/lib/apt/lists/*
