cmake -DCMAKE_PREFIX_PATH=D:/qt6.91R ^
      -DCMAKE_INSTALL_PREFIX=D:/qwindowkit-install/release ^
      -DQWINDOWKIT_BUILD_QUICK=TRUE ^
      -DQWINDOWKIT_BUILD_STATIC=ON ^
      -DCMAKE_MSVC_RUNTIME_LIBRARY="MultiThreaded$<$<CONFIG:Debug>:Debug>" ^
      -G "Ninja Multi-Config" ..

      
cmake --build . --parallel --config Release
cmake --install . --config Release



cmake --build . --parallel --config Debug
cmake --install . --config Debug


