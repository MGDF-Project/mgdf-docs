# Installation

## Requirements

- CMake ≥ 3.20
- C++20 compiler (GCC 11+, Clang 14+, MSVC 19.30+)
- Doxygen (only if you build the docs locally)

## Install the packages

The three MGDF packages are independent. Install only what you need:

```bash
# Core only (no rendering, no JSON)
git clone https://github.com/MGDF-Project/mgdf-core.git
cmake -S mgdf-core -B mgdf-core/build -DCMAKE_INSTALL_PREFIX=$HOME/.local
cmake --build mgdf-core/build --target install
```

```bash
# + SDL2 backend
git clone https://github.com/MGDF-Project/mgdf-backend-sdl2.git
cmake -S mgdf-backend-sdl2 -B mgdf-backend-sdl2/build \
      -DCMAKE_INSTALL_PREFIX=$HOME/.local
cmake --build mgdf-backend-sdl2/build --target install
```

```bash
# + JSON parser
git clone https://github.com/MGDF-Project/mgdf-data-json.git
cmake -S mgdf-data-json -B mgdf-data-json/build \
      -DCMAKE_INSTALL_PREFIX=$HOME/.local
cmake --build mgdf-data-json/build --target install
```

## Consume in your project

```cmake
find_package(mgdf 0.1 REQUIRED)
find_package(mgdf-backend-sdl2 0.1 REQUIRED)
find_package(mgdf-data-json 0.1 REQUIRED)

add_executable(mygame main.cpp)
target_link_libraries(mygame PRIVATE
    mgdf::engine
    mgdf::backend::sdl2
    mgdf::data::json
)
```

Next: [Hello World](../hello-world/index.md).