# Instalação

## Requisitos

- CMake ≥ 3.20
- Compilador C++20 (GCC 11+, Clang 14+, MSVC 19.30+)
- Doxygen (apenas se for construir a documentação localmente)

## Instale os pacotes

Os três pacotes MGDF são independentes. Instale apenas o que precisar:

```bash
# Apenas o core (sem renderização, sem JSON)
git clone https://github.com/MGDF-Project/mgdf-core.git
cmake -S mgdf-core -B mgdf-core/build -DCMAKE_INSTALL_PREFIX=$HOME/.local
cmake --build mgdf-core/build --target install
```

```bash
# + backend SDL2
git clone https://github.com/MGDF-Project/mgdf-backend-sdl2.git
cmake -S mgdf-backend-sdl2 -B mgdf-backend-sdl2/build \
      -DCMAKE_INSTALL_PREFIX=$HOME/.local
cmake --build mgdf-backend-sdl2/build --target install
```

```bash
# + parser JSON
git clone https://github.com/MGDF-Project/mgdf-data-json.git
cmake -S mgdf-data-json -B mgdf-data-json/build \
      -DCMAKE_INSTALL_PREFIX=$HOME/.local
cmake --build mgdf-data-json/build --target install
```

## Consuma no seu projeto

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

Próximo: [Hello World](../hello-world/index.md).